from __future__ import annotations

import argparse
import csv
import json
import math
import shutil
import subprocess
from pathlib import Path
from typing import Any

TARGET_SECONDS = 3096.0
FPS = 60
SAMPLE_RATE = 48_000
FRAME_TOLERANCE = 1.0 / FPS
STEM_NAMES = ("sonification", "music", "ambience")


class ProductionError(RuntimeError):
    """Raised when the approved edit or media assets are not production-ready."""


def _run(command: list[str], *, capture: bool = False) -> str:
    result = subprocess.run(
        command,
        check=False,
        text=True,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None,
    )
    if result.returncode:
        detail = result.stderr.strip() if capture and result.stderr else ""
        raise ProductionError(
            f"Command failed ({result.returncode}): {' '.join(command)}\n{detail}"
        )
    return result.stdout.strip() if capture else ""


def probe_media(path: Path, ffprobe: str = "ffprobe") -> dict[str, Any]:
    if not path.is_file():
        raise ProductionError(f"Media asset not found: {path}")
    output = _run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels,bits_per_sample",
            "-of",
            "json",
            str(path),
        ],
        capture=True,
    )
    try:
        data = json.loads(output)
        duration = float(data["format"]["duration"])
        streams = data.get("streams", [])
    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        raise ProductionError(f"Could not parse ffprobe output for {path}.") from exc
    if not math.isfinite(duration) or duration <= 0:
        raise ProductionError(f"Invalid media duration for {path}: {duration}")
    return {"duration_seconds": duration, "streams": streams}


def resolve_path(root: Path, value: str | Path | None, label: str) -> Path:
    if not value:
        raise ProductionError(f"Missing path for {label}.")
    path = Path(value)
    if not path.is_absolute():
        path = root / path
    path = path.resolve()
    if not path.is_file():
        raise ProductionError(f"{label} does not exist: {path}")
    return path


def read_render_inventory(path: Path) -> dict[str, dict[str, str]]:
    if not path.is_file():
        raise ProductionError(
            f"Render inventory not found: {path}. Render the 52 Manim shots first."
        )
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    inventory: dict[str, dict[str, str]] = {}
    for row in rows:
        shot_id = row.get("shot_id", "")
        if not shot_id:
            continue
        if shot_id in inventory:
            raise ProductionError(f"Duplicate shot in render inventory: {shot_id}")
        if row.get("status") != "RENDERED":
            raise ProductionError(f"Shot {shot_id} is not marked RENDERED.")
        inventory[shot_id] = row
    return inventory


