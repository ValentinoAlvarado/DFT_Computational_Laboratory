from __future__ import annotations

import json
from pathlib import Path

import pytest

from dft_studio.production.feature_film_v4_4 import (
    ProductionError,
    validate_programme_timing,
)

ROOT = Path(__file__).resolve().parents[1]
TIMELINE_PATH = ROOT / "production" / "manifests" / "timeline_v4_4_draft.json"


def build_approved_edl() -> tuple[dict, list[tuple[str, str]]]:
    timeline = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    expected_shots = [
        (shot["shot_id"], shot["scene_id"]) for shot in timeline["shots"]
    ]
    segments = []
    cursor_frames = 0

    for index, (shot_id, scene_id) in enumerate(expected_shots):
        frame_count = 3157 if index < 48 else 3156
        segments.append(
            {
                "segment_id": f"SHOT-{shot_id}",
                "kind": "shot",
                "shot_id": shot_id,
                "scene_id": scene_id,
                "start_seconds": cursor_frames / 60,
                "duration_seconds": frame_count / 60,
                "timing_source": "APPROVED_EDL",
            }
        )
        cursor_frames += frame_count

    for index, scene_id in enumerate(
        ("SC01", "SC03", "SC06", "SC08", "SC11"), start=1
    ):
        segments.append(
            {
                "segment_id": f"DEMO-{index:02d}",
                "kind": "demonstration",
                "scene_id": scene_id,
                "start_seconds": cursor_frames / 60,
                "duration_seconds": 48.0,
                "timing_source": "APPROVED_EDL",
            }
        )
        cursor_frames += 48 * 60

    for index in range(1, 13):
        segments.append(
            {
                "segment_id": f"TRANSITION-{index:02d}",
                "kind": "transition",
                "scene_id": f"SC{index:02d}",
                "start_seconds": cursor_frames / 60,
                "duration_seconds": 10.0,
                "timing_source": "APPROVED_EDL",
            }
        )
        cursor_frames += 10 * 60

    assert cursor_frames == 3096 * 60
    return (
        {
            "approved": True,
            "programme_target_seconds": 3096,
            "frame_rate": 60,
            "programme_segments": segments,
        },
        expected_shots,
    )


def test_full_feature_edl_allocates_all_51m36() -> None:
    edl, expected_shots = build_approved_edl()
    scene_durations = validate_programme_timing(edl, expected_shots)
    assert sum(scene_durations.values()) == pytest.approx(3096.0)
    assert set(scene_durations) == {f"SC{i:02d}" for i in range(1, 13)}


def test_feature_edl_rejects_unapproved_timeline() -> None:
    edl, expected_shots = build_approved_edl()
    edl["approved"] = False
    with pytest.raises(ProductionError, match="not approved"):
        validate_programme_timing(edl, expected_shots)


def test_feature_edl_rejects_missing_shot() -> None:
    edl, expected_shots = build_approved_edl()
    edl["programme_segments"] = [
        segment
        for segment in edl["programme_segments"]
        if segment.get("shot_id") != "M12.3"
    ]
    with pytest.raises(ProductionError, match="52 canonical shot IDs"):
        validate_programme_timing(edl, expected_shots)


def test_feature_edl_rejects_timeline_gap() -> None:
    edl, expected_shots = build_approved_edl()
    edl["programme_segments"][12]["start_seconds"] += 0.5
    with pytest.raises(ProductionError, match="gap or overlap"):
        validate_programme_timing(edl, expected_shots)


def test_feature_edl_requires_twelve_ten_second_transitions() -> None:
    edl, expected_shots = build_approved_edl()
    transition = next(
        item
        for item in edl["programme_segments"]
        if item["kind"] == "transition"
    )
    transition["duration_seconds"] = 9.0
    with pytest.raises(ProductionError, match="10 seconds"):
        validate_programme_timing(edl, expected_shots)
