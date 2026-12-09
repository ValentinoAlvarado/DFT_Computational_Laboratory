"""Render and fully validate the chronological DFT-STUDIO V3 language sequence."""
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
MANIM_DIR = ROOT / "production" / "manim"
SCENE = MANIM_DIR / "scenes" / "cinematic_language_v3.py"
OUTPUT = ROOT / "outputs" / "DFT_STUDIO_CINEMATIC_LANGUAGE_V3"
SCENE_NAME = "V3CinematicSequence"
NAUTILUS_SOURCE_SHA256 = "f1e9194f662148e2aedd5bc97d13a768c8910007e8becacad6be460752f29184"
QUALITY = {"l": (854, 480), "m": (1280, 720), "h": (1920, 1080)}


def run(command: list[str], env: dict[str, str]) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, cwd=ROOT, env=env, check=True)


def probe(path: Path) -> dict[str, object]:
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries",
            "stream=codec_type,codec_name,width,height,avg_frame_rate,nb_frames,pix_fmt",
            "-show_entries", "format=duration", "-of", "json", str(path),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    info = json.loads(result.stdout)
    videos = [s for s in info["streams"] if s.get("codec_type") == "video"]
    audios = [s for s in info["streams"] if s.get("codec_type") == "audio"]
    if len(videos) != 1:
        raise RuntimeError(f"Expected one video stream, got {len(videos)}")
    stream = videos[0]
    return {
        "codec": stream.get("codec_name"),
        "pixel_format": stream.get("pix_fmt"),
        "width": int(stream["width"]),
        "height": int(stream["height"]),
        "fps": float(Fraction(stream["avg_frame_rate"])),
        "frames": int(stream["nb_frames"]) if stream.get("nb_frames") else None,
        "duration_seconds": float(info["format"]["duration"]),
        "audio_streams": len(audios),
    }


def render(quality: str, fps: int) -> Path:
    if quality not in QUALITY:
        raise ValueError(f"Unsupported quality mode: {quality}")
    if fps not in (24, 60):
        raise ValueError("The cinematic pilot supports 24 fps delivery and 60 fps technical review.")
    for binary in ("ffmpeg", "ffprobe"):
        if shutil.which(binary) is None:
            raise RuntimeError(f"Missing required binary: {binary}")
    if not SCENE.is_file():
        raise FileNotFoundError(SCENE)
    asset = ROOT / "assets" / "digital-twin" / "nautilus" / "nautilus_outer_silhouette_v3.svg"
    if not asset.is_file():
        raise FileNotFoundError(asset)
    photo_asset = (
        ROOT
        / "assets"
        / "digital-twin"
        / "nautilus"
        / "nautilus_source_primary.webp.b64"
    )
    if not photo_asset.is_file():
        raise FileNotFoundError(photo_asset)

    width, height = QUALITY[quality]
    OUTPUT.mkdir(parents=True, exist_ok=True)
    media = OUTPUT / "_manim_media"
    final = OUTPUT / f"DFT_STUDIO_V3_CINEMATIC_SEQUENCE_{width}x{height}_{fps}fps.mp4"
    env = dict(os.environ)
    paths = [str(MANIM_DIR), str(ROOT / "src")]
    existing = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = os.pathsep.join(paths + ([existing] if existing else []))

    run(
        [
            sys.executable, "-m", "manim", f"-q{quality}", "--fps", str(fps),
            "--disable_caching", "--media_dir", str(media), str(SCENE), SCENE_NAME,
        ],
        env,
    )
    candidates = list(media.rglob(f"{SCENE_NAME}.mp4"))
    if len(candidates) != 1:
        raise RuntimeError(f"Expected one Manim render, found {len(candidates)}")
    shutil.copy2(candidates[0], final)
    metadata = probe(final)
    if (metadata["width"], metadata["height"]) != (width, height):
        raise RuntimeError(f"Incorrect output resolution: {metadata}")
    if abs(float(metadata["fps"]) - fps) > 0.01:
        raise RuntimeError(f"Incorrect frame rate: {metadata}")
    expected_frames = round(float(metadata["duration_seconds"]) * fps)
    if metadata["frames"] is None or abs(int(metadata["frames"]) - expected_frames) > 1:
        raise RuntimeError(f"Frame count does not match duration × fps: {metadata}")
    if metadata["audio_streams"] != 0:
        raise RuntimeError("Direction test must remain picture-only")
    if not 35.0 <= float(metadata["duration_seconds"]) <= 90.0:
        raise RuntimeError(f"Unexpected sequence length: {metadata['duration_seconds']}")

    decode_log = OUTPUT / "full_decode.log"
    with decode_log.open("w", encoding="utf-8") as log:
        subprocess.run(
            ["ffmpeg", "-v", "error", "-i", str(final), "-f", "null", "-"],
            cwd=ROOT,
            stdout=log,
            stderr=subprocess.STDOUT,
            check=True,
        )
    if decode_log.stat().st_size:
        raise RuntimeError("Full FFmpeg decode produced errors")

    contact = OUTPUT / "CONTACT_SHEET_V3_SEQUENCE.png"
    run(
        [
            "ffmpeg", "-hide_banner", "-y", "-i", str(final),
            "-vf", "fps=1/2,scale=640:-1:flags=lanczos,tile=4x:padding=12:margin=12",
            "-frames:v", "1", str(contact),
        ],
        env,
    )
    report = {
        "project": "DFT-STUDIO",
        "sequence": SCENE_NAME,
        "purpose": "cinematic-language V3 test; not the film master",
        "profile": f"{width}x{height}/{fps}fps",
        "render": metadata,
        "decode": "passed",
        "layout": "single chronological camera timeline; no card or 4-up dashboard layout",
        "sequences": [
            "heat equation, eigenmodes, Fourier partial sums and Parseval tail",
            "bilateral Z-transform, pole motion, ROC and BIBO condition",
            "Fraunhofer aperture, Fourier integral and sinc-squared intensity",
            (
                "user-supplied original Nautilus photo, source-coordinate 2D contour, "
                "full 4096-bin DFT, band truncation and exact residual-completed epicycle chain"
            ),
        ],
        "nautilus_source_photo_sha256": NAUTILUS_SOURCE_SHA256,
        "nautilus_coordinate_frame": (
            "source raster 1500x1024; centred by (750,512), "
            "y-axis inverted; no contour recentering"
        ),
        "voice": "not included",
        "contact_sheet": str(contact.relative_to(ROOT)),
    }
    (OUTPUT / "render_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2, ensure_ascii=False), flush=True)
    return final


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--quality", choices=tuple(QUALITY), default="h")
    parser.add_argument("--fps", type=int, choices=(24, 60), default=24)
    args = parser.parse_args()
    render(args.quality, args.fps)


if __name__ == "__main__":
    main()