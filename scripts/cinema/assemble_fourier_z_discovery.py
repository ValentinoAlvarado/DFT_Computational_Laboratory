"""Assemble the twelve-scene Fourier/Z discovery film and validate its master."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
from fractions import Fraction
from pathlib import Path
from typing import Any

from PIL import Image

COLUMNS = 4
THUMBNAIL_SIZE = (480, 270)


def run_checked(command: list[str]) -> subprocess.CompletedProcess[str]:
    """Run a media command and preserve useful diagnostics on failure."""
    result = subprocess.run(
        command,
        capture_output=True,
        check=False,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"Command failed ({result.returncode}): {' '.join(command)}\n"
            f"{result.stderr[-4000:]}"
        )
    return result


def probe_video(path: Path) -> dict[str, Any]:
    """Return validated stream and container metadata for one MP4."""
    result = run_checked(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=codec_name,width,height,avg_frame_rate,nb_frames,pix_fmt",
            "-show_entries",
            "format=duration,size",
            "-of",
            "json",
            str(path),
        ]
    )
    metadata = json.loads(result.stdout)
    streams = metadata.get("streams", [])
    if not streams:
        raise ValueError(f"No video stream found in {path}.")
    stream = streams[0]
    container = metadata.get("format", {})
    return {
        "path": str(path.resolve()),
        "codec": stream.get("codec_name"),
        "width": int(stream["width"]),
        "height": int(stream["height"]),
        "fps": float(Fraction(stream["avg_frame_rate"])),
        "frame_rate": stream["avg_frame_rate"],
        "frames": int(stream.get("nb_frames") or 0),
        "pixel_format": stream.get("pix_fmt"),
        "duration_seconds": float(container["duration"]),
        "size_bytes": int(container.get("size") or 0),
    }


def sha256(path: Path) -> str:
    """Hash a completed output in bounded memory."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def concat_file_line(path: Path) -> str:
    """Quote an absolute path for FFmpeg's concat demuxer."""
    normalized = path.resolve().as_posix()
    escaped = normalized.replace("'", r"'\''")
    return f"file '{escaped}'"


