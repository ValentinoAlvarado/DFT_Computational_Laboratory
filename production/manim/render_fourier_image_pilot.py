"""Render and quantitatively validate the Fourier portrait-drawing pilot."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SCENE = Path(__file__).resolve().parent / "scenes" / "fourier_image_drawing.py"
OUTPUT = ROOT / "outputs" / "DFT_STUDIO_FOURIER_IMAGE_PILOT"


def run(command: list[str], env: dict[str, str]) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, cwd=ROOT, env=env, check=True)


def probe(path: Path) -> dict[str, object]:
    result = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "stream=codec_type,codec_name,width,height,avg_frame_rate,nb_frames",
            "-show_entries", "format=duration", "-of", "json", str(path),
        ],
        cwd=ROOT, check=True, capture_output=True, text=True,
    )
    data = json.loads(result.stdout)
    videos = [item for item in data["streams"] if item.get("codec_type") == "video"]
    if len(videos) != 1:
        raise RuntimeError(f"Expected one video stream; found {len(videos)}.")
    stream = videos[0]
    return {
        "codec": stream["codec_name"],
        "width": int(stream["width"]),
        "height": int(stream["height"]),
        "fps": float(Fraction(stream["avg_frame_rate"])),
        "duration_seconds": float(data["format"]["duration"]),
        "frame_count": int(stream["nb_frames"]) if stream.get("nb_frames") else None,
    }


def render(quality: str = "h", fps: int = 60) -> Path:
    if quality not in {"m", "h"} or fps not in {30, 60}:
        raise ValueError("Use quality m/h and frame rate 30/60.")
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("FFmpeg and FFprobe are required.")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    media_dir = OUTPUT / "_manim_media"
    if media_dir.exists():
        shutil.rmtree(media_dir)
    for old in OUTPUT.glob("*.mp4"):
        old.unlink()

    env = dict(os.environ)
    import_paths = [str(ROOT / "src"), str(SCENE.parent)]
    env["PYTHONPATH"] = os.pathsep.join(
        import_paths + ([env["PYTHONPATH"]] if env.get("PYTHONPATH") else [])
    )
    run(
        [
            sys.executable, "-m", "manim", f"-q{quality}", "--fps", str(fps),
            "--disable_caching", "--media_dir", str(media_dir), str(SCENE),
            "FourierPortraitDrawingPilot",
        ],
        env,
    )
    candidates = list(media_dir.rglob("FourierPortraitDrawingPilot.mp4"))
    if len(candidates) != 1:
        raise FileNotFoundError(f"Expected one pilot MP4; found {len(candidates)}.")
    destination = OUTPUT / f"fourier_portrait_reconstruction_{quality}_{fps}fps.mp4"
    shutil.copy2(candidates[0], destination)
    metadata = probe(destination)
    expected = (1920, 1080) if quality == "h" else (1280, 720)
    if (metadata["width"], metadata["height"]) != expected:
        raise RuntimeError(f"Wrong resolution: {metadata}.")
    if abs(metadata["fps"] - fps) > 0.01:
        raise RuntimeError(f"Wrong frame rate: {metadata}.")
    if not 15.0 <= metadata["duration_seconds"] <= 25.0:
        raise RuntimeError(
            f"Pilot duration must be 15–25 seconds; got {metadata['duration_seconds']}."
        )
    run(
        [
            "ffmpeg", "-hide_banner", "-y", "-i", str(destination),
            "-vf", "fps=1,scale=480:-1:flags=lanczos,tile=5x4:padding=12:margin=12",
            "-frames:v", "1", str(OUTPUT / "portrait_pilot_contact_sheet.png"),
        ],
        env,
    )

    from dft_studio.visualization.fourier_drawing import (
        contour_error_metrics,
        drawing_to_json,
        fit_fourier_contour,
        save_drawing_json,
        write_drawing_svg,
    )
    from dft_studio.visualization.reference_portrait import build_reference_portrait

    paths = build_reference_portrait()
    models = [fit_fourier_contour(path, sample_count=1024) for path in paths]
    orders = (1, 2, 4, 8, 12, 18)
    metrics_by_order = {}
    for order in orders:
        per_contour = [
            contour_error_metrics(
                path,
                model,
                order=order,
                validation_count=2048,
                include_model_diagnostics=(order == orders[-1]),
            )
            for path, model in zip(paths, models, strict=True)
        ]
        metrics_by_order[str(order)] = {
            "per_contour": per_contour,
            "mean_rmse": float(np.mean([item["rmse"] for item in per_contour])),
            "maximum_error": float(max(item["max_error"] for item in per_contour)),
        }
    metrics = metrics_by_order[str(orders[-1])]["per_contour"]
    data = drawing_to_json(
        paths, models,
        source_metadata={
            "source_type": "authored_vector_reference",
            "source_name": "anonymous_stylized_line_portrait",
            "reference_image_used": False,
            "coordinate_units": "artwork units",
            "parameterization": "uniform normalized arc length",
            "closed_and_open_paths_kept_separate": True,
            "maximum_fourier_order": 18,
            "discrete_coefficients": "FFT/N of uniformly arc-length-sampled points",
        },
    )
    save_drawing_json(data, OUTPUT / "portrait_fourier_geometry.json")
    write_drawing_svg(paths, OUTPUT / "portrait_target_vector.svg")
    report = {
        "pilot": "fourier-portrait-drawing",
        "render": metadata,
        "path_count": len(paths),
        "closed_path_count": sum(path.closed for path in paths),
        "open_path_count": sum(not path.closed for path in paths),
        "maximum_fourier_order": 18,
        "fourier_error_evolution_by_order": metrics_by_order,
        "per_contour_metrics_at_maximum_order": metrics,
        "mean_fourier_rmse": float(np.mean([item["rmse"] for item in metrics])),
        "maximum_contour_error": float(max(item["max_error"] for item in metrics)),
        "limitations": [
            (
                "The first pilot uses an authored anonymous vector portrait because no "
                "external reference image was supplied to the repository."
            ),
            "Raster extraction error cannot be measured without ground-truth vector geometry.",
            "The synthetic reference is not claimed to be an image-extraction result.",
        ],
        "video": str(destination.relative_to(ROOT)),
    }
    (OUTPUT / "pilot_metrics.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2, ensure_ascii=False), flush=True)
    return destination


def main() -> None:
    parser = argparse.ArgumentParser(description="Render the Fourier image drawing pilot.")
    parser.add_argument("--quality", choices=("m", "h"), default="h")
    parser.add_argument("--fps", choices=(30, 60), type=int, default=60)
    args = parser.parse_args()
    render(args.quality, args.fps)


if __name__ == "__main__":
    main()
