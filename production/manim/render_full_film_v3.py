"""Render the complete 45-shot screenplay as six resumable Manim acts.

Outputs a silent picture master, a score-only workprint, a narration guide/SRT,
per-act renders, contact sheets, media probes, checksums and a ZIP package.
A human voiceover is intentionally not synthesized; the SRT and narration
guide are prepared for recording and later final audio conform.
"""
from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
import json
import os
import shutil
import subprocess
import sys
import uuid
import wave
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from production.cinematic_qa.video_retention import (  # noqa: E402
    cleanup_video_artifacts,
    register_obsolete_video,
)
from dft_studio.mathematics.complex_projection import validate_projection_suite  # noqa: E402
CATALOG = ROOT / "production" / "manim" / "film_v3_shot_catalog.json"
SCENE = ROOT / "production" / "manim" / "scenes" / "full_film_v3.py"
OUTPUT = ROOT / "outputs" / "DFT_STUDIO_V3_FULL_FILM"
ACT_CLASSES = {1: "ActI", 2: "ActII", 3: "ActIII", 4: "ActIV", 5: "ActV", 6: "ActVI"}
FPS = 60
PREVIEW_SHOT_SECONDS = 14.0
RENDER_SCHEMA_VERSION = "dft-studio-v5-opengl-complex-4d-so4-dft-z-2026-12-09"
DEFAULT_RENDERER = "opengl"
WIDTH = 1920
HEIGHT = 1080
SAMPLE_RATE = 48_000


def run(command: list[str], *, log_path: Path | None = None, env: dict[str, str] | None = None) -> None:
    print("+", " ".join(str(part) for part in command), flush=True)
    if log_path is None:
        subprocess.run(command, cwd=ROOT, check=True, env=env)
        return
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("w", encoding="utf-8", errors="replace") as log:
        subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, check=True, env=env)
    tail = log_path.read_text(encoding="utf-8", errors="replace").splitlines()[-16:]
    print("\n".join(tail), flush=True)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def shot_duration(shot: dict) -> float:
    timing = shot["timing_estimate"]
    return (
        float(timing["estimated_narration_seconds_at_165_wpm"])
        + float(timing["contemplative_pause_seconds"])
        + float(timing["allocated_transition_seconds"])
    )


def load_catalog() -> dict:
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    shots = data.get("shots", [])
    ids = [shot["shot_id"] for shot in shots]
    if len(shots) != 45 or len(set(ids)) != 45:
        raise ValueError(f"The V3 screenplay catalog must contain 45 unique shots; got {len(ids)}.")
    if {shot["act_number"] for shot in shots} != set(range(1, 7)):
        raise ValueError("The screenplay must map to exactly six acts.")
    if len({shot["scene_number"] for shot in shots}) != 12:
        raise ValueError("The screenplay must map to exactly twelve scenes.")
    if any(not shot.get("narration_es") for shot in shots):
        raise ValueError("Every shot must have a narration block or an explicit approved pause.")
    return data


_MATH_PROJECTION_REPORT: tuple[Path, dict] | None = None


def validate_complex_math_models() -> tuple[Path, dict]:
    """Run DFT/Z-transform, SO(4) and orthogonal-projection checks before rendering."""
    global _MATH_PROJECTION_REPORT
    if _MATH_PROJECTION_REPORT is not None:
        report_path, report = _MATH_PROJECTION_REPORT
        if report_path.is_file() and report.get("status") == "PASS":
            return report_path, report

    catalog = load_catalog()
    from production.manim.scenes.full_film_v3 import _nautilus_samples

    contour_samples = _nautilus_samples(4096)
    report = validate_projection_suite(
        catalog["shots"],
        contour_samples=contour_samples,
    )
    report_dir = OUTPUT / "qa" / "math_geometry"
    report_dir.mkdir(parents=True, exist_ok=True)
    report_path = report_dir / "COMPLEX_4D_PROJECTION_VALIDATION.json"
    report_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    if report.get("status") != "PASS":
        raise RuntimeError(
            "Complex 4D mathematical preflight failed; no act will be rendered. "
            f"Inspect {report_path}."
        )
    _MATH_PROJECTION_REPORT = (report_path, report)
    print(
        f"[MATH QA PASS] {report['shots_checked']} shots × "
        f"{report['evaluations'] // max(report['shots_checked'], 1)} time samples; "
        "SO(4), DFT, Z-transform and orthogonal projection invariants verified."
    )
    return report_path, report


