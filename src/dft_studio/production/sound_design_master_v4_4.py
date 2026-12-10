from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path
from typing import Any

from dft_studio.production.picture_master_v4_4 import (
    PROGRAMME_SECONDS,
    load_provisional_picture_scene_durations,
    probe_video,
)
from dft_studio.production.procedural_audio_v4_4 import render_procedural_stems
from dft_studio.production.sonification_v4_4 import render_sonification

SAMPLE_RATE_HZ = 48_000


class SoundDesignMasterError(RuntimeError):
    """Raised when the provisional audiovisual master fails an acceptance gate."""


def _run(command: list[str], label: str) -> None:
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode:
        raise SoundDesignMasterError(
            f"{label} failed with exit code {result.returncode}: {result.stderr.strip()}"
        )


def _probe_av(path: Path, *, ffprobe: str) -> dict[str, Any]:
    result = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            (
                "format=duration:"
                "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels"
            ),
            "-of",
            "json",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise SoundDesignMasterError(
            f"ffprobe failed for {path}: {result.stderr.strip()}"
        )
    try:
        payload = json.loads(result.stdout)
        duration = float(payload["format"]["duration"])
        video = next(
            stream for stream in payload["streams"]
            if stream.get("codec_type") == "video"
        )
        audio = next(
            stream for stream in payload["streams"]
            if stream.get("codec_type") == "audio"
        )
    except (KeyError, TypeError, ValueError, StopIteration, json.JSONDecodeError) as exc:
        raise SoundDesignMasterError(f"Invalid audiovisual streams in {path}.") from exc
    return {"duration_seconds": duration, "video": video, "audio": audio}


