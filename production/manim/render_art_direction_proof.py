"""Render and validate the 12-second four-camera art-direction proof.

The CI entry point assumes native libraries are installed by its workflow.
"""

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
OUTPUT = ROOT / "outputs" / "DFT_STUDIO_ART_DIRECTION_PROOF"
SCENE_PATH = MANIM_DIR / "scenes" / "engineering_art_direction.py"
QUALITY_MODES = {"l": (854, 480), "m": (1280, 720), "h": (1920, 1080)}
SCENES = (
    "ArtDirectionCoefficientCamera",
    "ArtDirectionRotationCamera",
    "ArtDirectionTrajectoryCamera",
    "ArtDirectionReconstructionCamera",
)
DURATION_SECONDS = 12.0


def run(command: list[str], *, env: dict[str, str]) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, cwd=ROOT, env=env, check=True)


def probe_video(video_path: Path) -> dict[str, object]:
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "stream=codec_type,codec_name,width,height,avg_frame_rate,nb_frames",
            "-show_entries",
            "format=duration",
            "-of",
            "json",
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
        raise RuntimeError(f"Expected one video stream in {video_path.name}; found {len(videos)}.")
    stream = videos[0]
    rate = Fraction(stream["avg_frame_rate"])
    return {
        "codec": stream["codec_name"],
        "width": int(stream["width"]),
        "height": int(stream["height"]),
        "fps": float(rate),
        "duration_seconds": float(info["format"]["duration"]),
        "frame_count": int(stream["nb_frames"]) if stream.get("nb_frames") else None,
        "audio_stream_count": len(audios),
    }


def render_proof(quality: str, fps: int) -> Path:
    if quality not in QUALITY_MODES:
        raise ValueError(f"Unsupported quality mode: {quality}.")
    if fps not in {30, 60}:
        raise ValueError("The art-direction proof supports only 30 or 60 FPS.")
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("FFmpeg and FFprobe are required.")

    width, height = QUALITY_MODES[quality]
    output_dir = OUTPUT
    pass_dir = output_dir / "camera_passes"
    media_dir = output_dir / "_manim_media"
    output_dir.mkdir(parents=True, exist_ok=True)
    pass_dir.mkdir(parents=True, exist_ok=True)

    for stale in output_dir.glob("*.mp4"):
        stale.unlink()
    for stale in pass_dir.glob("*.mp4"):
        stale.unlink()
    if media_dir.exists():
        shutil.rmtree(media_dir)

    env = dict(os.environ)
    import_paths = [str(MANIM_DIR), str(ROOT / "src")]
    current_pythonpath = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = os.pathsep.join(
        import_paths + ([current_pythonpath] if current_pythonpath else [])
    )

    passes: list[Path] = []
    pass_metadata: dict[str, dict[str, object]] = {}
    for scene_name in SCENES:
        run(
            [
                sys.executable,
                "-m",
                "manim",
                f"-q{quality}",
                "--fps",
                str(fps),
                "--disable_caching",
                "--media_dir",
                str(media_dir),
                str(SCENE_PATH),
                scene_name,
            ],
            env=env,
        )
        candidates = list(media_dir.rglob(f"{scene_name}.mp4"))
        if len(candidates) != 1:
            raise FileNotFoundError(
                f"Expected one rendered file for {scene_name}; found {len(candidates)}."
            )
        destination = pass_dir / f"{scene_name}_{quality}_{fps}fps.mp4"
        shutil.copy2(candidates[0], destination)
        metadata = probe_video(destination)
        if (metadata["width"], metadata["height"]) != (width, height):
            raise RuntimeError(
                f"{scene_name}: expected {width}x{height}, "
                f"got {metadata['width']}x{metadata['height']}."
            )
        if abs(float(metadata["fps"]) - fps) > 0.01:
            raise RuntimeError(f"{scene_name}: expected {fps} FPS, got {metadata['fps']}.")
        if abs(float(metadata["duration_seconds"]) - DURATION_SECONDS) > 0.08:
            raise RuntimeError(
                f"{scene_name}: expected {DURATION_SECONDS}s, "
                f"got {metadata['duration_seconds']}s."
            )
        if metadata["audio_stream_count"] != 0:
            raise RuntimeError(f"{scene_name}: camera passes must remain picture-only.")
        pass_metadata[scene_name] = metadata
        passes.append(destination)

    composite = output_dir / f"engineering_art_direction_4cam_{quality}_{fps}fps.mp4"
    inputs = [value for path in passes for value in ("-i", str(path))]
    filter_parts = []
    for index in range(4):
        filter_parts.append(
            f"[{index}:v]setpts=PTS-STARTPTS,fps={fps},"
            f"scale={width // 2}:{height // 2}:flags=lanczos,setsar=1[v{index}]"
        )
    filter_parts.append(
        f"[v0][v1][v2][v3]xstack=inputs=4:"
        f"layout=0_0|{width // 2}_0|0_{height // 2}|{width // 2}_{height // 2}:"
        "fill=0x07111D[v]"
    )
    run(
        [
            "ffmpeg",
            "-hide_banner",
            "-y",
            *inputs,
            "-filter_complex",
            ";".join(filter_parts),
            "-map",
            "[v]",
            "-an",
            "-t",
            str(DURATION_SECONDS),
            "-r",
            str(fps),
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "17",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(composite),
        ],
        env=env,
    )
    composite_metadata = probe_video(composite)
    if (composite_metadata["width"], composite_metadata["height"]) != (width, height):
        raise RuntimeError("The synchronized four-camera composite has an incorrect resolution.")
    if abs(float(composite_metadata["fps"]) - fps) > 0.01:
        raise RuntimeError("The synchronized four-camera composite has an incorrect frame rate.")
    if abs(float(composite_metadata["duration_seconds"]) - DURATION_SECONDS) > 0.08:
        raise RuntimeError("The synchronized four-camera composite has an incorrect duration.")
    if composite_metadata["audio_stream_count"] != 0:
        raise RuntimeError("The art-direction proof is a picture-only visual test.")

    contact_sheet = output_dir / "four_camera_contact_sheet.png"
    run(
        [
            "ffmpeg",
            "-hide_banner",
            "-y",
            "-i",
            str(composite),
            "-vf",
            "fps=1,scale=480:-1:flags=lanczos,tile=4x3:padding=16:margin=16",
            "-frames:v",
            "1",
            str(contact_sheet),
        ],
        env=env,
    )

    report = {
        "proof": "engineering-art-direction",
        "duration_seconds": DURATION_SECONDS,
        "quality": quality,
        "fps": fps,
        "camera_architecture": "four independently rendered MovingCameraScene passes",
        "synchronization": "same deterministic 12-second timeline and frame rate",
        "composition": "four synchronized views composed with FFmpeg xstack",
        "narration": "not included; this is a visual direction-of-art test",
        "camera_passes": pass_metadata,
        "composite": composite_metadata,
        "contact_sheet": str(contact_sheet.relative_to(ROOT)),
    }
    report_path = output_dir / "render_metadata.json"
    report_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, indent=2, ensure_ascii=False), flush=True)
    return composite


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render the independent-camera DFT-STUDIO art-direction proof."
    )
    parser.add_argument("--quality", choices=tuple(QUALITY_MODES), default="h")
    parser.add_argument("--fps", choices=(30, 60), type=int, default=60)
    arguments = parser.parse_args()
    render_proof(arguments.quality, arguments.fps)


if __name__ == "__main__":
    main()
