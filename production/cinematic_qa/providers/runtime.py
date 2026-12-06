"""Optional model-backed providers; heavy dependencies live in separate envs."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any


def _skip(name: str, reason: str, *, required: bool = False) -> dict[str, Any]:
    return {"provider": name, "status": "SKIPPED", "reason": reason, "required": required}


def run_vbench(
    video: Path,
    config: dict[str, Any],
    output_dir: Path,
    *,
    timeout_seconds: int = 7200,
) -> dict[str, Any]:
    provider = config.get("vbench", {})
    if not provider.get("enabled", False):
        return _skip(
            "VBench",
            "Not enabled in the selected QA profile.",
            required=bool(provider.get("required", False)),
        )
    python = provider.get("python") or sys.executable
    dimensions = provider.get(
        "dimensions",
        ["motion_smoothness", "dynamic_degree", "aesthetic_quality", "imaging_quality"],
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    bridge = Path(__file__).resolve().parent / "providers" / "vbench_bridge.py"
    command = [
        str(python), str(bridge),
        "--video", str(video.resolve()),
        "--output-dir", str(output_dir.resolve()),
        "--dimensions", *[str(item) for item in dimensions],
        "--device", str(provider.get("device", "auto")),
    ]
    if provider.get("full_info_json"):
        command.extend(["--full-info-json", str(Path(provider["full_info_json"]).resolve())])
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, check=False,
            timeout=timeout_seconds,
        )
        log_path = output_dir / "vbench.log"
        log_path.write_text(
            f"$ {' '.join(command)}\n\nSTDOUT\n{result.stdout}\nSTDERR\n{result.stderr}",
            encoding="utf-8",
        )
        if result.returncode:
            return {
                "provider": "VBench",
                "status": "FAILED",
                "required": bool(provider.get("required", False)),
                "return_code": result.returncode,
                "log": str(log_path),
                "error": result.stderr.strip()[-4000:],
            }
        result_path = output_dir / f"{video.stem}_dft_studio_eval_results.json"
        if not result_path.is_file():
            candidates = sorted(output_dir.glob("*_eval_results.json"))
            if not candidates:
                return {
                    "provider": "VBench",
                    "status": "FAILED",
                    "required": bool(provider.get("required", False)),
                    "log": str(log_path),
                    "error": "VBench returned success but no *_eval_results.json was found.",
                }
            result_path = candidates[-1]
        data = json.loads(result_path.read_text(encoding="utf-8"))
        return {
            "provider": "VBench",
            "status": "PASS",
            "required": bool(provider.get("required", False)),
            "dimensions": dimensions,
            "device": provider.get("device", "auto"),
            "results_path": str(result_path),
            "results": data,
            "interpretation": (
                "Advisory: VBench custom_input supports only its documented custom "
                "dimensions; scores are not a cinematic certification."
            ),
            "log": str(log_path),
        }
    except subprocess.TimeoutExpired:
        return {
            "provider": "VBench", "status": "FAILED",
            "required": bool(provider.get("required", False)),
            "error": f"Timed out after {timeout_seconds} seconds.",
        }
    except (OSError, json.JSONDecodeError) as exc:
        return {
            "provider": "VBench", "status": "FAILED",
            "required": bool(provider.get("required", False)),
            "error": str(exc),
        }


def parse_dover_fused_score(text: str) -> float | None:
    patterns = (
        (
            r"Normalized fused overall (?:quality )?score"
            r"(?:\s*\(scale in \[0,1\]\))?\s*:\s*"
            r"(0(?:\.\d+)?|1(?:\.0+)?)(?=$|\s|[,;\)])"
        ),
        r"fused overall[^0-9]*([0-9]+(?:\.[0-9]+)?)",
    )
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            value = float(match.group(1))
            if 0.0 <= value <= 1.0:
                return value
    return None


def run_dover(
    video: Path,
    config: dict[str, Any],
    output_dir: Path,
    *,
    timeout_seconds: int = 3600,
) -> dict[str, Any]:
    provider = config.get("dover", {})
    if not provider.get("enabled", False):
        return _skip(
            "DOVER",
            "Not enabled in the selected QA profile.",
            required=bool(provider.get("required", False)),
        )
    repository = Path(provider.get("repo_dir", "")).expanduser()
    python = provider.get("python") or sys.executable
    option_file = Path(provider.get("opt_config") or repository / "dover.yml").expanduser()
    inference = repository / "evaluate_one_video.py"
    required_paths = (repository, option_file, inference)
    missing = [str(path) for path in required_paths if not path.exists()]
    if missing:
        return {
            "provider": "DOVER", "status": "FAILED",
            "required": bool(provider.get("required", False)),
            "error": f"Configured DOVER paths do not exist: {missing}",
        }
    output_dir.mkdir(parents=True, exist_ok=True)
    command = [
        str(python), str(inference), "-v", str(video.resolve()),
        "-f", "-o", str(option_file), "-d", str(provider.get("device", "cuda")),
    ]
    try:
        result = subprocess.run(
            command, cwd=repository, capture_output=True, text=True,
            check=False, timeout=timeout_seconds,
        )
        log_path = output_dir / "dover.log"
        log_path.write_text(
            f"$ {' '.join(command)}\n\nSTDOUT\n{result.stdout}\nSTDERR\n{result.stderr}",
            encoding="utf-8",
        )
        if result.returncode:
            return {
                "provider": "DOVER", "status": "FAILED",
                "required": bool(provider.get("required", False)),
                "return_code": result.returncode, "log": str(log_path),
                "error": result.stderr.strip()[-4000:],
            }
        score = parse_dover_fused_score(result.stdout + "\n" + result.stderr)
        if score is None:
            return {
                "provider": "DOVER", "status": "FAILED",
                "required": bool(provider.get("required", False)),
                "log": str(log_path),
                "error": "DOVER exited successfully but its fused [0,1] score could not be parsed.",
            }
        return {
            "provider": "DOVER", "status": "PASS",
            "required": bool(provider.get("required", False)),
            "fused_quality_score_0_to_1": score,
            "device": provider.get("device", "cuda"),
            "log": str(log_path),
            "interpretation": (
                "Advisory UGC-VQA estimate; not calibrated as a film-school "
                "or scientific-animation grade."
            ),
        }
    except subprocess.TimeoutExpired:
        return {
            "provider": "DOVER", "status": "FAILED",
            "required": bool(provider.get("required", False)),
            "error": f"Timed out after {timeout_seconds} seconds.",
        }
    except OSError as exc:
        return {
            "provider": "DOVER", "status": "FAILED",
            "required": bool(provider.get("required", False)),
            "error": str(exc),
        }


def run_vmaf(
    distorted_video: Path,
    reference_video: Path | None,
    output_dir: Path,
    *,
    enabled: bool = False,
    required: bool = False,
    timeout_seconds: int = 7200,
) -> dict[str, Any]:
    """Run reference-based VMAF only when enabled and given a genuine reference."""
    import shutil
    if not enabled:
        return _skip(
            "VMAF",
            "Not enabled in the selected QA profile.",
            required=required,
        )
    if reference_video is None:
        return _skip(
            "VMAF",
            "No reference video was supplied; VMAF is not a no-reference metric.",
            required=required,
        )
    executable = shutil.which("ffmpeg")
    if not executable:
        return {
            "provider": "VMAF", "status": "FAILED", "required": required,
            "error": "ffmpeg is unavailable.",
        }
    output_dir.mkdir(parents=True, exist_ok=True)
    filters = subprocess.run(
        [executable, "-hide_banner", "-filters"],
        capture_output=True, text=True, check=False,
    )
    if "libvmaf" not in filters.stdout:
        return {
            "provider": "VMAF", "status": "FAILED", "required": required,
            "error": "This FFmpeg build has no libvmaf filter.",
        }
    log_path = output_dir / "vmaf.json"
    command = [
        executable, "-hide_banner", "-v", "error",
        "-i", str(distorted_video.resolve()), "-i", str(reference_video.resolve()),
        "-lavfi", f"[0:v][1:v]libvmaf=log_fmt=json:log_path={log_path.as_posix()}",
        "-f", "null", "-",
    ]
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=False,
            timeout=timeout_seconds,
        )
    except subprocess.TimeoutExpired:
        return {
            "provider": "VMAF",
            "status": "FAILED",
            "required": required,
            "error": f"Timed out after {timeout_seconds} seconds.",
        }
    if result.returncode or not log_path.is_file():
        return {
            "provider": "VMAF", "status": "FAILED", "required": required,
            "error": result.stderr.strip()[-4000:],
        }
    try:
        data = json.loads(log_path.read_text(encoding="utf-8"))
        score = data["pooled_metrics"]["vmaf"]["mean"]
    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        return {"provider": "VMAF", "status": "FAILED", "required": required, "error": str(exc)}
    return {
        "provider": "VMAF", "status": "PASS", "required": required,
        "mean_vmaf": float(score), "results_path": str(log_path),
        "interpretation": (
            "Reference-based perceptual fidelity only; not an aesthetic "
            "or cinematographic score."
        ),
    }