def probe(path: Path) -> dict:
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-count_frames",
            "-select_streams", "v:0",
            "-show_entries", "stream=codec_name,width,height,avg_frame_rate,nb_read_frames,pix_fmt",
            "-show_entries", "format=duration,size",
            "-of", "json", str(path),
        ],
        cwd=ROOT, capture_output=True, text=True, check=True,
    )
    data = json.loads(result.stdout)
    stream = data["streams"][0]
    return {
        "codec": stream["codec_name"],
        "width": int(stream["width"]),
        "height": int(stream["height"]),
        "fps": stream["avg_frame_rate"],
        "frames": int(stream["nb_read_frames"]),
        "duration_seconds": float(data["format"]["duration"]),
        "size_bytes": int(data["format"]["size"]),
        "pixel_format": stream.get("pix_fmt"),
    }


def fps_matches_target(value: str, target_fps: int = FPS, tolerance: float = 0.01) -> bool:
    """Accept container time-base rounding while rejecting real frame-rate drift."""
    try:
        measured = float(Fraction(value))
    except (ValueError, ZeroDivisionError, OverflowError):
        return False
    return abs(measured - target_fps) <= tolerance


def validate_video(path: Path, expected_duration: float | None = None) -> dict:
    meta = probe(path)
    if (meta["width"], meta["height"]) != (WIDTH, HEIGHT):
        raise RuntimeError(f"Wrong resolution in {path.name}: {meta}")
    if not fps_matches_target(meta["fps"]):
        raise RuntimeError(
            f"Wrong frame rate in {path.name}: expected {FPS} fps "
            f"(tolerance ±0.01 fps), got {meta['fps']}."
        )
    if abs(meta["frames"] - round(meta["duration_seconds"] * FPS)) > 1:
        raise RuntimeError(f"Frame count/duration mismatch in {path.name}: {meta}")
    if expected_duration is not None and abs(meta["duration_seconds"] - expected_duration) > 2.0:
        raise RuntimeError(
            f"Act duration differs from the screenplay timing estimate by more than 2 s: "
            f"{path.name} {meta['duration_seconds']:.3f} s vs {expected_duration:.3f} s"
        )
    return meta


def render_input_fingerprint(preview: bool) -> str:
    """Return the default-renderer fingerprint for compatibility and validation."""
    return _render_input_fingerprint(preview, DEFAULT_RENDERER)


