"""Assemble the twelve-scene Fourier/Z discovery film and validate its master."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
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
            "-show_entries",
            "stream=codec_type,codec_name,width,height,avg_frame_rate,nb_frames,pix_fmt",
            "-show_entries",
            "format=duration,size",
            "-of",
            "json",
            str(path),
        ]
    )
    metadata = json.loads(result.stdout)
    streams = metadata.get("streams", [])
    video_streams = [stream for stream in streams if stream.get("codec_type") == "video"]
    audio_streams = [stream for stream in streams if stream.get("codec_type") == "audio"]
    if not video_streams:
        raise ValueError(f"No video stream found in {path}.")
    stream = video_streams[0]
    container = metadata.get("format", {})
    return {
        "path": str(path.resolve()),
        "codec": stream.get("codec_name"),
        "audio_codec": audio_streams[0].get("codec_name") if audio_streams else None,
        "audio_stream_count": len(audio_streams),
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

    camera_report: dict[str, Any] | None = None
    if args.camera_insert is not None:
        camera_scene_name = "S06DFTButterflies"
        camera_scene = next(
            (scene for scene in scenes if scene["class"] == camera_scene_name),
            None,
        )
        if camera_scene is None:
            raise ValueError(f"Camera insert target scene is not in the manifest: {camera_scene_name}.")
        camera_path = args.camera_insert.resolve()
        if not camera_path.is_file():
            raise FileNotFoundError(camera_path)
        camera_metadata = probe_video(camera_path)
        if camera_metadata["codec"] != "h264":
            raise ValueError("Auxiliary camera clip must use H.264.")
        if (camera_metadata["width"], camera_metadata["height"]) != (
            args.expected_width,
            args.expected_height,
        ):
            raise ValueError("Auxiliary camera clip dimensions do not match the master profile.")
        if abs(camera_metadata["fps"] - args.expected_fps) > 0.01:
            raise ValueError("Auxiliary camera clip frame rate does not match the master profile.")
        camera_start = args.camera_insert_start * scene_scale
        camera_duration = args.camera_insert_duration * scene_scale
        camera_tolerance = 0.2 if args.preview else 0.5
        if abs(camera_metadata["duration_seconds"] - camera_duration) > camera_tolerance:
            raise ValueError(
                f"Auxiliary camera duration mismatch: expected {camera_duration:.3f}s, "
                f"got {camera_metadata['duration_seconds']:.3f}s."
            )
        target_metadata = next(
            metadata for scene, metadata in ordered if scene["class"] == camera_scene_name
        )
        if camera_start < 0 or camera_start + camera_duration > target_metadata["duration_seconds"]:
            raise ValueError("Auxiliary camera insert falls outside the target scene.")
        target_path = Path(target_metadata["path"])
        temporary_camera_master = args.output_dir / ".S06DFTButterflies_camera_insert.mp4"
        fade_duration = min(0.35 * scene_scale, camera_duration / 3.0)
        fade_out_start = max(0.0, camera_duration - fade_duration)
        camera_end = camera_start + camera_duration
        filter_graph = (
            f"[1:v]scale=iw*0.30:ih*0.30:flags=lanczos,format=rgba,"
            f"drawbox=x=0:y=0:w=iw:h=ih:color=0x58D7E5@0.95:t=3,"
            f"fade=t=in:st=0:d={fade_duration:.6f}:alpha=1,"
            f"fade=t=out:st={fade_out_start:.6f}:d={fade_duration:.6f}:alpha=1,"
            f"setpts=PTS-STARTPTS+{camera_start:.6f}/TB[inset];"
            f"[0:v][inset]overlay=x=W-w-48:y=H-h-48:"
            f"enable='between(t,{camera_start:.6f},{camera_end:.6f})':"
            "eof_action=pass[outv]"
        )
        run_checked(
            [
                "ffmpeg",
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-i",
                str(target_path),
                "-i",
                str(camera_path),
                "-filter_complex",
                filter_graph,
                "-map",
                "[outv]",
                "-an",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "18",
                "-pix_fmt",
                "yuv420p",
                "-r",
                str(args.expected_fps),
                str(temporary_camera_master),
            ]
        )
        shutil.move(str(temporary_camera_master), str(target_path))
        target_metadata.update(probe_video(target_path))
        camera_report = {
            "camera_clip": str(camera_path),
            "target_scene": camera_scene_name,
            "insert_start_seconds": camera_start,
            "insert_duration_seconds": camera_duration,
            "main_camera_motion": "synchronized linear-to-log-frequency push-in",
            "composition": "lower-right picture-in-picture; fades only inside the designated cut",
        }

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

    picture = probe_video(master_path)
    scene_total = sum(float(scene["duration_seconds"]) for scene in scenes)
    duration_scale = (
        float(manifest["render_profiles"]["preview"]["duration_scale"])
        if args.preview
        else float(manifest["render_profiles"]["production"]["duration_scale"])
    )
    expected_total = scene_total * duration_scale
    tolerance = max(15.0, expected_total * 0.02) if args.preview else 2.0
    if abs(picture["duration_seconds"] - expected_total) > tolerance:
        raise ValueError(
            f"Picture-master duration mismatch: expected approximately {expected_total:.3f}s, "
            f"got {picture['duration_seconds']:.3f}s (tolerance {tolerance:.3f}s)."
        )
    if picture["width"] != args.expected_width or picture["height"] != args.expected_height:
        raise ValueError("Assembled picture master has unexpected frame dimensions.")
    if abs(picture["fps"] - args.expected_fps) > 0.01:
        raise ValueError("Assembled picture master has an unexpected frame rate.")

    sonification_script = Path(__file__).with_name("sonify_fourier_z_discovery.py")
    with tempfile.TemporaryDirectory(
        prefix="fourier-z-audio-",
        dir=args.output_dir,
    ) as temporary:
        temporary_root = Path(temporary)
        audio_path = temporary_root / "fourier_z_discovery_sonification.wav"
        muxed_path = temporary_root / master_path.name
        audio_command = [
            sys.executable,
            str(sonification_script),
            "--manifest",
            str(args.manifest),
            "--output",
            str(audio_path),
        ]
        if args.preview:
            audio_command.append("--preview")
        run_checked(audio_command)
        run_checked(
            [
                "ffmpeg",
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-i",
                str(master_path),
                "-i",
                str(audio_path),
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-af",
                "alimiter=limit=0.88:level=false",
                "-shortest",
                "-movflags",
                "+faststart",
                str(muxed_path),
            ]
        )
        shutil.move(str(muxed_path), str(master_path))

    master = probe_video(master_path)
    if master["audio_stream_count"] != 1:
        raise ValueError("The final picture master must contain one synchronized audio stream.")
    if master["audio_codec"] != "aac":
        raise ValueError(f"Expected AAC sonification, got {master['audio_codec']}.")
    if abs(master["duration_seconds"] - expected_total) > tolerance:
        raise ValueError(
            f"Audio/video master duration mismatch: expected approximately {expected_total:.3f}s, "
            f"got {master['duration_seconds']:.3f}s."
        )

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
        "audio_policy": "stereo AAC mathematical sonification synchronized to all twelve scene blocks; voiceover remains separate",
        "auxiliary_camera": camera_report,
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
    parser.add_argument("--camera-insert", type=Path, default=None)
    parser.add_argument("--camera-insert-start", type=float, default=159.45)
    parser.add_argument("--camera-insert-duration", type=float, default=17.0)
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