def validate_programme_timing(
    edl: dict[str, Any],
    expected_shots: list[tuple[str, str]],
) -> dict[str, float]:
    """Validate the full 51:36 EDL and return scene durations for S01-S12."""
    if edl.get("approved") is not True:
        raise ProductionError("The EDL is not approved.")
    if edl.get("programme_target_seconds") != int(TARGET_SECONDS):
        raise ProductionError("The EDL target must be exactly 3096 seconds (51:36).")
    if edl.get("frame_rate") != FPS:
        raise ProductionError("The EDL frame rate must be 60 fps.")

    segments = edl.get("programme_segments")
    if not isinstance(segments, list) or not segments:
        raise ProductionError("The EDL must contain programme_segments.")

    shot_segments = [item for item in segments if item.get("kind") == "shot"]
    actual_shots = [
        (item.get("shot_id"), item.get("scene_id")) for item in shot_segments
    ]
    if len(expected_shots) != 52 or actual_shots != expected_shots:
        raise ProductionError(
            "The EDL must contain all 52 canonical shot IDs in source order."
        )

    transitions = [item for item in segments if item.get("kind") == "transition"]
    if len(transitions) != 12:
        raise ProductionError("The EDL must contain exactly 12 transitions.")
    for item in transitions:
        duration = item.get("duration_seconds")
        if not isinstance(duration, (int, float)) or not math.isclose(
            float(duration), 10.0, abs_tol=FRAME_TOLERANCE
        ):
            raise ProductionError("Each approved transition must be 10 seconds.")

    scene_durations = {f"SC{index:02d}": 0.0 for index in range(1, 13)}
    totals = {"shot": 0.0, "demonstration": 0.0, "transition": 0.0}
    cursor = 0.0
    last_scene_order = 0
    last_kind_rank = -1
    transition_scenes: set[str] = set()
    seen_ids: set[str] = set()

    for segment in segments:
        segment_id = segment.get("segment_id")
        kind = segment.get("kind")
        scene_id = segment.get("scene_id")
        start = segment.get("start_seconds")
        duration = segment.get("duration_seconds")

        if not isinstance(segment_id, str) or not segment_id or segment_id in seen_ids:
            raise ProductionError("EDL segment IDs must be non-empty and unique.")
        seen_ids.add(segment_id)
        if kind not in totals:
            raise ProductionError(f"Unsupported EDL segment kind: {kind!r}.")
        if scene_id not in scene_durations:
            raise ProductionError(f"{segment_id} must map to SC01-SC12.")
        scene_order = int(scene_id[2:])
        if scene_order < last_scene_order or scene_order > last_scene_order + 1:
            raise ProductionError("Programme segments must follow contiguous SC01-SC12 scene order.")
        if scene_order != last_scene_order:
            last_kind_rank = -1
            last_scene_order = scene_order
        kind_rank = {"shot": 0, "demonstration": 1, "transition": 2}[kind]
        if kind_rank < last_kind_rank:
            raise ProductionError(
                f"{segment_id} is out of order within {scene_id}; shots, demonstrations, "
                "then transition are required."
            )
        last_kind_rank = kind_rank
        if kind == "transition":
            if scene_id in transition_scenes:
                raise ProductionError(f"{scene_id} has more than one transition.")
            transition_scenes.add(scene_id)
        if (
            not isinstance(start, (int, float))
            or isinstance(start, bool)
            or not math.isfinite(start)
            or not isinstance(duration, (int, float))
            or isinstance(duration, bool)
            or not math.isfinite(duration)
            or duration <= 0
        ):
            raise ProductionError(f"{segment_id} has invalid start/duration.")
        if not math.isclose(float(start), cursor, abs_tol=1e-6):
            raise ProductionError(
                f"{segment_id} creates a timeline gap or overlap at {start:.6f}s; "
                f"expected {cursor:.6f}s."
            )
        if segment.get("timing_source") != "APPROVED_EDL":
            raise ProductionError(f"{segment_id} timing is not approved.")
        frames = float(duration) * FPS
        if not math.isclose(frames, round(frames), abs_tol=1e-6):
            raise ProductionError(f"{segment_id} is not aligned to a 60 fps frame.")

        scene_durations[scene_id] += float(duration)
        totals[kind] += float(duration)
        cursor += float(duration)

    if transition_scenes != set(scene_durations):
        raise ProductionError("Each scene SC01-SC12 must end with exactly one transition.")
    if not math.isclose(totals["shot"], 2736.0, abs_tol=FRAME_TOLERANCE):
        raise ProductionError("Shot segments must total 2736 seconds (45:36).")
    if not math.isclose(
        totals["demonstration"], 240.0, abs_tol=FRAME_TOLERANCE
    ):
        raise ProductionError("Demonstration segments must total 240 seconds (04:00).")
    if not math.isclose(
        totals["transition"], 120.0, abs_tol=FRAME_TOLERANCE
    ):
        raise ProductionError("Transitions must total 120 seconds (02:00).")
    if not math.isclose(cursor, TARGET_SECONDS, abs_tol=FRAME_TOLERANCE):
        raise ProductionError("The EDL does not total the official 51:36 runtime.")
    return scene_durations


def _audio_stream(probe: dict[str, Any], path: Path) -> dict[str, Any]:
    audio = [stream for stream in probe["streams"] if stream.get("codec_type") == "audio"]
    if not audio:
        raise ProductionError(f"No audio stream found in {path}.")
    return audio[0]


