from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

import pytest

from dft_studio.production import feature_film_v4_4 as feature


ROOT = Path(__file__).resolve().parents[1]
TIMELINE_PATH = ROOT / "production" / "manifests" / "timeline_v4_4_draft.json"


def build_edl_assets(root: Path) -> tuple[Path, Path]:
    timeline = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    expected_shots = [
        (shot["shot_id"], shot["scene_id"]) for shot in timeline["shots"]
    ]
    segments: list[dict[str, Any]] = []
    cursor_frames = 0

    for index, (shot_id, scene_id) in enumerate(expected_shots):
        frame_count = 3157 if index < 48 else 3156
        picture = root / "pictures" / f"{shot_id.replace('.', '_')}.mp4"
        picture.parent.mkdir(parents=True, exist_ok=True)
        picture.touch()
        segments.append(
            {
                "segment_id": f"SHOT-{shot_id}",
                "kind": "shot",
                "shot_id": shot_id,
                "scene_id": scene_id,
                "start_seconds": cursor_frames / 60,
                "duration_seconds": frame_count / 60,
                "picture_in_seconds": 0.0,
                "picture_file": None,
                "timing_source": "APPROVED_EDL",
            }
        )
        cursor_frames += frame_count

    for index, scene_id in enumerate(
        ("SC01", "SC03", "SC06", "SC08", "SC11"), start=1
    ):
        relative = Path("pictures") / f"DEMO-{index:02d}.mp4"
        picture = root / relative
        picture.parent.mkdir(parents=True, exist_ok=True)
        picture.touch()
        segments.append(
            {
                "segment_id": f"DEMO-{index:02d}",
                "kind": "demonstration",
                "scene_id": scene_id,
                "start_seconds": cursor_frames / 60,
                "duration_seconds": 48.0,
                "picture_in_seconds": 0.0,
                "picture_file": relative.as_posix(),
                "timing_source": "APPROVED_EDL",
            }
        )
        cursor_frames += 48 * 60

    for index in range(1, 13):
        relative = Path("pictures") / f"TRANSITION-{index:02d}.mp4"
        picture = root / relative
        picture.parent.mkdir(parents=True, exist_ok=True)
        picture.touch()
        segments.append(
            {
                "segment_id": f"TRANSITION-{index:02d}",
                "kind": "transition",
                "scene_id": f"SC{index:02d}",
                "start_seconds": cursor_frames / 60,
                "duration_seconds": 10.0,
                "picture_in_seconds": 0.0,
                "picture_file": relative.as_posix(),
                "timing_source": "APPROVED_EDL",
            }
        )
        cursor_frames += 10 * 60

    assert cursor_frames == 3096 * 60

    voiceovers = []
    for segment in segments:
        if segment["kind"] != "shot":
            continue
        shot_id = segment["shot_id"]
        relative = Path("voiceovers") / f"{shot_id.replace('.', '_')}.wav"
        voice_path = root / relative
        voice_path.parent.mkdir(parents=True, exist_ok=True)
        voice_path.touch()
        voiceovers.append(
            {
                "shot_id": shot_id,
                "file": relative.as_posix(),
                "start_seconds": segment["start_seconds"],
                "gain_db": 0.0,
            }
        )

    stems: dict[str, str] = {}
    for name in ("sonification", "music", "ambience"):
        relative = Path("stems") / f"{name}.wav"
        stem_path = root / relative
        stem_path.parent.mkdir(parents=True, exist_ok=True)
        stem_path.touch()
        stems[name] = relative.as_posix()

    subtitles = root / "subtitles" / "v4_4_master.srt"
    subtitles.parent.mkdir(parents=True, exist_ok=True)
    subtitles.write_text(
        "1\n00:00:00,000 --> 00:00:02,000\nPrueba de subtítulos.\n",
        encoding="utf-8",
    )

    edl = {
        "approved": True,
        "programme_target_seconds": 3096,
        "frame_rate": 60,
        "programme_segments": segments,
        "voiceovers": voiceovers,
        "audio_stems": stems,
        "foley_events": [],
        "subtitles_file": subtitles.relative_to(root).as_posix(),
        "mix_settings": {"music_ducking": True},
    }
    edl_path = root / "approved_edl.json"
    edl_path.write_text(
        json.dumps(edl, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    inventory_path = root / "render_inventory.csv"
    with inventory_path.open(
        "w", encoding="utf-8", newline=""
    ) as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "shot_id",
                "manim_class",
                "status",
                "duration_s",
                "width",
                "height",
                "fps",
                "path",
            ],
        )
        writer.writeheader()
        for segment in segments:
            if segment["kind"] != "shot":
                continue
            picture = (
                root
                / "pictures"
                / f"{segment['shot_id'].replace('.', '_')}.mp4"
            )
            writer.writerow(
                {
                    "shot_id": segment["shot_id"],
                    "manim_class": "TestScene",
                    "status": "RENDERED",
                    "duration_s": "100",
                    "width": "1920",
                    "height": "1080",
                    "fps": "60/1",
                    "path": str(picture),
                }
            )

    return edl_path, inventory_path


