from __future__ import annotations

import json
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[1]
TIMELINE_PATH = REPO_ROOT / "production" / "manifests" / "timeline_v4_4_draft.json"


@pytest.fixture(scope="module")
def timeline() -> dict:
    return json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))


def test_timeline_contains_all_52_unique_v44_shots(timeline: dict) -> None:
    shots = timeline["shots"]
    shot_ids = [shot["shot_id"] for shot in shots]
    assert len(shots) == 52
    assert len(set(shot_ids)) == 52
    assert shot_ids[0] == "M1.1"
    assert shot_ids[-1] == "M12.3"


def test_per_shot_narration_uses_the_declared_140_wpm_rate(timeline: dict) -> None:
    rate = timeline["timing_policy"]["speech_rate_wpm"]
    for shot in timeline["shots"]:
        expected = shot["narration_words_from_dossier"] * 60.0 / rate
        assert shot["narration_duration_estimate_s"] == pytest.approx(expected, abs=0.001)


def test_extracted_word_count_discrepancy_is_preserved(timeline: dict) -> None:
    policy = timeline["timing_policy"]
    assert policy["official_script_words"] == 6384
    assert policy["extracted_per_shot_words"] == 6414
    assert policy["discrepancy_words"] == 30
    assert policy["per_shot_estimates_are_not_recorded_audio"] is True


def test_scene_transitions_have_10_seconds_for_all_12_scenes(timeline: dict) -> None:
    shots = timeline["shots"]
    transition_shots = [
        shot for shot in shots if shot["scene_transition_after_s"] > 0
    ]
    assert len(transition_shots) == 12
    assert {shot["scene_id"] for shot in transition_shots} == {
        shot["scene_id"] for shot in shots
    }
    assert sum(shot["scene_transition_after_s"] for shot in shots) == 120


def test_active_demo_budget_remains_unallocated(timeline: dict) -> None:
    assert timeline["global_budgets"]["active_demonstrations_s"] == 240
    assert timeline["global_budgets"]["active_demonstrations_allocation_status"] == (
        "UNALLOCATED_BY_SHOT"
    )
    assert all(shot["active_demo_allocation_s"] is None for shot in timeline["shots"])


def test_draft_runtime_exposes_the_12_857_second_variance(timeline: dict) -> None:
    totals = timeline["totals"]
    calculated = (
        totals["planned_speech_s"]
        + totals["transition_s"]
        + totals["active_demo_budget_s"]
    )
    assert totals["draft_timeline_s"] == pytest.approx(calculated, abs=0.001)
    assert totals["official_target_s"] == 3096
    assert totals["draft_minus_official_s"] == pytest.approx(12.857, abs=0.001)
    assert totals["actual_audio_duration_s"] is None
    assert totals["final_render_duration_s"] is None
