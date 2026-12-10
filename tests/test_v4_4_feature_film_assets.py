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
    inventory_rows = []
    voiceovers = []
    demo_scenes = {"SC01", "SC03", "SC06", "SC08", "SC11"}
    demo_index = 0
    shot_index = 0
    for scene_number in range(1, 13):
        scene_id = f"SC{scene_number:02d}"
        for shot_id, shot_scene_id in expected_shots:
            if shot_scene_id != scene_id:
                continue
            picture = root / "pictures" / f"{shot_id.replace('.', '_')}.mp4"
            picture.parent.mkdir(parents=True, exist_ok=True)
            picture.touch()
            frame_count = 3157 if shot_index < 48 else 3156
            segment = {
                "segment_id": f"SHOT-{shot_id}",
                "kind": "shot",
                "shot_id": shot_id,
                "scene_id": scene_id,
                "start_seconds": cursor_frames / 60,
                "duration_seconds": frame_count / 60,
                "picture_in_seconds": 0.0,
                "picture_file": None,
                "picture_fit_mode": "loop",
                "timing_source": "APPROVED_EDL",
            }
            segments.append(segment)
            inventory_rows.append({
                "shot_id": shot_id,
                "manim_class": "TestScene",
                "status": "RENDERED",
                "duration_s": "100",
                "width": "1920",
                "height": "1080",
                "fps": "60/1",
                "path": str(picture),
            })
            voice_relative = Path("voiceovers") / f"{shot_id.replace('.', '_')}.wav"
            voice_path = root / voice_relative
            voice_path.parent.mkdir(parents=True, exist_ok=True)
            voice_path.touch()
            voiceovers.append({
                "shot_id": shot_id,
                "file": voice_relative.as_posix(),
                "start_seconds": segment["start_seconds"],
                "gain_db": 0.0,
            })
            cursor_frames += frame_count
            shot_index += 1

        if scene_id in demo_scenes:
            demo_index += 1
            relative = Path("pictures") / f"DEMO-{demo_index:02d}.mp4"
            picture = root / relative
            picture.parent.mkdir(parents=True, exist_ok=True)
            picture.touch()
            segments.append({
                "segment_id": f"DEMO-{demo_index:02d}",
                "kind": "demonstration",
                "scene_id": scene_id,
                "start_seconds": cursor_frames / 60,
                "duration_seconds": 48.0,
                "picture_in_seconds": 0.0,
                "picture_file": relative.as_posix(),
                "picture_fit_mode": "strict",
                "timing_source": "APPROVED_EDL",
            })
            cursor_frames += 48 * 60

        relative = Path("pictures") / f"TRANSITION-{scene_number:02d}.mp4"
        picture = root / relative
        picture.parent.mkdir(parents=True, exist_ok=True)
        picture.touch()
        segments.append({
            "segment_id": f"TRANSITION-{scene_number:02d}",
            "kind": "transition",
            "scene_id": scene_id,
            "start_seconds": cursor_frames / 60,
            "duration_seconds": 10.0,
            "picture_in_seconds": 0.0,
            "picture_file": relative.as_posix(),
            "picture_fit_mode": "strict",
            "timing_source": "APPROVED_EDL",
        })
        cursor_frames += 10 * 60

    assert shot_index == 52
    assert cursor_frames == 3096 * 60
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
    with inventory_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "shot_id", "manim_class", "status", "duration_s",
                "width", "height", "fps", "path",
            ],
        )
        writer.writeheader()
        writer.writerows(inventory_rows)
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


def test_feature_asset_gate_accepts_loop_for_short_manime_clip(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    edl_path, inventory_path = build_edl_assets(tmp_path)
    original_probe = fake_probe_media

    def short_probe(path: Path, ffprobe: str = "ffprobe") -> dict[str, Any]:
        result = original_probe(path, ffprobe)
        if path.name == "M1_1.mp4":
            result["duration_seconds"] = 8.0
        return result

    monkeypatch.setattr(feature, "probe_media", short_probe)
    assets = feature.validate_feature_assets(
        edl_path,
        root=tmp_path,
        inventory_path=inventory_path,
        timeline_path=TIMELINE_PATH,
    )
    first_shot = next(
        segment for segment in assets["segments"]
        if segment["segment_id"] == "SHOT-M1.1"
    )
    assert first_shot["picture_fit_mode"] == "loop"
    assert first_shot["picture_available_seconds"] == pytest.approx(8.0)


def test_feature_asset_gate_rejects_short_clip_in_strict_mode(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    edl_path, inventory_path = build_edl_assets(tmp_path)
    edl = json.loads(edl_path.read_text(encoding="utf-8"))
    first_shot = next(
        segment for segment in edl["programme_segments"]
        if segment["segment_id"] == "SHOT-M1.1"
    )
    first_shot["picture_fit_mode"] = "strict"
    edl_path.write_text(json.dumps(edl), encoding="utf-8")
    original_probe = fake_probe_media

    def short_probe(path: Path, ffprobe: str = "ffprobe") -> dict[str, Any]:
        result = original_probe(path, ffprobe)
        if path.name == "M1_1.mp4":
            result["duration_seconds"] = 8.0
        return result

    monkeypatch.setattr(feature, "probe_media", short_probe)
    with pytest.raises(feature.ProductionError, match="loop or freeze_last_frame"):
        feature.validate_feature_assets(
            edl_path,
            root=tmp_path,
            inventory_path=inventory_path,
            timeline_path=TIMELINE_PATH,
        )


def test_feature_asset_gate_accepts_freeze_last_frame_for_short_clip(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    edl_path, inventory_path = build_edl_assets(tmp_path)
    edl = json.loads(edl_path.read_text(encoding="utf-8"))
    first_shot = next(
        segment for segment in edl["programme_segments"]
        if segment["segment_id"] == "SHOT-M1.1"
    )
    first_shot["picture_fit_mode"] = "freeze_last_frame"
    edl_path.write_text(json.dumps(edl), encoding="utf-8")
    original_probe = fake_probe_media

    def short_probe(path: Path, ffprobe: str = "ffprobe") -> dict[str, Any]:
        result = original_probe(path, ffprobe)
        if path.name == "M1_1.mp4":
            result["duration_seconds"] = 8.0
        return result

    monkeypatch.setattr(feature, "probe_media", short_probe)
    assets = feature.validate_feature_assets(
        edl_path,
        root=tmp_path,
        inventory_path=inventory_path,
        timeline_path=TIMELINE_PATH,
    )
    first_shot = next(
        segment for segment in assets["segments"]
        if segment["segment_id"] == "SHOT-M1.1"
    )
    assert first_shot["picture_fit_mode"] == "freeze_last_frame"