def fake_probe_media(path: Path, ffprobe: str = "ffprobe") -> dict[str, Any]:
    if path.suffix == ".mp4":
        return {
            "duration_seconds": 100.0,
            "streams": [
                {
                    "codec_type": "video",
                    "codec_name": "h264",
                    "width": 1920,
                    "height": 1080,
                    "r_frame_rate": "60/1",
                }
            ],
        }
    if path.parent.name == "stems":
        return {
            "duration_seconds": 3096.0,
            "streams": [
                {
                    "codec_type": "audio",
                    "codec_name": "pcm_s24le",
                    "sample_rate": "48000",
                    "channels": 2,
                    "bits_per_sample": 24,
                }
            ],
        }
    return {
        "duration_seconds": 2.0,
        "streams": [
            {
                "codec_type": "audio",
                "codec_name": "pcm_s24le",
                "sample_rate": "48000",
                "channels": 1,
                "bits_per_sample": 24,
            }
        ],
    }


def test_feature_asset_gate_accepts_complete_picture_and_audio_inputs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    edl_path, inventory_path = build_edl_assets(tmp_path)
    monkeypatch.setattr(feature, "probe_media", fake_probe_media)

    assets = feature.validate_feature_assets(
        edl_path,
        root=tmp_path,
        inventory_path=inventory_path,
        timeline_path=TIMELINE_PATH,
    )

    assert len(assets["segments"]) == 69
    assert len(assets["voiceovers"]) == 52
    assert set(assets["audio_stems"]) == {
        "sonification",
        "music",
        "ambience",
    }
    assert assets["edl"]["programme_target_seconds"] == 3096
    assert assets["subtitles"].is_file()


def test_feature_asset_gate_rejects_missing_voiceover(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    edl_path, inventory_path = build_edl_assets(tmp_path)
    edl = json.loads(edl_path.read_text(encoding="utf-8"))
    edl["voiceovers"].pop()
    edl_path.write_text(json.dumps(edl), encoding="utf-8")
    monkeypatch.setattr(feature, "probe_media", fake_probe_media)

    with pytest.raises(feature.ProductionError, match="exactly 52 voiceovers"):
        feature.validate_feature_assets(
            edl_path,
            root=tmp_path,
            inventory_path=inventory_path,
            timeline_path=TIMELINE_PATH,
        )


def test_feature_asset_gate_rejects_non_stereo_music_stem(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    edl_path, inventory_path = build_edl_assets(tmp_path)
    original_probe = fake_probe_media

    def probe(path: Path, ffprobe: str = "ffprobe") -> dict[str, Any]:
        result = original_probe(path, ffprobe)
        if path.name == "music.wav":
            result["streams"][0]["channels"] = 1
        return result

    monkeypatch.setattr(feature, "probe_media", probe)
    with pytest.raises(feature.ProductionError, match="stereo"):
        feature.validate_feature_assets(
            edl_path,
            root=tmp_path,
            inventory_path=inventory_path,
            timeline_path=TIMELINE_PATH,
        )


def test_probe_media_requests_audio_codec_and_bit_depth(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    media = tmp_path / "master.wav"
    media.touch()
    captured: dict[str, Any] = {}

    def fake_run(command: list[str], *, capture: bool = False) -> str:
        captured["command"] = command
        return json.dumps(
            {
                "format": {"duration": "3096.0"},
                "streams": [
                    {
                        "codec_type": "audio",
                        "codec_name": "pcm_s24le",
                        "sample_rate": "48000",
                        "channels": 2,
                        "bits_per_sample": 24,
                    }
                ],
            }
        )

    monkeypatch.setattr(feature, "_run", fake_run)
    result = feature.probe_media(media)
    entries = captured["command"][captured["command"].index("-show_entries") + 1]

    assert result["duration_seconds"] == pytest.approx(3096.0)
    assert "codec_name" in entries
    assert "bits_per_sample" in entries
