"""Inspect a rendered Outside In preview and export compact render-QA artifacts.

The report checks container metadata and successful frame extraction. It does not
replace human review of the MP4, contact sheet, composition or motion quality.
"""

from __future__ import annotations

import argparse
import csv
from datetime import UTC, datetime
from fractions import Fraction
import json
from pathlib import Path
import shutil
import subprocess

import numpy as np
from PIL import Image, ImageDraw


FIELDNAMES = (
    "record_type",
    "sample_index",
    "time_seconds",
    "duration_seconds",
    "width",
    "height",
    "fps",
    "codec_name",
    "pixel_format",
    "frame_count",
    "mean_luminance",
    "std_luminance",
    "near_black_fraction",
    "mean_abs_difference_previous",
    "contact_sheet",
)


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=None)
    parser.add_argument("--expected-width", type=int, default=1280)
    parser.add_argument("--expected-height", type=int, default=720)
    parser.add_argument("--expected-fps", type=float, default=24.0)
    parser.add_argument("--fps-tolerance", type=float, default=0.05)
    parser.add_argument("--sample-count", type=int, default=9)
    return parser.parse_args()


def _run(command: list[str]) -> str:
    result = subprocess.run(command, check=False, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(
            f"Command failed ({result.returncode}): {' '.join(command)}\n{result.stderr[-4000:]}"
        )
    return result.stdout


def _fraction(value: str | None) -> float:
    if not value or value in {"N/A", "0/0"}:
        return 0.0
    return float(Fraction(value))


def _probe(video: Path) -> dict[str, object]:
    raw = _run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=codec_name,width,height,r_frame_rate,avg_frame_rate,nb_frames,pix_fmt,duration",
            "-show_entries",
            "format=duration",
            "-of",
            "json",
            str(video),
        ]
    )
    payload = json.loads(raw)
    streams = payload.get("streams", [])
    if not streams:
        raise RuntimeError("ffprobe found no video stream.")
    stream = streams[0]
    format_data = payload.get("format", {})
    duration = float(stream.get("duration") or format_data.get("duration") or 0.0)
    fps = _fraction(stream.get("avg_frame_rate")) or _fraction(stream.get("r_frame_rate"))
    frame_count_value = stream.get("nb_frames")
    frame_count = (
        int(frame_count_value)
        if frame_count_value not in (None, "N/A")
        else int(round(duration * fps))
    )
    return {
        "codec_name": str(stream.get("codec_name", "")),
        "width": int(stream.get("width", 0)),
        "height": int(stream.get("height", 0)),
        "fps": fps,
        "pixel_format": str(stream.get("pix_fmt", "")),
        "duration_seconds": duration,
        "frame_count": frame_count,
    }


def _extract_frame(video: Path, timestamp: float, destination: Path) -> None:
    _run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-ss",
            f"{timestamp:.6f}",
            "-i",
            str(video),
            "-frames:v",
            "1",
            "-vf",
            "scale=480:-2",
            "-y",
            str(destination),
        ]
    )
    if not destination.is_file() or destination.stat().st_size == 0:
        raise RuntimeError(f"Frame extraction produced no output at {destination}.")


def _build_contact_sheet(images: list[tuple[float, Image.Image]], path: Path) -> None:
    if not images:
        raise ValueError("No frames were extracted.")
    thumb_width, thumb_height = 480, 270
    label_height = 32
    columns = 3
    rows = (len(images) + columns - 1) // columns
    sheet = Image.new(
        "RGB",
        (columns * thumb_width, rows * (thumb_height + label_height)),
        "#10131B",
    )
    draw = ImageDraw.Draw(sheet)
    for index, (timestamp, source) in enumerate(images):
        row, column = divmod(index, columns)
        left = column * thumb_width
        top = row * (thumb_height + label_height)
        thumb = source.convert("RGB").resize((thumb_width, thumb_height))
        sheet.paste(thumb, (left, top))
        draw.text(
            (left + 10, top + thumb_height + 7),
            f"t = {timestamp:.3f} s",
            fill="#FFFFFF",
        )
    sheet.save(path, quality=92)