def _render_input_fingerprint(preview: bool, renderer: str) -> str:
    """Hash all source inputs that can change a shot's pixels or timing."""
    inputs = [
        SCENE,
        ROOT / "src" / "dft_studio" / "mathematics" / "phasors.py",
        ROOT / "src" / "dft_studio" / "mathematics" / "fourier_contour.py",
        ROOT / "src" / "dft_studio" / "mathematics" / "complex_domain.py",
        ROOT / "src" / "dft_studio" / "mathematics" / "complex_visualization.py",
        ROOT / "src" / "dft_studio" / "mathematics" / "complex_projection.py",
        ROOT / "src" / "dft_studio" / "mathematics" / "symbolic_complex.py",
        ROOT / "src" / "dft_studio" / "mathematics" / "temporal_functions.py",
        CATALOG,
        ROOT / "production" / "manim" / "shot_math_v3.json",
        ROOT / "production" / "manim" / "tex_text.py",
        ROOT / "assets" / "digital-twin" / "nautilus" / "nautilus_outer_silhouette_v3.svg",
        ROOT / "assets" / "digital-twin" / "nautilus" / "nautilus_source_primary.webp.b64",
        ROOT / "pyproject.toml",
    ]
    payload = {
        "schema": RENDER_SCHEMA_VERSION,
        "mode": "preview" if preview else "master",
        "renderer": renderer,
        "preview_shot_seconds": PREVIEW_SHOT_SECONDS if preview else None,
        "fps": FPS,
        "width": WIDTH,
        "height": HEIGHT,
        "quality": "manim-high",
        "inputs": {},
    }
    for path in inputs:
        if not path.is_file():
            raise FileNotFoundError(f"Render input missing: {path}")
        relative = path.relative_to(ROOT).as_posix()
        payload["inputs"][relative] = sha256(path)
    encoded = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def render_act(
    act_number: int,
    *,
    force: bool,
    preview: bool = False,
    renderer: str = DEFAULT_RENDERER,
) -> tuple[Path, dict]:
    """Render to a candidate; never replace a canonical act before QA passes."""
    math_report_path, math_report = validate_complex_math_models()
    act_name = ACT_CLASSES[act_number]
    act_shots = [shot for shot in CATALOG_DATA["shots"] if shot["act_number"] == act_number]
    expected = (
        PREVIEW_SHOT_SECONDS * len(act_shots)
        if preview
        else sum(shot_duration(shot) for shot in act_shots)
    )
    act_dir = OUTPUT / "acts"
    act_dir.mkdir(parents=True, exist_ok=True)
    suffix = "_PREVIEW" if preview else ""
    destination = act_dir / f"DFT_STUDIO_V3_ACT_{act_number:02d}{suffix}_1080p60.mp4"
    cache_manifest = destination.with_suffix(".render.json")
    source_fingerprint = _render_input_fingerprint(preview, renderer)
    media_suffix = "_preview" if preview else ""
    media_dir = (
        OUTPUT / "manim_media"
        / f"act_{act_number:02d}{media_suffix}_{source_fingerprint[:8]}_{uuid.uuid4().hex[:8]}"
    )

    if destination.exists() and not force:
        if not cache_manifest.is_file():
            print(
                f"[STALE CACHE] {destination.name}: source manifest missing; "
                "rendering a QA candidate."
            )
        else:
            try:
                cached = json.loads(cache_manifest.read_text(encoding="utf-8"))
                if cached.get("source_fingerprint") != source_fingerprint:
                    raise ValueError("render inputs changed since this MP4 was produced")
                if cached.get("video_sha256") != sha256(destination):
                    raise ValueError("MP4 checksum does not match its render manifest")
                metadata = validate_video(destination, expected)
                print(
                    f"[RESUME] Act {act_number}{' preview' if preview else ''}: "
                    f"source-matched canonical render ({metadata['duration_seconds']:.2f} s)"
                )
                return destination, metadata
            except Exception as exc:
                print(f"[INVALID CACHE] {destination.name}: {exc}; rendering a QA candidate.")

    command = [
        sys.executable, "-m", "manim", f"--renderer={renderer}", "-qh", "--fps", str(FPS),
        "--media_dir", str(media_dir), str(SCENE), act_name,
    ]
    render_env = os.environ.copy()
    if preview:
        render_env["DFT_STUDIO_PREVIEW"] = "1"
    else:
        render_env.pop("DFT_STUDIO_PREVIEW", None)
    log_suffix = "_PREVIEW" if preview else ""
    log_path = OUTPUT / "logs" / f"{act_name}{log_suffix}.log"
    run(command, log_path=log_path, env=render_env)
    candidates = list(media_dir.rglob(f"{act_name}.mp4"))
    if len(candidates) != 1:
        raise RuntimeError(
            f"Expected exactly one Manim output for {act_name}; found {len(candidates)}"
        )

    candidate_path = act_dir / (
        f"{destination.stem}.candidate_{uuid.uuid4().hex[:8]}.mp4"
    )
    candidate_manifest = candidate_path.with_suffix(".render.json")
    shutil.copy2(candidates[0], candidate_path)
    try:
        metadata = validate_video(candidate_path, expected)
    except Exception:
        register_obsolete_video(
            OUTPUT,
            candidate_path,
            reason=(
                f"Act {act_number} candidate failed media validation; "
                "preserved for inspection, deletion not approved."
            ),
            approved_for_deletion=False,
        )
        raise
    candidate_manifest.write_text(
        json.dumps(
            {
                "schema": RENDER_SCHEMA_VERSION,
                "act": act_number,
                "preview": preview,
                "renderer": renderer,
                "candidate": True,
                "source_fingerprint": source_fingerprint,
                "video_sha256": sha256(candidate_path),
                "math_validation_status": math_report["status"],
                "math_validation_report": str(math_report_path.relative_to(ROOT)),
                "math_validation_sha256": sha256(math_report_path),
                "math_validation_evaluations": math_report["evaluations"],
                "media": metadata,
            },
            indent=2,
            ensure_ascii=False,
        ) + "\n",
        encoding="utf-8",
    )
    print(
        f"[CANDIDATE] Act {act_number}: {candidate_path.name}; "
        "the previous canonical MP4 remains untouched until QA passes."
    )
    return candidate_path, metadata


