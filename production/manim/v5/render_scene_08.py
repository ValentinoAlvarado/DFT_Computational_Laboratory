"""Render and verify the exact Scene 08 picture master.

The output is a silent picture master; narration is intentionally kept on a
separate audio track under the film's production specification.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCENE_FILE = Path(__file__).resolve().parent / "scene_08_nautilus_complex_epicycles.py"
OUTPUT_DIR = ROOT / "outputs" / "scene_08_nautilus"
SCENE_CLASS = "Scene08NautilusComplexEpicycles"
EXPECTED_FRAMES = 12_300
EXPECTED_SECONDS = 205.0
EXPECTED_FPS = 60


def run(command: list[str]) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, cwd=ROOT, check=True)


def probe(path: Path) -> dict[str, object]:
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-count_frames",
            "-show_entries",
            (
                "stream=codec_name,codec_type,width,height,pix_fmt,"
                "avg_frame_rate,nb_read_frames"
            ),
            "-show_entries", "format=duration,size",
            "-of", "json", str(path),
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    data = json.loads(result.stdout)
    streams = [stream for stream in data["streams"] if stream.get("codec_type") == "video"]
    if len(streams) != 1:
        raise RuntimeError(f"Expected one video stream, found {len(streams)}")
    stream = streams[0]
    return {
        "codec": stream.get("codec_name"),
        "width": int(stream["width"]),
        "height": int(stream["height"]),
        "pixel_format": stream.get("pix_fmt"),
        "fps": stream.get("avg_frame_rate"),
        "frame_count": int(stream.get("nb_read_frames", 0)),
        "duration_seconds": float(data["format"]["duration"]),
        "size_bytes": int(data["format"].get("size", 0)),
    }


def validate(metadata: dict[str, object], quality: str) -> None:
    expected_size = (1920, 1080) if quality == "h" else (1280, 720)
    if (metadata["width"], metadata["height"]) != expected_size:
        raise RuntimeError(f"Wrong resolution: {metadata}")
    if metadata["frame_count"] != EXPECTED_FRAMES:
        raise RuntimeError(
            f"Wrong frame count: {metadata['frame_count']}; expected {EXPECTED_FRAMES}"
        )
    if abs(float(metadata["duration_seconds"]) - EXPECTED_SECONDS) > 1e-6:
        raise RuntimeError(
            f"Wrong duration: {metadata['duration_seconds']}; expected {EXPECTED_SECONDS}"
        )
    if metadata["fps"] != "60/1":
        raise RuntimeError(f"Wrong frame rate: {metadata['fps']}; expected 60/1")
    if metadata["codec"] != "h264" or metadata["pixel_format"] != "yuv420p":
        raise RuntimeError(f"Wrong delivery codec/pixel format: {metadata}")


def render(quality: str = "h") -> Path:
    if quality not in {"h", "m"}:
        raise ValueError("quality must be 'h' (1080p) or 'm' (720p)")
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("FFmpeg and FFprobe are required to verify the master")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    media_dir = OUTPUT_DIR / "_manim_media"
    if media_dir.exists():
        shutil.rmtree(media_dir)
    run(
        [
            sys.executable, "-m", "manim",
            "--renderer=cairo",
            "--resolution", "1920,1080" if quality == "h" else "1280,720",
            "--fps", str(EXPECTED_FPS), "--disable_caching",
            "--media_dir", str(media_dir), str(SCENE_FILE), SCENE_CLASS,
        ]
    )
    candidates = list(media_dir.rglob(f"{SCENE_CLASS}.mp4"))
    if len(candidates) != 1:
        raise FileNotFoundError(f"Expected one rendered MP4; found {len(candidates)}")
    output = OUTPUT_DIR / (
        "SC08_NAUTILUS_1920x1080_60fps_205s.mp4"
        if quality == "h"
        else "SC08_NAUTILUS_1280x720_60fps_205s.mp4"
    )
    shutil.copy2(candidates[0], output)
    metadata = probe(output)
    validate(metadata, quality)
    manim_version = subprocess.run(
        [sys.executable, "-m", "manim", "--version"],
        cwd=ROOT, check=True, capture_output=True, text=True,
    ).stdout.strip()
    report = {
        "scene": "SC08",
        "class": SCENE_CLASS,
        "renderer": "Manim Community Edition / Cairo",
        "manim_version": manim_version,
        "target_seconds": EXPECTED_SECONDS,
        "target_fps": EXPECTED_FPS,
        "target_frames": EXPECTED_FRAMES,
        "render": metadata,
        "video": str(output.relative_to(ROOT)),
        "sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
        "narration": "separate voiceover track; picture master intentionally silent",
    }
    (OUTPUT_DIR / "render_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2, ensure_ascii=False), flush=True)
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="Render exact Scene 08 Nautilus picture master")
    parser.add_argument("--quality", choices=("h", "m"), default="h")
    args = parser.parse_args()
    render(args.quality)


if __name__ == "__main__":
    main()
