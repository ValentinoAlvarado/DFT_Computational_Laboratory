"""Render low-resolution Manim prototypes and create inspection frames.

This entry point intentionally renders only selected prototypes. It never
invokes the 48-clip feature-film pipeline.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIM_DIR = Path(__file__).resolve().parent
OUTPUT = ROOT / "outputs" / "DFT_STUDIO_VISUAL_PROTOTYPES"

PROTOTYPES = {
    "fourier-epicycles": (
        MANIM_DIR / "scenes" / "fourier_epicycles_pilot.py",
        "FourierEpicyclesPilot",
    ),
}


def run(command: list[str], *, env: dict[str, str]) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, cwd=ROOT, env=env, check=True)


def locate_video(media_dir: Path, scene_name: str) -> Path:
    matches = list((media_dir / "videos").rglob(f"{scene_name}.mp4"))
    if len(matches) != 1:
        raise FileNotFoundError(
            f"Expected one preview MP4 for {scene_name}; found {len(matches)}."
        )
    return matches[0]


def render_prototype(prototype: str, *, quality: str = "l") -> Path:
    if shutil.which("ffmpeg") is None:
        raise RuntimeError("ffmpeg is required to create inspection frames.")

    scene_path, scene_name = PROTOTYPES[prototype]
    media_dir = OUTPUT / "manim_media"
    prototype_dir = OUTPUT / prototype
    frame_dir = prototype_dir / "frames"
    prototype_dir.mkdir(parents=True, exist_ok=True)
    if frame_dir.exists():
        for stale_frame in frame_dir.glob("frame_*.png"):
            stale_frame.unlink()
    frame_dir.mkdir(parents=True, exist_ok=True)

    env = dict(os.environ)
    import_paths = [str(MANIM_DIR), str(ROOT / "src")]
    existing = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = os.pathsep.join(import_paths + ([existing] if existing else []))

    command = [
        sys.executable,
        "-m",
        "manim",
        f"-q{quality}",
        "--fps",
        "30",
        "--disable_caching",
        "--media_dir",
        str(media_dir),
        str(scene_path),
        scene_name,
    ]
    run(command, env=env)

    rendered = locate_video(media_dir, scene_name)
    preview_video = prototype_dir / f"{scene_name}_{quality}.mp4"
    shutil.copy2(rendered, preview_video)

    frame_pattern = str(frame_dir / "frame_%02d.png")
    run(
        [
            "ffmpeg",
            "-hide_banner",
            "-y",
            "-i",
            str(preview_video),
            "-vf",
            "fps=1/2,scale=960:-1",
            frame_pattern,
        ],
        env=env,
    )

    contact_sheet = prototype_dir / "inspection_contact_sheet.png"
    run(
        [
            "ffmpeg",
            "-hide_banner",
            "-y",
            "-i",
            str(preview_video),
            "-vf",
            "fps=1/2,scale=480:-1,tile=5x4:padding=14:margin=14",
            "-frames:v",
            "1",
            str(contact_sheet),
        ],
        env=env,
    )

    frame_count = len(list(frame_dir.glob("frame_*.png")))
    print(f"Preview: {preview_video}")
    print(f"Inspection frames: {frame_count} in {frame_dir}")
    print(f"Contact sheet: {contact_sheet}")
    return preview_video


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render a low-resolution visual prototype and inspection frames."
    )
    parser.add_argument(
        "--prototype",
        choices=sorted(PROTOTYPES),
        default="fourier-epicycles",
    )
    parser.add_argument(
        "--quality",
        choices=("l", "m"),
        default="l",
        help="Manim preview resolution: low (480p) or medium (720p), both rendered at 30 FPS.",
    )
    args = parser.parse_args()
    render_prototype(args.prototype, quality=args.quality)


if __name__ == "__main__":
    main()