def render_sound_design_master(
    *,
    picture_master: Path,
    picture_edl: Path,
    timeline_path: Path,
    source_shot_manifest_path: Path,
    output_dir: Path,
    ffmpeg: str = "ffmpeg",
    ffprobe: str = "ffprobe",
    keep_lossless_stems: bool = False,
    chunk_seconds: float = 2.0,
) -> dict[str, Any]:
    """Create a 51:36 no-voice sound-design cut from the provisional picture EDL."""
    if not picture_master.is_file():
        raise SoundDesignMasterError(f"Picture master does not exist: {picture_master}.")
    if not source_shot_manifest_path.is_file():
        raise SoundDesignMasterError(
            "Narration source mapping is missing. Run source-PDF narration extraction first."
        )
    durations = load_provisional_picture_scene_durations(
        picture_edl,
        timeline_path=timeline_path,
    )
    picture_probe = probe_video(picture_master, ffprobe=ffprobe)
    if (
        (picture_probe["video"].get("width"), picture_probe["video"].get("height"))
        != (1920, 1080)
        or picture_probe["video"].get("r_frame_rate") != "60/1"
        or abs(picture_probe["duration_seconds"] - PROGRAMME_SECONDS) > 0.02
    ):
        raise SoundDesignMasterError(
            "Input picture master must be 51:36, 1920x1080, 60 fps."
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    sonification_dir = output_dir / "sonification"
    procedural_dir = output_dir / "procedural_audio"
    sonification_manifest = render_sonification(
        sonification_dir,
        mode="provisional",
        timeline_path=timeline_path,
        source_shot_manifest_path=source_shot_manifest_path,
        provisional_edl_path=picture_edl,
        keep_scene_tracks=keep_lossless_stems,
        sample_rate_hz=SAMPLE_RATE_HZ,
        chunk_seconds=chunk_seconds,
    )
    procedural_manifest = render_procedural_stems(
        procedural_dir,
        durations,
        sample_rate_hz=SAMPLE_RATE_HZ,
        chunk_seconds=chunk_seconds,
    )

    sonification_wav = sonification_dir / sonification_manifest["master_file"]
    music_wav = procedural_dir / procedural_manifest["stems"]["music"]
    ambience_wav = procedural_dir / procedural_manifest["stems"]["ambience"]
    for audio_path in (sonification_wav, music_wav, ambience_wav):
        if not audio_path.is_file():
            raise SoundDesignMasterError(f"Required generated audio stem is missing: {audio_path}.")

    mix_path = output_dir / "DFT_STUDIO_V4_4_SOUND_DESIGN_MIX.m4a"
    mix_filter = (
        "[1:a]volume=0.58[son];"
        "[2:a]volume=0.28[music];"
        "[3:a]volume=0.62[amb];"
        "[son][music][amb]"
        "amix=inputs=3:duration=longest:dropout_transition=0:normalize=0,"
        "alimiter=limit=0.95[mix]"
    )
    _run(
        [
            ffmpeg,
            "-hide_banner",
            "-y",
            "-i",
            str(picture_master),
            "-i",
            str(sonification_wav),
            "-i",
            str(music_wav),
            "-i",
            str(ambience_wav),
            "-filter_complex",
            mix_filter,
            "-map",
            "[mix]",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-ar",
            str(SAMPLE_RATE_HZ),
            "-ac",
            "2",
            "-t",
            str(PROGRAMME_SECONDS),
            "-movflags",
            "+faststart",
            str(mix_path),
        ],
        "AAC sound-design mix",
    )

    output_path = output_dir / "DFT_STUDIO_V4_4_SOUND_DESIGN_MASTER.mp4"
    _run(
        [
            ffmpeg,
            "-hide_banner",
            "-y",
            "-i",
            str(picture_master),
            "-i",
            str(mix_path),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "copy",
            "-t",
            str(PROGRAMME_SECONDS),
            "-movflags",
            "+faststart",
            str(output_path),
        ],
        "picture/audio mux",
    )
    final_probe = _probe_av(output_path, ffprobe=ffprobe)
    video = final_probe["video"]
    audio = final_probe["audio"]
    if (
        (video.get("width"), video.get("height")) != (1920, 1080)
        or video.get("r_frame_rate") != "60/1"
        or audio.get("codec_name") != "aac"
        or audio.get("sample_rate") != str(SAMPLE_RATE_HZ)
        or audio.get("channels") != 2
        or abs(final_probe["duration_seconds"] - PROGRAMME_SECONDS) > 0.05
    ):
        raise SoundDesignMasterError(
            "Sound-design master failed the 51:36, 1080p60, AAC 48 kHz stereo gate."
        )

    if not keep_lossless_stems:
        for folder in (sonification_dir, procedural_dir):
            for wav_path in folder.rglob("*.wav"):
                wav_path.unlink(missing_ok=True)

    manifest = {
        "schema_version": "1.0.0-provisional-av",
        "project": "DFT-STUDIO V4.4",
        "status": "SOUND_DESIGN_MASTER_COMPLETE__VOICEOVER_NOT_INCLUDED",
        "output_file": str(output_path.resolve()),
        "programme_duration_seconds": round(final_probe["duration_seconds"], 6),
        "programme_duration_timecode": "00:51:36",
        "resolution": "1920x1080",
        "frame_rate": "60/1",
        "audio": {
            "codec": audio.get("codec_name"),
            "sample_rate_hz": int(audio.get("sample_rate", "0")),
            "channels": audio.get("channels"),
            "mix_file": str(mix_path.resolve()),
            "sonification_manifest": str(
                (sonification_dir / "sonification_manifest.json").resolve()
            ),
            "procedural_audio_manifest": str(
                (procedural_dir / "procedural_audio_manifest.json").resolve()
            ),
        },
        "voiceover_included": False,
        "narration_status": "52_RECORDED_TAKES_NOT_PRESENT",
        "timing_status": "PROVISIONAL_PICTURE_EDL__NOT_AUDIO_LOCKED",
        "lossless_wav_stems_retained": keep_lossless_stems,
        "mix_gains": {
            "mathematical_sonification": 0.58,
            "procedural_music": 0.28,
            "procedural_ambience": 0.62,
        },
        "notes": [
            "This is the complete-duration audiovisual sound-design cut, without spoken narration.",
            "Its 51:36 timing follows the provisional picture EDL, not measured voice recordings.",
            (
                "The procedural score is original sound design; its pitches and gains "
                "are not measured source data."
            ),
            (
                "The narrated final master remains gated on 52 recorded voiceovers "
                "and an approved audio EDL."
            ),
        ],
    }
    manifest_path = output_dir / "sound_design_master_manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render the 51:36 provisional DFT-STUDIO audiovisual cut without voiceover."
    )
    parser.add_argument(
        "--picture-master",
        type=Path,
        default=Path(
            "outputs/v4_4_full_production/picture_master/DFT_STUDIO_V4_4_PICTURE_MASTER.mp4"
        ),
    )
    parser.add_argument(
        "--picture-edl",
        type=Path,
        default=Path(
            "outputs/v4_4_full_production/picture_master/provisional_picture_edl.json"
        ),
    )
    parser.add_argument(
        "--timeline",
        type=Path,
        default=Path("production/manifests/timeline_v4_4_draft.json"),
    )
    parser.add_argument(
        "--source-shot-manifest",
        type=Path,
        default=Path("outputs/v4_4_audio_assets/v4_4_narration_manifest.json"),
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs/v4_4_full_production/sound_design"),
    )
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--ffprobe", default="ffprobe")
    parser.add_argument("--chunk-seconds", type=float, default=2.0)
    parser.add_argument("--keep-lossless-stems", action="store_true")
    args = parser.parse_args()

    manifest = render_sound_design_master(
        picture_master=args.picture_master,
        picture_edl=args.picture_edl,
        timeline_path=args.timeline,
        source_shot_manifest_path=args.source_shot_manifest,
        output_dir=args.output_dir,
        ffmpeg=args.ffmpeg,
        ffprobe=args.ffprobe,
        keep_lossless_stems=args.keep_lossless_stems,
        chunk_seconds=args.chunk_seconds,
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
