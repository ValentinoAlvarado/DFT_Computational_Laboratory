"""Render the Fourier film pilot and produce camera-cut inspection assets."""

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
OUTPUT = ROOT / "outputs" / "DFT_STUDIO_VISUAL_PROTOTYPES"
QUALITY_MODES = {"l": (854, 480), "m": (1280, 720), "h": (1920, 1080)}
PROTOTYPES = {
    "fourier-epicycles": (
        MANIM_DIR / "scenes" / "fourier_epicycles_pilot.py",
        "FourierEpicyclesPilot",
    ),
    "fourier-epicycles-film": (
        MANIM_DIR / "scenes" / "fourier_epicycles_film.py",
        "FourierEpicyclesFilm",
    ),
}
CAMERA_CUTS = (
    (3.50, "01_establishing"),
    (9.80, "02_coefficient"),
    (13.50, "03_polar_macro"),
    (19.00, "04_signed_rotation"),
    (24.50, "05_hermitian_check"),
    (31.50, "06_head_to_tail_tracking"),
    (40.00, "07_synchronized_four_view"),
    (46.65, "08A_takeover_signal"),
    (48.85, "08B_takeover_vectors"),
    (51.05, "08C_takeover_contour"),
    (53.25, "08D_takeover_error"),
    (58.80, "09_oblique_3d"),
    (64.00, "10_error_parseval"),
    (70.50, "11_final_synthesis"),
)


def run(command: list[str], *, env: dict[str, str]) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, cwd=ROOT, env=env, check=True)


def probe_video(video_path: Path) -> dict[str, object]:
    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries", "stream=codec_type,codec_name,width,height,avg_frame_rate",
            "-show_entries", "format=duration",
            "-of", "json",
            str(video_path),
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    info = json.loads(result.stdout)
    videos = [stream for stream in info["streams"] if stream.get("codec_type") == "video"]
    audios = [stream for stream in info["streams"] if stream.get("codec_type") == "audio"]
    if len(videos) != 1:
        raise RuntimeError(f"Expected one video stream, found {len(videos)}.")
    stream = videos[0]
    frame_rate = Fraction(stream["avg_frame_rate"])
    return {
        "codec": stream["codec_name"],
        "width": int(stream["width"]),
        "height": int(stream["height"]),
        "fps_numerator": frame_rate.numerator,
        "fps_denominator": frame_rate.denominator,
        "fps": float(frame_rate),
        "duration_seconds": float(info["format"]["duration"]),
        "audio_stream_count": len(audios),
        "audio_included": bool(audios),
    }


def render_prototype(prototype: str, quality: str, fps: int) -> Path:
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("ffmpeg and ffprobe are required.")
    if quality not in QUALITY_MODES:
        raise ValueError(f"Unsupported quality mode: {quality}.")
    if not 1 <= fps <= 120:
        raise ValueError("FPS must lie between 1 and 120.")

    scene_path, scene_name = PROTOTYPES[prototype]
    prototype_dir = OUTPUT / prototype
    media_dir = OUTPUT / "manim_media" / prototype
    frames_dir = prototype_dir / "frames"
    shots_dir = prototype_dir / "camera_shots"
    for folder in (prototype_dir, frames_dir, shots_dir):
        folder.mkdir(parents=True, exist_ok=True)
        for stale in folder.glob("*.png"):
            stale.unlink()

    env = dict(os.environ)
    import_paths = [str(MANIM_DIR), str(ROOT / "src")]
    current_pythonpath = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = os.pathsep.join(
        import_paths + ([current_pythonpath] if current_pythonpath else [])
    )
    run(
        [
            sys.executable, "-m", "manim", f"-q{quality}",
            "--fps", str(fps), "--disable_caching",
            "--media_dir", str(media_dir), str(scene_path), scene_name,
        ],
        env=env,
    )

    matches = list((media_dir / "videos").rglob(f"{scene_name}.mp4"))
    if len(matches) != 1:
        raise FileNotFoundError(f"Expected one MP4 for {scene_name}, found {len(matches)}.")
    video_path = prototype_dir / f"{scene_name}_{quality}_{fps}fps.mp4"
    shutil.copy2(matches[0], video_path)

    metadata = probe_video(video_path)
    expected_width, expected_height = QUALITY_MODES[quality]
    if (metadata["width"], metadata["height"]) != (expected_width, expected_height):
        raise RuntimeError(
            f"Resolution mismatch: expected {expected_width}x{expected_height}, "
            f"got {metadata['width']}x{metadata['height']}."
        )
    if abs(float(metadata["fps"]) - fps) > 0.01:
        raise RuntimeError(f"FPS mismatch: requested {fps}, got {metadata['fps']}.")

    # One frame per second provides a continuous review sequence.
    run(
        [
            "ffmpeg", "-hide_banner", "-y", "-i", str(video_path),
            "-vf", "fps=1,scale=640:-1",
            str(frames_dir / "frame_%03d.png"),
        ],
        env=env,
    )

    if prototype == "fourier-epicycles-film":
        for timestamp, shot in CAMERA_CUTS:
            run(
                [
                    "ffmpeg", "-hide_banner", "-y",
                    "-ss", f"{timestamp:.2f}", "-i", str(video_path),
                    "-frames:v", "1", "-q:v", "2",
                    str(shots_dir / f"shot_{shot}.png"),
                ],
                env=env,
            )
        contact_sheet = prototype_dir / "camera_cut_contact_sheet.png"
        run(
            [
                "ffmpeg", "-hide_banner", "-y",
                "-pattern_type", "glob", "-i", str(shots_dir / "shot_*.png"),
                "-vf", "scale=480:-1,tile=4x4:padding=16:margin=16",
                "-frames:v", "1", str(contact_sheet),
            ],
            env=env,
        )
    else:
        contact_sheet = prototype_dir / "inspection_contact_sheet.png"
        run(
            [
                "ffmpeg", "-hide_banner", "-y", "-i", str(video_path),
                "-vf", "fps=1,scale=480:-1,tile=4x4:padding=14:margin=14",
                "-frames:v", "1", str(contact_sheet),
            ],
            env=env,
        )

    manifest = {
        "prototype": prototype,
        "scene": scene_name,
        "render": metadata,
        "quality_mode": quality,
        "requested_fps": fps,
        "narration_status": (
            "separate synchronized script and SRT; no audio stream muxed"
            if prototype == "fourier-epicycles-film"
            else "not applicable"
        ),
        "camera_cuts": [
            {"time_seconds": t, "shot": label} for t, label in CAMERA_CUTS
        ] if prototype == "fourier-epicycles-film" else [],
        "review_frame_count": len(list(frames_dir.glob("*.png"))),
        "camera_cut_frame_count": len(list(shots_dir.glob("*.png"))),
        "contact_sheet": str(contact_sheet.relative_to(ROOT)),
    }
    (prototype_dir / "render_metadata.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(manifest, indent=2, ensure_ascii=False), flush=True)
    return video_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render one selected DFT-STUDIO Manim film prototype."
    )
    parser.add_argument("--prototype", choices=sorted(PROTOTYPES), default="fourier-epicycles-film")
    parser.add_argument("--quality", choices=tuple(QUALITY_MODES), default=None)
    parser.add_argument("--fps", type=int, default=None)
    args = parser.parse_args()
    quality = args.quality or ("h" if args.prototype == "fourier-epicycles-film" else "m")
    fps = args.fps or (60 if args.prototype == "fourier-epicycles-film" else 30)
    render_prototype(args.prototype, quality, fps)


if __name__ == "__main__":
    main()