def main() -> int:
    args = _parse_args()
    video = args.video.expanduser().resolve()
    if not video.is_file():
        raise FileNotFoundError(video)
    if shutil.which("ffprobe") is None or shutil.which("ffmpeg") is None:
        raise RuntimeError("Both ffprobe and ffmpeg must be available on PATH.")
    if args.sample_count < 3:
        raise ValueError("--sample-count must be at least 3.")
    if args.fps_tolerance < 0.0:
        raise ValueError("--fps-tolerance must be non-negative.")

    metadata = _probe(video)
    output_dir = (
        args.output_dir.resolve()
        if args.output_dir is not None
        else video.parent / "qa"
    )
    frames_dir = output_dir / "sample_frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    duration = float(metadata["duration_seconds"])
    last_sample_time = max(0.0, duration - 1.0 / max(metadata["fps"], 1.0))
    timestamps = np.linspace(0.0, last_sample_time, args.sample_count)
    samples: list[tuple[float, Image.Image]] = []
    rows: list[dict[str, object]] = []
    previous_pixels: np.ndarray | None = None

    for index, timestamp in enumerate(timestamps):
        frame_path = frames_dir / f"sample_{index:02d}.jpg"
        _extract_frame(video, float(timestamp), frame_path)
        image = Image.open(frame_path).convert("RGB")
        pixels = np.asarray(image, dtype=np.uint8)
        luminance = np.asarray(image.convert("L"), dtype=np.float64)
        difference = (
            ""
            if previous_pixels is None
            else float(
                np.mean(
                    np.abs(
                        pixels.astype(np.float32) - previous_pixels.astype(np.float32)
                    )
                )
            )
        )
        rows.append(
            {
                "record_type": "sample_frame",
                "sample_index": index,
                "time_seconds": float(timestamp),
                "duration_seconds": "",
                "width": "",
                "height": "",
                "fps": "",
                "codec_name": "",
                "pixel_format": "",
                "frame_count": "",
                "mean_luminance": float(np.mean(luminance)),
                "std_luminance": float(np.std(luminance)),
                "near_black_fraction": float(np.mean(luminance < 8.0)),
                "mean_abs_difference_previous": difference,
                "contact_sheet": "",
            }
        )
        samples.append((float(timestamp), image.copy()))
        previous_pixels = pixels

    contact_sheet = output_dir / "contact_sheet.jpg"
    _build_contact_sheet(samples, contact_sheet)

    width_ok = metadata["width"] == args.expected_width
    height_ok = metadata["height"] == args.expected_height
    fps_ok = abs(float(metadata["fps"]) - args.expected_fps) <= args.fps_tolerance
    duration_ok = duration > 0.0
    extraction_ok = len(samples) == args.sample_count
    status = "PASS" if all((width_ok, height_ok, fps_ok, duration_ok, extraction_ok)) else "FAIL"

    rows.insert(
        0,
        {
            "record_type": "video_summary",
            "sample_index": "",
            "time_seconds": "",
            "duration_seconds": duration,
            "width": metadata["width"],
            "height": metadata["height"],
            "fps": metadata["fps"],
            "codec_name": metadata["codec_name"],
            "pixel_format": metadata["pixel_format"],
            "frame_count": metadata["frame_count"],
            "mean_luminance": "",
            "std_luminance": "",
            "near_black_fraction": "",
            "mean_abs_difference_previous": "",
            "contact_sheet": contact_sheet.as_posix(),
        },
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "render_qa.csv"
    json_path = output_dir / "render_manifest.json"
    with csv_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)

    manifest = {
        "created_at_utc": datetime.now(UTC).isoformat(),
        "status": status,
        "video": video.as_posix(),
        "metadata": metadata,
        "expected": {
            "width": args.expected_width,
            "height": args.expected_height,
            "fps": args.expected_fps,
            "fps_tolerance": args.fps_tolerance,
            "sample_count": args.sample_count,
        },
        "checks": {
            "width": width_ok,
            "height": height_ok,
            "fps": fps_ok,
            "duration": duration_ok,
            "frame_extraction": extraction_ok,
        },
        "sample_frame_directory": frames_dir.as_posix(),
        "contact_sheet": contact_sheet.as_posix(),
        "render_qa_csv": csv_path.as_posix(),
        "visual_review_required": True,
        "interpretation": (
            "Metadata and sample extraction checks only. This report does not assess "
            "mathematical correctness, continuity, composition, clipping, aliasing or "
            "artistic approval. Review the MP4 and contact sheet manually."
        ),
    }
    json_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(manifest, indent=2, ensure_ascii=False, allow_nan=False))
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