def validate_feature_assets(
    edl_path: Path,
    *,
    root: Path,
    inventory_path: Path,
    timeline_path: Path,
    ffprobe: str = "ffprobe",
) -> dict[str, Any]:
    try:
        edl = json.loads(edl_path.read_text(encoding="utf-8"))
        timeline = json.loads(timeline_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ProductionError(f"Could not read EDL/timeline: {exc}") from exc

    expected_shots = [
        (shot["shot_id"], shot["scene_id"]) for shot in timeline["shots"]
    ]
    scene_durations = validate_programme_timing(edl, expected_shots)
    inventory = read_render_inventory(inventory_path)
    resolved_segments: list[dict[str, Any]] = []

    for segment in edl["programme_segments"]:
        kind = segment["kind"]
        shot_id = segment.get("shot_id")
        if kind == "shot":
            row = inventory.get(shot_id)
            if row is None:
                raise ProductionError(f"No final render inventory row for {shot_id}.")
            picture_value = segment.get("picture_file") or row.get("path")
        else:
            picture_value = segment.get("picture_file")

        picture_path = resolve_path(root, picture_value, segment["segment_id"])
        picture_probe = probe_media(picture_path, ffprobe)
        video_streams = [
            stream
            for stream in picture_probe["streams"]
            if stream.get("codec_type") == "video"
        ]
        if not video_streams:
            raise ProductionError(f"No video stream found in {picture_path}.")
        video = video_streams[0]
        if (video.get("width"), video.get("height")) != (1920, 1080):
            raise ProductionError(
                f"{picture_path} must be 1920x1080; got "
                f"{video.get('width')}x{video.get('height')}."
            )
        if video.get("r_frame_rate") != "60/1":
            raise ProductionError(f"{picture_path} must be 60 fps.")
        picture_in = float(segment.get("picture_in_seconds", 0.0))
        duration = float(segment["duration_seconds"])
        fit_mode = segment.get("picture_fit_mode", "strict")
        if fit_mode not in {"strict", "loop", "freeze_last_frame"}:
            raise ProductionError(
                f"{segment['segment_id']} has unsupported picture_fit_mode {fit_mode!r}."
            )
        available = picture_probe["duration_seconds"] - picture_in
        if not math.isfinite(picture_in) or picture_in < 0 or available <= 0:
            raise ProductionError(
                f"{segment['segment_id']} has an invalid picture in-point."
            )
        if (
            duration > available + FRAME_TOLERANCE
            and fit_mode == "strict"
        ):
            raise ProductionError(
                f"{segment['segment_id']} needs {duration:.3f}s but only "
                f"{available:.3f}s are available; use loop or freeze_last_frame "
                "only when visually approved."
            )
        resolved_segments.append(
            {
                **segment,
                "picture_path": picture_path,
                "picture_probe": picture_probe,
                "picture_fit_mode": fit_mode,
                "picture_available_seconds": available,
            }
        )

    voiceovers = edl.get("voiceovers")
    if not isinstance(voiceovers, list) or len(voiceovers) != 52:
        raise ProductionError("The final EDL must list exactly 52 voiceovers.")
    voice_by_id: dict[str, dict[str, Any]] = {}
    shot_bounds = {
        item["shot_id"]: (
            float(item["start_seconds"]),
            float(item["start_seconds"]) + float(item["duration_seconds"]),
        )
        for item in edl["programme_segments"]
        if item["kind"] == "shot"
    }
    resolved_voiceovers = []
    for voice in voiceovers:
        shot_id = voice.get("shot_id")
        if shot_id not in shot_bounds or shot_id in voice_by_id:
            raise ProductionError(f"Invalid or duplicate voiceover shot ID: {shot_id}.")
        voice_path = resolve_path(root, voice.get("file"), f"voiceover {shot_id}")
        voice_probe = probe_media(voice_path, ffprobe)
        _audio_stream(voice_probe, voice_path)
        start = voice.get("start_seconds")
        if (
            not isinstance(start, (int, float))
            or isinstance(start, bool)
            or not math.isfinite(start)
        ):
            raise ProductionError(f"{shot_id} voiceover start time is not measured.")
        shot_start, shot_end = shot_bounds[shot_id]
        voice_end = float(start) + voice_probe["duration_seconds"]
        if float(start) < shot_start - 1e-6 or voice_end > shot_end + FRAME_TOLERANCE:
            raise ProductionError(
                f"{shot_id} voiceover does not fit inside its approved shot interval."
            )
        voice_item = {
            **voice,
            "path": voice_path,
            "duration_seconds": voice_probe["duration_seconds"],
        }
        voice_by_id[shot_id] = voice_item
        resolved_voiceovers.append(voice_item)
    if set(voice_by_id) != {shot_id for shot_id, _ in expected_shots}:
        raise ProductionError("Voiceover records do not cover the canonical 52 shots.")

    stems = edl.get("audio_stems", {})
    resolved_stems: dict[str, Path] = {}
    for name in STEM_NAMES:
        stem_path = resolve_path(root, stems.get(name), f"{name} master stem")
        stem_probe = probe_media(stem_path, ffprobe)
        audio = _audio_stream(stem_probe, stem_path)
        if abs(stem_probe["duration_seconds"] - TARGET_SECONDS) > FRAME_TOLERANCE:
            raise ProductionError(
                f"{name} stem must be 51:36; got {stem_probe['duration_seconds']:.3f}s."
            )
        if int(audio.get("sample_rate", 0)) != SAMPLE_RATE:
            raise ProductionError(f"{name} stem must be 48 kHz.")
        if int(audio.get("channels", 0)) != 2:
            raise ProductionError(f"{name} stem must be stereo.")
        if audio.get("codec_name") != "pcm_s24le":
            raise ProductionError(f"{name} stem must be 24-bit PCM WAV.")
        resolved_stems[name] = stem_path

    foley = []
    for index, event in enumerate(edl.get("foley_events", []), start=1):
        event_path = resolve_path(root, event.get("file"), f"foley event {index}")
        event_probe = probe_media(event_path, ffprobe)
        _audio_stream(event_probe, event_path)
        start = event.get("start_seconds")
        if (
            not isinstance(start, (int, float))
            or isinstance(start, bool)
            or not math.isfinite(start)
            or start < 0
        ):
            raise ProductionError(f"Foley event {index} has invalid start time.")
        if float(start) + event_probe["duration_seconds"] > TARGET_SECONDS + FRAME_TOLERANCE:
            raise ProductionError(f"Foley event {index} extends past programme end.")
        foley.append(
            {
                **event,
                "path": event_path,
                "duration_seconds": event_probe["duration_seconds"],
            }
        )

    subtitle_path = resolve_path(
        root, edl.get("subtitles_file"), "approved subtitle file"
    )
    return {
        "edl": edl,
        "scene_durations": scene_durations,
        "segments": resolved_segments,
        "voiceovers": resolved_voiceovers,
        "audio_stems": resolved_stems,
        "foley_events": foley,
        "subtitles": subtitle_path,
    }


def _format_seconds(value: float) -> str:
    return f"{value:.9f}".rstrip("0").rstrip(".")


def _gain(db: float) -> float:
    return 10.0 ** (float(db) / 20.0)


def render_feature_film(
    assets: dict[str, Any],
    *,
    output_dir: Path,
    ffmpeg: str = "ffmpeg",
) -> dict[str, str]:
    output_dir.mkdir(parents=True, exist_ok=True)
    video_filter = output_dir / "feature_video_filter.txt"
    audio_filter = output_dir / "feature_audio_filter.txt"
    picture_path = output_dir / "DFT_STUDIO_V4_4_picture_master.mp4"
    audio_path = output_dir / "DFT_STUDIO_V4_4_audio_master.wav"
    master_path = output_dir / "DFT_STUDIO_V4_4_MASTER.mp4"

    video_command = [ffmpeg, "-hide_banner", "-y"]
    for segment in assets["segments"]:
        if segment["picture_fit_mode"] == "loop":
            video_command.extend(["-stream_loop", "-1"])
        video_command.extend(["-i", str(segment["picture_path"])])

    video_filters = []
    video_labels = []
    for index, segment in enumerate(assets["segments"]):
        duration_value = float(segment["duration_seconds"])
        picture_in_value = float(segment.get("picture_in_seconds", 0.0))
        available = float(segment["picture_available_seconds"])
        source_duration = min(duration_value, available)
        tail_duration = max(0.0, duration_value - source_duration)
        duration = _format_seconds(duration_value)
        picture_in = _format_seconds(picture_in_value)
        source_duration_text = _format_seconds(source_duration)
        label = f"v{index}"
        filter_chain = (
            f"[{index}:v]trim=start={picture_in}:duration={source_duration_text},"
            "setpts=PTS-STARTPTS,"
            "scale=1920:1080:force_original_aspect_ratio=decrease,"
            "pad=1920:1080:(ow-iw)/2:(oh-ih)/2:black,"
            "fps=60"
        )
        if (
            segment["picture_fit_mode"] == "freeze_last_frame"
            and tail_duration > FRAME_TOLERANCE
        ):
            filter_chain += (
                f",tpad=stop_mode=clone:stop_duration={_format_seconds(tail_duration)}"
            )
        filter_chain += (
            f",trim=duration={duration},setsar=1,format=yuv420p[{label}]"
        )
        video_filters.append(filter_chain)
        video_labels.append(f"[{label}]")
    video_filters.append(
        "".join(video_labels)
        + f"concat=n={len(video_labels)}:v=1:a=0[vout]"
    )
    video_filter.write_text(";\n".join(video_filters), encoding="utf-8")
    video_command.extend(
        [
            "-filter_complex_script",
            str(video_filter),
            "-map",
            "[vout]",
            "-an",
            "-c:v",
            "libx264",
            "-preset",
            "slow",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-r",
            "60",
            "-movflags",
            "+faststart",
            "-t",
            _format_seconds(TARGET_SECONDS),
            str(picture_path),
        ]
    )
    _run(video_command)

    audio_inputs: list[Path] = [
        assets["audio_stems"]["sonification"],
        assets["audio_stems"]["music"],
        assets["audio_stems"]["ambience"],
    ]
    audio_filters: list[str] = []
    stem_names = ("sonification", "music", "ambience")
    for index, name in enumerate(stem_names):
        label = f"stem_{name}"
        gain = _gain(assets["edl"].get("mix_settings", {}).get(f"{name}_gain_db", 0.0))
        audio_filters.append(
            f"[{index}:a]aresample={SAMPLE_RATE},"
            "aformat=sample_fmts=fltp:channel_layouts=stereo,"
            f"atrim=duration={TARGET_SECONDS},asetpts=PTS-STARTPTS,"
            f"volume={gain:.8f}[{label}]"
        )

    voice_labels = []
    for index, voice in enumerate(assets["voiceovers"], start=3):
        audio_inputs.append(voice["path"])
        label = f"voice_{index - 3}"
        delay_ms = max(0, round(float(voice["start_seconds"]) * 1000))
        gain = _gain(voice.get("gain_db", 0.0))
        audio_filters.append(
            f"[{index}:a]aresample={SAMPLE_RATE},"
            "aformat=sample_fmts=fltp:channel_layouts=stereo,"
            f"volume={gain:.8f},adelay={delay_ms}|{delay_ms},"
            f"apad=whole_dur={TARGET_SECONDS},"
            f"atrim=duration={TARGET_SECONDS},asetpts=PTS-STARTPTS"
            f"[{label}]"
        )
        voice_labels.append(f"[{label}]")

    voice_bus = "voice_bus"
    audio_filters.append(
        "".join(voice_labels)
        + f"amix=inputs={len(voice_labels)}:duration=longest:"
        "dropout_transition=0:normalize=0"
        f"[{voice_bus}]"
    )

    music_ducking = assets["edl"].get("mix_settings", {}).get(
        "music_ducking", True
    )
    if music_ducking:
        settings = assets["edl"].get("mix_settings", {})
        audio_filters.append(
            "[stem_music][voice_bus]sidechaincompress="
            f"threshold={float(settings.get('duck_threshold', 0.035)):.6f}:"
            f"ratio={float(settings.get('duck_ratio', 3.0)):.4f}:"
            f"attack={float(settings.get('duck_attack_ms', 30.0)):.2f}:"
            f"release={float(settings.get('duck_release_ms', 250.0)):.2f}"
            "[music_ducked]"
        )
        music_label = "[music_ducked]"
    else:
        music_label = "[stem_music]"

    mix_labels = [
        "[stem_sonification]",
        "[stem_ambience]",
        music_label,
        "[voice_bus]",
    ]
    for index, event in enumerate(assets["foley_events"], start=3 + len(assets["voiceovers"])):
        audio_inputs.append(event["path"])
        label = f"foley_{index}"
        delay_ms = max(0, round(float(event["start_seconds"]) * 1000))
        gain = _gain(event.get("gain_db", 0.0))
        audio_filters.append(
            f"[{index}:a]aresample={SAMPLE_RATE},"
            "aformat=sample_fmts=fltp:channel_layouts=stereo,"
            f"volume={gain:.8f},adelay={delay_ms}|{delay_ms},"
            f"apad=whole_dur={TARGET_SECONDS},"
            f"atrim=duration={TARGET_SECONDS},asetpts=PTS-STARTPTS"
            f"[{label}]"
        )
        mix_labels.append(f"[{label}]")

    limiter = float(
        assets["edl"].get("mix_settings", {}).get("master_limiter_ceiling", 0.95)
    )
    audio_filters.append(
        "".join(mix_labels)
        + f"amix=inputs={len(mix_labels)}:duration=longest:"
        "dropout_transition=0:normalize=0,"
        f"alimiter=limit={limiter:.4f}:attack=5:release=50,"
        f"atrim=duration={TARGET_SECONDS},asetpts=PTS-STARTPTS[master]"
    )

    audio_filter.write_text(";\n".join(audio_filters), encoding="utf-8")
    audio_command = [ffmpeg, "-hide_banner", "-y"]
    for path in audio_inputs:
        audio_command.extend(["-i", str(path)])
    audio_command.extend(
        [
            "-filter_complex_script",
            str(audio_filter),
            "-map",
            "[master]",
            "-c:a",
            "pcm_s24le",
            "-ar",
            str(SAMPLE_RATE),
            "-ac",
            "2",
            "-t",
            _format_seconds(TARGET_SECONDS),
            str(audio_path),
        ]
    )
    _run(audio_command)

    mux_command = [
        ffmpeg,
        "-hide_banner",
        "-y",
        "-i",
        str(picture_path),
        "-i",
        str(audio_path),
        "-i",
        str(assets["subtitles"]),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-map",
        "2:s:0",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "320k",
        "-ar",
        str(SAMPLE_RATE),
        "-c:s",
        "mov_text",
        "-metadata:s:s:0",
        "language=spa",
        "-t",
        _format_seconds(TARGET_SECONDS),
        "-movflags",
        "+faststart",
        str(master_path),
    ]
    _run(mux_command)

    final_probe = probe_media(master_path)
    if abs(final_probe["duration_seconds"] - TARGET_SECONDS) > FRAME_TOLERANCE:
        raise ProductionError(
            f"Final master duration is {final_probe['duration_seconds']:.3f}s, "
            f"expected {TARGET_SECONDS:.3f}s."
        )
    final_video = next(
        stream for stream in final_probe["streams"]
        if stream.get("codec_type") == "video"
    )
    final_audio = _audio_stream(final_probe, master_path)
    if (
        final_video.get("width") != 1920
        or final_video.get("height") != 1080
        or final_video.get("r_frame_rate") != "60/1"
    ):
        raise ProductionError("Final MP4 is not 1920x1080 at 60 fps.")
    if (
        int(final_audio.get("sample_rate", 0)) != SAMPLE_RATE
        or int(final_audio.get("channels", 0)) != 2
    ):
        raise ProductionError("Final MP4 audio is not 48 kHz stereo.")
    return {
        "picture_master": str(picture_path),
        "audio_master": str(audio_path),
        "feature_film_master": str(master_path),
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate and assemble the complete DFT-STUDIO V4.4 feature film."
    )
    parser.add_argument(
        "--edl",
        type=Path,
        default=Path("production/manifests/approved_edl_v4_4.json"),
    )
    parser.add_argument(
        "--inventory",
        type=Path,
        default=Path("outputs/v4_4_full_production/render_inventory.csv"),
    )
    parser.add_argument(
        "--timeline",
        type=Path,
        default=Path("production/manifests/timeline_v4_4_draft.json"),
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs/v4_4_final"),
    )
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--ffprobe", default="ffprobe")
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()

    for executable in (args.ffmpeg, args.ffprobe):
        if shutil.which(executable) is None:
            parser.error(f"Required executable not found on PATH: {executable}")

    root = Path.cwd().resolve()
    edl_path = args.edl.resolve() if args.edl.is_absolute() else root / args.edl
    inventory_path = (
        args.inventory.resolve()
        if args.inventory.is_absolute()
        else root / args.inventory
    )
    timeline_path = (
        args.timeline.resolve()
        if args.timeline.is_absolute()
        else root / args.timeline
    )

    assets = validate_feature_assets(
        edl_path,
        root=root,
        inventory_path=inventory_path,
        timeline_path=timeline_path,
        ffprobe=args.ffprobe,
    )
    if args.validate_only:
        print(
            json.dumps(
                {
                    "status": "INPUTS_VALIDATED",
                    "target_seconds": TARGET_SECONDS,
                    "segments": len(assets["segments"]),
                    "voiceovers": len(assets["voiceovers"]),
                    "foley_events": len(assets["foley_events"]),
                    "audio_stems": list(assets["audio_stems"]),
                },
                indent=2,
            )
        )
        return

    outputs = render_feature_film(
        assets,
        output_dir=args.output_dir.resolve(),
        ffmpeg=args.ffmpeg,
    )
    report = {
        "status": "MASTER_RENDERED",
        "programme_target_seconds": TARGET_SECONDS,
        "programme_target_timecode": "51:36",
        "sample_rate_hz": SAMPLE_RATE,
        "bit_depth": 24,
        "channels": 2,
        "frame_rate": FPS,
        "resolution": "1920x1080",
        "outputs": outputs,
        "visual_review_status": "REQUIRED",
        "audio_technical_qc_status": "duration_and_format_verified; critical_listening_required",
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "feature_film_manifest.json").write_text(
        json.dumps(report, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
