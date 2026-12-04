"""Render, synchronize and verify the 20-second portrait reconstruction pilot."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIM_DIR = Path(__file__).resolve().parent
OUTPUT = ROOT / "outputs" / "DFT_STUDIO_FOURIER_IMAGE_PILOT"
SCENE_FILE = MANIM_DIR / "scenes" / "fourier_image_portrait.py"
SCENES = ("FourierPortraitMainCamera", "FourierPortraitEpicycleCamera")
MODES = {"m": (1280, 720), "h": (1920, 1080)}
DURATION = 20.0


def run(command: list[str], env: dict[str, str]) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, cwd=ROOT, env=env, check=True)


def probe(path: Path) -> dict[str, object]:
    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries", "stream=codec_type,codec_name,width,height,avg_frame_rate,nb_frames",
            "-show_entries", "format=duration",
            "-of", "json",
            str(path),
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    info = json.loads(result.stdout)
    video = [item for item in info["streams"] if item.get("codec_type") == "video"]
    audio = [item for item in info["streams"] if item.get("codec_type") == "audio"]
    if len(video) != 1:
        raise RuntimeError(f"{path.name}: expected one video stream")
    stream = video[0]
    return {
        "codec": stream["codec_name"],
        "width": int(stream["width"]),
        "height": int(stream["height"]),
        "fps": float(Fraction(stream["avg_frame_rate"])),
        "duration": float(info["format"]["duration"]),
        "frames": int(stream["nb_frames"]) if stream.get("nb_frames") else None,
        "audio_streams": len(audio),
    }


def render(quality: str, fps: int) -> Path:
    if quality not in MODES or fps not in (30, 60):
        raise ValueError("Use quality m/h and frame rate 30/60.")
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("FFmpeg and FFprobe are required.")
    width, height = MODES[quality]
    OUTPUT.mkdir(parents=True, exist_ok=True)
    passes = OUTPUT / "camera_passes"
    media = OUTPUT / "_manim_media"
    passes.mkdir(parents=True, exist_ok=True)
    for stale in OUTPUT.glob("*.mp4"):
        stale.unlink()
    for stale in passes.glob("*.mp4"):
        stale.unlink()
    if media.exists():
        shutil.rmtree(media)

    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join(
        [str(MANIM_DIR), str(ROOT / "src"), env.get("PYTHONPATH", "")]
    ).rstrip(os.pathsep)
    rendered: list[Path] = []
    metadata: dict[str, dict[str, object]] = {}
    for scene in SCENES:
        run(
            [
                sys.executable, "-m", "manim", f"-q{quality}", "--fps", str(fps),
                "--disable_caching", "--media_dir", str(media), str(SCENE_FILE), scene,
            ],
            env,
        )
        candidates = list(media.rglob(f"{scene}.mp4"))
        if len(candidates) != 1:
            raise FileNotFoundError(f"{scene}: expected one MP4, found {len(candidates)}")
        destination = passes / f"{scene}_{quality}_{fps}fps.mp4"
        shutil.copy2(candidates[0], destination)
        details = probe(destination)
        if (details["width"], details["height"]) != (width, height):
            raise RuntimeError(
                f"{scene}: incorrect resolution "
                f"{details['width']}x{details['height']}"
            )
        if abs(float(details["fps"]) - fps) > 0.01:
            raise RuntimeError(f"{scene}: incorrect frame rate {details['fps']}")
        if abs(float(details["duration"]) - DURATION) > 0.08:
            raise RuntimeError(f"{scene}: expected {DURATION}s, got {details['duration']}s")
        if details["audio_streams"] != 0:
            raise RuntimeError(f"{scene}: visual passes must not contain audio")
        metadata[scene] = details
        rendered.append(destination)

    master = OUTPUT / f"fourier_image_portrait_{quality}_{fps}fps.mp4"
    inset_filter = (
        "[1:v]scale=560:315:flags=lanczos,drawbox=x=0:y=0:w=iw:h=ih:"
        "color=0x8AAFC0@0.9:t=2[detail];"
        "[0:v][detail]overlay=W-w-48:48:shortest=1[v]"
    )
    run(
        [
            "ffmpeg", "-hide_banner", "-y",
            "-i", str(rendered[0]), "-i", str(rendered[1]),
            "-filter_complex", inset_filter,
            "-map", "[v]", "-an", "-t", str(DURATION), "-r", str(fps),
            "-c:v", "libx264", "-preset", "medium", "-crf", "17",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(master),
        ],
        env,
    )
    master_info = probe(master)
    if (master_info["width"], master_info["height"]) != (width, height):
        raise RuntimeError("Master has incorrect dimensions.")
    if abs(float(master_info["fps"]) - fps) > 0.01:
        raise RuntimeError("Master has incorrect frame rate.")
    if abs(float(master_info["duration"]) - DURATION) > 0.08:
        raise RuntimeError("Master has incorrect duration.")
    contact_sheet = OUTPUT / "portrait_contact_sheet.png"
    run(
        [
            "ffmpeg", "-hide_banner", "-y", "-i", str(master),
            "-vf", "fps=0.5,scale=480:-1:flags=lanczos,tile=5x2:padding=16:margin=16",
            "-frames:v", "1", str(contact_sheet),
        ],
        env,
    )
    report = {
        "pilot": "fourier-image-portrait",
        "duration_seconds": DURATION,
        "resolution": f"{width}x{height}",
        "fps": fps,
        "architecture": (
            "two independent MovingCameraScene passes, "
            "synchronized by a shared 20s timeline"
        ),
        "main_camera": metadata[SCENES[0]],
        "epicycle_detail_camera": metadata[SCENES[1]],
        "master": master_info,
        "contact_sheet": str(contact_sheet.relative_to(ROOT)),
        "visual_review": "required; render success is not aesthetic approval",
    }
    (OUTPUT / "render_metadata.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, indent=2, ensure_ascii=False), flush=True)
    return master


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quality", choices=tuple(MODES), default="h")
    parser.add_argument("--fps", choices=(30, 60), type=int, default=60)
    args = parser.parse_args()
    render(args.quality, args.fps)


if __name__ == "__main__":
    main()