def make_contact_sheet(
    videos: list[tuple[dict[str, Any], dict[str, Any]]],
    output_path: Path,
    temporary_directory: Path,
) -> None:
    """Extract one representative frame from every scene and tile them."""
    rows = (len(videos) + COLUMNS - 1) // COLUMNS
    sheet = Image.new(
        "RGB",
        (COLUMNS * THUMBNAIL_SIZE[0], rows * THUMBNAIL_SIZE[1]),
        (7, 11, 19),
    )
    for index, (scene, metadata) in enumerate(videos):
        frame_path = temporary_directory / f"{scene['id']}.jpg"
        midpoint = max(0.0, metadata["duration_seconds"] * 0.5)
        run_checked(
            [
                "ffmpeg",
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-ss",
                f"{midpoint:.3f}",
                "-i",
                metadata["path"],
                "-frames:v",
                "1",
                "-q:v",
                "2",
                str(frame_path),
            ]
        )
        with Image.open(frame_path) as source:
            thumbnail = source.convert("RGB")
            thumbnail.thumbnail(THUMBNAIL_SIZE, Image.Resampling.LANCZOS)
        x = (index % COLUMNS) * THUMBNAIL_SIZE[0]
        y = (index // COLUMNS) * THUMBNAIL_SIZE[1]
        sheet.paste(thumbnail, (x, y))
    sheet.save(output_path, quality=92, optimize=True)


def assemble(args: argparse.Namespace) -> dict[str, Any]:
    """Validate ordered scene files, concatenate and decode the picture master."""
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    scenes = manifest["scenes"]
    scene_names = [scene["class"] for scene in scenes]
    provided = {path.stem: path.resolve() for path in args.videos}
    if len(provided) != len(args.videos):
        raise ValueError("Duplicate scene video filenames were supplied.")
    missing = [name for name in scene_names if name not in provided]
    unexpected = sorted(set(provided) - set(scene_names))
    if missing or unexpected:
        raise ValueError(f"Scene list mismatch; missing={missing}, unexpected={unexpected}.")

    ordered: list[tuple[dict[str, Any], dict[str, Any]]] = []
    for scene in scenes:
        path = provided[scene["class"]]
        if not path.is_file():
            raise FileNotFoundError(path)
        metadata = probe_video(path)
        if metadata["codec"] != "h264":
            raise ValueError(f"{path.name}: expected H.264, got {metadata['codec']}.")
        if (metadata["width"], metadata["height"]) != (
            args.expected_width,
            args.expected_height,
        ):
            raise ValueError(f"{path.name}: unexpected frame dimensions.")
        if abs(metadata["fps"] - args.expected_fps) > 0.01:
            raise ValueError(f"{path.name}: unexpected frame rate {metadata['frame_rate']}.")
        scene_scale = (
            manifest["render_profiles"]["preview"]["duration_scale"]
            if args.preview
            else manifest["render_profiles"]["production"]["duration_scale"]
        )
        expected_scene = float(scene["duration_seconds"]) * float(scene_scale)
        scene_tolerance = 1.5 if args.preview else 0.5
        if abs(metadata["duration_seconds"] - expected_scene) > scene_tolerance:
            raise ValueError(
                f"{path.name}: expected {expected_scene:.3f}s, "
                f"got {metadata['duration_seconds']:.3f}s."
            )
        ordered.append((scene, metadata))

    args.output_dir.mkdir(parents=True, exist_ok=True)
    prefix = "PREVIEW_720p24" if args.preview else "PICTURE_MASTER_1080p60"
    master_path = args.output_dir / f"DFT_STUDIO_FOURIER_Z_DISCOVERY_{prefix}.mp4"
    concat_path = args.output_dir / ".fourier_z_discovery_concat.txt"
    concat_path.write_text(
        "\n".join(concat_file_line(Path(metadata["path"])) for _, metadata in ordered)
        + "\n",
        encoding="utf-8",
    )
    try:
        run_checked(
            [
                "ffmpeg",
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(concat_path),
                "-c",
                "copy",
                "-movflags",
                "+faststart",
                str(master_path),
            ]
        )
    finally:
        concat_path.unlink(missing_ok=True)

    master = probe_video(master_path)
    scene_total = sum(float(scene["duration_seconds"]) for scene in scenes)
    duration_scale = (
        float(manifest["render_profiles"]["preview"]["duration_scale"])
        if args.preview
        else float(manifest["render_profiles"]["production"]["duration_scale"])
    )
    expected_total = scene_total * duration_scale
    tolerance = max(15.0, expected_total * 0.02) if args.preview else 2.0
    if abs(master["duration_seconds"] - expected_total) > tolerance:
        raise ValueError(
            f"Master duration mismatch: expected approximately {expected_total:.3f}s, "
            f"got {master['duration_seconds']:.3f}s (tolerance {tolerance:.3f}s)."
        )
    if master["width"] != args.expected_width or master["height"] != args.expected_height:
        raise ValueError("Assembled master has unexpected frame dimensions.")
    if abs(master["fps"] - args.expected_fps) > 0.01:
        raise ValueError("Assembled master has an unexpected frame rate.")

    decode = run_checked(
        [
            "ffmpeg",
            "-hide_banner",
            "-v",
            "error",
            "-i",
            str(master_path),
            "-f",
            "null",
            "-",
        ]
    )
    del decode

    contact_sheet = args.output_dir / "fourier_z_discovery_contact_sheet.jpg"
    with tempfile.TemporaryDirectory(
        prefix="fourier-z-contact-",
        dir=args.output_dir,
    ) as temporary:
        make_contact_sheet(ordered, contact_sheet, Path(temporary))

    report = {
        "status": "PASS",
        "production_id": manifest["production_id"],
        "preview": bool(args.preview),
        "scene_order": [scene["id"] for scene, _ in ordered],
        "expected_scene_duration_seconds": scene_total,
        "expected_render_duration_seconds": expected_total,
        "master": {
            **master,
            "sha256": sha256(master_path),
        },
        "contact_sheet": str(contact_sheet.resolve()),
        "audio_policy": "silent picture master; narration and final mix remain separate",
        "scenes": [
            {
                "scene_id": scene["id"],
                "class": scene["class"],
                "expected_duration_seconds": float(scene["duration_seconds"]) * duration_scale,
                **metadata,
                "sha256": sha256(Path(metadata["path"])),
            }
            for scene, metadata in ordered
        ],
        "full_decode": "PASS",
    }
    report_path = args.output_dir / "fourier_z_discovery_master_qa.json"
    report_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return {
        "master_path": str(master_path.resolve()),
        "duration_seconds": master["duration_seconds"],
        "contact_sheet": str(contact_sheet.resolve()),
        "qa_report": str(report_path.resolve()),
        "status": "PASS",
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Assemble and validate the twelve-scene Fourier/Z discovery film."
    )
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--expected-width", type=int, required=True)
    parser.add_argument("--expected-height", type=int, required=True)
    parser.add_argument("--expected-fps", type=float, required=True)
    parser.add_argument("--preview", action="store_true")
    parser.add_argument(
        "--video",
        dest="videos",
        type=Path,
        action="append",
        required=True,
        help="Rendered scene MP4 path; provide once per scene in any order.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        raise RuntimeError("Both ffmpeg and ffprobe must be available on PATH.")
    result = assemble(args)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