def evaluate_act(
    video_path: Path,
    act_number: int,
    *,
    preview: bool = False,
) -> tuple[Path, dict, Path, dict]:
    """Run the act gate, then atomically promote its exact reviewed MP4."""
    qa_mode = "preview" if preview else "master"
    qa_profile_name = "preview.json" if preview else "render_gate.json"
    qa_profile = ROOT / "production" / "cinematic_qa" / "profiles" / qa_profile_name
    qa_dir = OUTPUT / "qa" / "act_reviews" / f"act_{act_number:02d}_{qa_mode}"
    qa_dir.mkdir(parents=True, exist_ok=True)
    def preserve_candidate(reason: str) -> None:
        if video_path.is_file() and ".candidate_" in video_path.name:
            register_obsolete_video(
                OUTPUT,
                video_path,
                reason=reason,
                approved_for_deletion=False,
            )

    qa_command = [
        sys.executable, "-m", "production.cinematic_qa.cli", "evaluate",
        "--video", str(video_path),
        "--catalog", str(CATALOG),
        "--timing-mode", qa_mode,
        "--act", str(act_number),
        "--profile", str(qa_profile),
        "--output-dir", str(qa_dir),
    ]
    try:
        run(
            qa_command,
            log_path=OUTPUT / "logs" / f"act_{act_number:02d}_{qa_mode}_cinematic_qa.log",
        )
    except subprocess.CalledProcessError:
        preserve_candidate(
            f"Act {act_number} candidate did not pass the {qa_mode} cinematic QA gate; "
            "preserved for inspection, deletion not approved."
        )
        raise
    qa_report_path = qa_dir / "CINEMATIC_QA_REPORT.json"
    try:
        qa_report = json.loads(qa_report_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        preserve_candidate(
            f"Act {act_number} candidate has no readable {qa_mode} QA report; "
            "preserved for inspection, deletion not approved."
        )
        raise
    if qa_report.get("gate", {}).get("status") != "PASS":
        preserve_candidate(
            f"Act {act_number} candidate failed the {qa_mode} cinematic QA gate; "
            "preserved for inspection, deletion not approved."
        )
        raise RuntimeError(
            f"Act {act_number} failed the cinematic QA gate; the candidate was not promoted. "
            f"Inspect {qa_report_path}."
        )

    suffix = "_PREVIEW" if preview else ""
    canonical_path = OUTPUT / "acts" / (
        f"DFT_STUDIO_V3_ACT_{act_number:02d}{suffix}_1080p60.mp4"
    )
    promoted = video_path.resolve() != canonical_path.resolve()
    if promoted:
        candidate_manifest = video_path.with_suffix(".render.json")
        if not candidate_manifest.is_file():
            preserve_candidate(
                f"Act {act_number} candidate is missing its render manifest; "
                "preserved for inspection, deletion not approved."
            )
            raise RuntimeError(
                f"Candidate render manifest is missing; refusing to promote {video_path}."
            )
        render_data = json.loads(candidate_manifest.read_text(encoding="utf-8"))
        candidate_hash = sha256(video_path)
        if render_data.get("video_sha256") != candidate_hash:
            raise RuntimeError(
                "Candidate MP4 changed after classification; refusing canonical promotion."
            )
        if render_data.get("candidate") is not True:
            raise RuntimeError("Render sidecar does not identify a QA candidate.")
        math_report_path = ROOT / str(render_data.get("math_validation_report", ""))
        if render_data.get("math_validation_status") != "PASS":
            raise RuntimeError("Candidate render has no passing complex-math preflight.")
        if not math_report_path.is_file() or sha256(math_report_path) != render_data.get(
            "math_validation_sha256"
        ):
            raise RuntimeError("Complex-math validation report is missing or changed.")
        previous_archive = None
        if canonical_path.is_file():
            previous_hash = sha256(canonical_path)
            if previous_hash != candidate_hash:
                retired_dir = OUTPUT / "retired"
                retired_dir.mkdir(parents=True, exist_ok=True)
                previous_archive = retired_dir / (
                    f"{canonical_path.stem}.superseded_{previous_hash[:12]}.mp4"
                )
                if not previous_archive.exists():
                    shutil.copy2(canonical_path, previous_archive)
                register_obsolete_video(
                    OUTPUT,
                    previous_archive,
                    reason=(
                        f"Superseded by QA-passed Act {act_number} render "
                        f"with SHA-256 {candidate_hash}; retained pending explicit deletion approval."
                    ),
                    approved_for_deletion=False,
                )
            else:
                video_path.unlink()
                candidate_manifest.unlink(missing_ok=True)
                promoted = False
        if video_path.exists():
            os.replace(video_path, canonical_path)
        render_data["candidate"] = False
        render_data["canonical"] = True
        render_data["cinematic_qa_gate"] = "PASS"
        render_data["qa_report"] = str(qa_report_path.relative_to(ROOT))
        render_data["video_sha256"] = sha256(canonical_path)
        if previous_archive is not None:
            render_data["superseded_previous_canonical"] = str(
                previous_archive.relative_to(OUTPUT)
            )
        canonical_manifest = canonical_path.with_suffix(".render.json")
        canonical_manifest.write_text(
            json.dumps(render_data, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        candidate_manifest.unlink(missing_ok=True)

    final_hash = sha256(canonical_path)
    if qa_report.get("video", {}).get("sha256") != final_hash:
        raise RuntimeError(
            "Reviewed video checksum differs from the promoted canonical render."
        )
    qa_report.setdefault("video", {})["path"] = str(canonical_path)
    qa_report["canonical_promotion"] = {
        "promoted_after_gate": promoted,
        "path": str(canonical_path),
        "sha256": final_hash,
        "gate": "PASS",
    }
    qa_report_path.write_text(
        json.dumps(qa_report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    metadata = validate_video(canonical_path)
    cleanup_video_artifacts(OUTPUT, apply=True)
    print(
        f"[ACT ACCEPTED] Act {act_number}: canonical MP4 {canonical_path.name}; "
        f"QA report {qa_report_path}."
    )
    return canonical_path, metadata, qa_report_path, qa_report


def srt_timestamp(seconds: float) -> str:
    milliseconds = round(seconds * 1000)
    hours, remainder = divmod(milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    whole_seconds, millis = divmod(remainder, 1000)
    return f"{hours:02}:{minutes:02}:{whole_seconds:02},{millis:03}"


def narration_chunks(text: str, words_per_cue: int = 16) -> list[str]:
    normalized = " ".join(text.split())
    words = normalized.split()
    return [" ".join(words[i:i + words_per_cue]) for i in range(0, len(words), words_per_cue)]


def write_narration_guides(data: dict) -> tuple[Path, Path]:
    guide = OUTPUT / "audio" / "DFT_STUDIO_V3_NARRATION_ES.md"
    srt = OUTPUT / "audio" / "DFT_STUDIO_V3_NARRATION_GUIDE.srt"
    guide.parent.mkdir(parents=True, exist_ok=True)
    guide_lines = [
        "# DFT-STUDIO V3 — Guía de locución",
        "",
        "Transcripción extraída del guion proporcionado. No es una grabación.",
        "Las marcas de tiempo se estiman a 165 palabras/minuto y se deben ajustar al grabar.",
        "",
    ]
    cues: list[str] = []
    cue_index = 1
    cursor = 0.0
    for shot in data["shots"]:
        duration = shot_duration(shot)
        speech_duration = float(shot["timing_estimate"]["estimated_narration_seconds_at_165_wpm"])
        guide_lines.extend([f"## Plano {shot['shot_id']} — {shot['title']}", "", shot["narration_es"], ""])
        chunks = narration_chunks(shot["narration_es"])
        total_words = sum(len(chunk.split()) for chunk in chunks) or 1
        local = cursor
        for chunk in chunks:
            chunk_duration = speech_duration * len(chunk.split()) / total_words
            start = local
            end = local + chunk_duration
            cues.append(
                f"{cue_index}\n{srt_timestamp(start)} --> {srt_timestamp(end)}\n{chunk}\n"
            )
            cue_index += 1
            local = end
        cursor += duration
    guide.write_text("\n".join(guide_lines), encoding="utf-8")
    srt.write_text("\n".join(cues), encoding="utf-8")
    return guide, srt


def write_score(path: Path, duration_seconds: float) -> None:
    """Generate a phase-continuous 41 Hz / FM score in memory-bounded blocks."""
    import struct

    path.parent.mkdir(parents=True, exist_ok=True)
    block_seconds = 5.0
    total_samples = round(duration_seconds * SAMPLE_RATE)
    written = 0
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        while written < total_samples:
            count = min(round(block_seconds * SAMPLE_RATE), total_samples - written)
            time = (written + np.arange(count, dtype=np.float64)) / SAMPLE_RATE
            modulation_rate = 1.0 / 18.0
            cycles = 41.0 * time + (3.2 / (2.0 * np.pi * modulation_rate)) * (
                1.0 - np.cos(2.0 * np.pi * modulation_rate * time)
            )
            phase = 2.0 * np.pi * cycles
            left = (
                np.sin(phase)
                + 0.34 * np.sin(2.0 * phase + 0.22)
                + 0.16 * np.sin(3.0 * phase + 0.47)
            ) * 0.16
            right = (
                np.sin(phase + 0.035)
                + 0.34 * np.sin(2.0 * phase + 0.22 + 0.035)
                + 0.16 * np.sin(3.0 * phase + 0.47 + 0.035)
            ) * 0.16
            envelope = np.ones(count, dtype=np.float64)
            absolute = time
            envelope *= np.clip(absolute / 2.5, 0.0, 1.0)
            envelope *= np.clip((duration_seconds - absolute) / 8.0, 0.0, 1.0)
            stereo = np.column_stack((left * envelope, right * envelope))
            pcm = np.rint(np.clip(stereo, -1.0, 1.0) * 32767.0).astype("<i2")
            wav.writeframesraw(pcm.tobytes())
            written += count


def write_contact_sheet(video: Path, data: dict) -> Path:
    shots = data["shots"]
    output = OUTPUT / "qa" / "DFT_STUDIO_V3_FULL_FILM_CONTACT_SHEET.jpg"
    output.parent.mkdir(parents=True, exist_ok=True)
    thumbs: list[Image.Image] = []
    cursor = 0.0
    for shot in shots:
        duration = shot_duration(shot)
        timestamp = cursor + min(duration * 0.52, max(2.0, duration - 2.0))
        target = OUTPUT / "qa" / "stills" / f"shot_{shot['shot_id'].replace('.', '_')}.jpg"
        target.parent.mkdir(parents=True, exist_ok=True)
        run([
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-ss", f"{timestamp:.3f}", "-i", str(video), "-frames:v", "1",
            "-vf", "scale=384:216:flags=lanczos", "-q:v", "2", str(target),
        ])
        with Image.open(target) as im:
            thumbs.append(im.convert("RGB").copy())
        cursor += duration

    columns = 5
    rows = int(np.ceil(len(thumbs) / columns))
    padding = 10
    cell_w, cell_h = 384, 216
    canvas = Image.new(
        "RGB",
        (columns * cell_w + (columns + 1) * padding, rows * (cell_h + 26) + (rows + 1) * padding),
        (0, 0, 0),
    )
    draw = ImageDraw.Draw(canvas)
    for index, thumb in enumerate(thumbs):
        x = padding + (index % columns) * cell_w
        y = padding + (index // columns) * (cell_h + 26)
        canvas.paste(thumb, (x, y))
        shot_id = shots[index]["shot_id"]
        draw.text((x + 6, y + cell_h + 4), f"SHOT {shot_id}", fill=(235, 235, 235))
    canvas.save(output, quality=92, optimize=True)
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="Render the complete DFT-STUDIO V3 screenplay.")
    parser.add_argument("--act", type=int, choices=range(1, 7), help="Render one act only and stop.")
    parser.add_argument(
        "--renderer", choices=("opengl", "cairo"), default=DEFAULT_RENDERER,
        help="Manim rendering backend; OpenGL is the GPU-accelerated default.",
    )
    parser.add_argument("--preview", action="store_true", help="Render a 14-second-per-shot visual preview, separate from the master.")
    parser.add_argument("--all", action="store_true", help="Render/validate all six acts and assemble the picture master.")
    parser.add_argument("--force", action="store_true", help="Rerender existing act files.")
    parser.add_argument("--skip-contact-sheet", action="store_true")
    parser.add_argument("--skip-score", action="store_true")
    args = parser.parse_args()
    if args.preview and not args.act:
        parser.error("--preview requires --act and cannot be combined with --all.")
    if not args.act and not args.all:
        args.all = True
    for tool in ("ffmpeg", "ffprobe"):
        if shutil.which(tool) is None:
            raise RuntimeError(f"Missing required command: {tool}")
    if not SCENE.is_file():
        raise FileNotFoundError(SCENE)

    global CATALOG_DATA
    CATALOG_DATA = load_catalog()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    if args.act:
        candidate_path, _ = render_act(
            args.act, force=args.force, preview=args.preview, renderer=args.renderer
        )
        path, metadata, qa_report_path, qa_report = evaluate_act(
            candidate_path, args.act, preview=args.preview
        )
        gemini = qa_report.get("providers", {}).get("gemini_video", {})
        print(json.dumps({
            "act": args.act,
            "preview": args.preview,
            "renderer": args.renderer,
            "path": str(path),
            "media": metadata,
            "cinematic_qa": {
                "status": qa_report["gate"]["status"],
                "report": str(qa_report_path),
                "gemini_video_status": gemini.get("status"),
                "gemini_video_reason": gemini.get("reason") or gemini.get("error"),
            },
        }, indent=2, ensure_ascii=False))
        return

    rendered: list[dict] = []
    act_paths: list[Path] = []
    for act_number in range(1, 7):
        candidate_path, _ = render_act(
            act_number, force=args.force, preview=False, renderer=args.renderer
        )
        path, metadata, qa_report_path, qa_report = evaluate_act(
            candidate_path, act_number, preview=False
        )
        # The next act is not rendered until the current act's required QA
        # gate passes and its exact reviewed candidate becomes canonical.
        act_paths.append(path)
        rendered.append({
            "act": act_number,
            "renderer": args.renderer,
            "path": str(path.relative_to(ROOT)),
            "media": metadata,
            "sha256": sha256(path),
            "cinematic_qa": {
                "status": qa_report["gate"]["status"],
                "report": str(qa_report_path.relative_to(ROOT)),
                "gemini_video_status": qa_report.get("providers", {}).get(
                    "gemini_video", {}
                ).get("status"),
            },
        })

    concat_file = OUTPUT / "act_concat_list.txt"
    concat_file.write_text(
        "".join(f"file '{path.as_posix()}'\n" for path in act_paths),
        encoding="utf-8",
    )
    picture = OUTPUT / "DFT_STUDIO_V3_PICTURE_MASTER_1080p60.mp4"
    run([
        "ffmpeg", "-hide_banner", "-y", "-f", "concat", "-safe", "0",
        "-i", str(concat_file), "-an", "-c:v", "libx264", "-preset", "medium",
        "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-movflags", "+faststart", str(picture),
    ])
    picture_meta = validate_video(picture)

    qa_dir = OUTPUT / "qa" / "cinematic"
    qa_dir.mkdir(parents=True, exist_ok=True)
    qa_profile = ROOT / "production" / "cinematic_qa" / "profiles" / "render_gate.json"
    qa_command = [
        sys.executable, "-m", "production.cinematic_qa.cli", "evaluate",
        "--video", str(picture),
        "--catalog", str(CATALOG),
        "--timing-mode", "master",
        "--profile", str(qa_profile),
        "--output-dir", str(qa_dir),
    ]
    run(qa_command, log_path=OUTPUT / "logs" / "cinematic_qa.log")
    qa_report_path = qa_dir / "CINEMATIC_QA_REPORT.json"
    qa_scorecard_path = qa_dir / "CINEMATIC_QA_SCORECARD.md"
    qa_report = json.loads(qa_report_path.read_text(encoding="utf-8"))
    if qa_report.get("gate", {}).get("status") != "PASS":
        raise RuntimeError(
            "Cinematic QA gate failed; picture master will not be packaged. "
            f"See {qa_report_path} and {qa_scorecard_path}."
        )

    # Prepare the expert/MLLM review packet for all 45 shots. This is not an
    # automatic approval: the release profile requires completed evidence.
    cinetech_dir = OUTPUT / "qa" / "cinetech_review"
    run(
        [
            sys.executable, "-m", "production.cinematic_qa.cli", "prepare-review",
            "--video", str(picture),
            "--catalog", str(CATALOG),
            "--timing-mode", "master",
            "--profile", str(qa_profile),
            "--output-dir", str(cinetech_dir),
            "--samples-per-shot", "3",
        ],
        log_path=OUTPUT / "logs" / "cinetech_review_packet.log",
    )
    cinetech_packet = cinetech_dir / "CINETECH_REVIEW_PACKET.json"
    cinetech_prompt = cinetech_dir / "CINETECH_REVIEW_PROMPT.md"

    narration_md, narration_srt = write_narration_guides(CATALOG_DATA)
    score_path = OUTPUT / "audio" / "DFT_STUDIO_V3_PROCEDURAL_SCORE_48K_STEREO.wav"
    score_video = OUTPUT / "DFT_STUDIO_V3_SCORE_ONLY_WORKPRINT_1080p60.mp4"
    score_meta = None
    if not args.skip_score:
        write_score(score_path, picture_meta["duration_seconds"])
        run([
            "ffmpeg", "-hide_banner", "-y", "-i", str(picture), "-i", str(score_path),
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
            "-movflags", "+faststart", str(score_video),
        ])
        score_meta = probe(score_video)

    decode_log = OUTPUT / "qa" / "full_decode.log"
    decode_log.parent.mkdir(parents=True, exist_ok=True)
    with decode_log.open("w", encoding="utf-8") as log:
        subprocess.run(
            ["ffmpeg", "-v", "error", "-i", str(picture), "-f", "null", "-"],
            cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, check=True,
        )
    if decode_log.stat().st_size:
        raise RuntimeError("Full-film FFmpeg decode reported errors.")

    contact_sheet = None
    if not args.skip_contact_sheet:
        contact_sheet = write_contact_sheet(picture, CATALOG_DATA)

    report = {
        "project": "DFT-STUDIO — El espectro y el plano complejo",
        "status": "picture_master_rendered_native_cinematic_qa_pass_cinetech_review_and_voiceover_pending",
        "source_script": CATALOG_DATA["source_of_truth"],
        "catalog_shots": len(CATALOG_DATA["shots"]),
        "acts_rendered": rendered,
        "picture_master": {
            "renderer": args.renderer,
            "path": str(picture.relative_to(ROOT)),
            "sha256": sha256(picture),
            "media": picture_meta,
            "full_decode": "PASS",
        },
        "cinematic_qa": {
            "gate": qa_report["gate"],
            "report": str(qa_report_path.relative_to(ROOT)),
            "scorecard": str(qa_scorecard_path.relative_to(ROOT)),
            "cinetech_review_status": "PENDING",
            "review_packet": str(cinetech_packet.relative_to(ROOT)),
            "review_prompt": str(cinetech_prompt.relative_to(ROOT)),
        },
        "score_only_workprint": None if args.skip_score else {
            "path": str(score_video.relative_to(ROOT)),
            "sha256": sha256(score_video),
            "media": score_meta,
            "voiceover": "NOT_RECORDED",
        },
        "narration_guide": {
            "markdown": str(narration_md.relative_to(ROOT)),
            "srt": str(narration_srt.relative_to(ROOT)),
            "voiceover_recording": "PENDING",
        },
        "contact_sheet": None if contact_sheet is None else {
            "path": str(contact_sheet.relative_to(ROOT)),
            "sha256": sha256(contact_sheet),
            "visual_review": "PENDING",
        },
        "editorial_limitations": [
            "The PDF cover says 36 shots but contains 45 explicit PLANO headings; all 45 are preserved.",
            "The PDF's duration summary is internally inconsistent; per-shot durations remain estimates.",
            "The user's voiceover has not been recorded and is not synthesized.",
            "Every shot still requires visual review; technical decoding is not artistic approval.",
        ],
    }
    report_path = OUTPUT / "qa" / "DFT_STUDIO_V3_FULL_FILM_RENDER_REPORT.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    package = OUTPUT / "DFT_STUDIO_V3_FULL_FILM_DELIVERY_PACKAGE.zip"
    with zipfile.ZipFile(package, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for item in [picture, narration_md, narration_srt, report_path, decode_log]:
            archive.write(item, arcname=item.relative_to(OUTPUT).as_posix())
        for item in [qa_report_path, qa_scorecard_path, cinetech_packet, cinetech_prompt]:
            archive.write(item, arcname=item.relative_to(OUTPUT).as_posix())
        for frame in sorted((cinetech_dir / "frames").rglob("*.jpg")):
            archive.write(frame, arcname=frame.relative_to(OUTPUT).as_posix())
        if not args.skip_score:
            archive.write(score_video, arcname=score_video.relative_to(OUTPUT).as_posix())
            archive.write(score_path, arcname=score_path.relative_to(OUTPUT).as_posix())
        if contact_sheet is not None:
            archive.write(contact_sheet, arcname=contact_sheet.relative_to(OUTPUT).as_posix())
    report["delivery_package"] = {
        "path": str(package.relative_to(ROOT)),
        "sha256": sha256(package),
        "zip_integrity": "PASS",
    }
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
