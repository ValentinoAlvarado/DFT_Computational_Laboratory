from __future__ import annotations

import copy

import pytest

from dft_studio.production.v4_4_manifest import (
    load_manifest,
    timecode_seconds,
    validate_manifest,
)


def valid_manifest() -> dict:
    acts = [{"id": "ACT-1", "scene_ids": ["SC01"]}]
    scenes = [
        {
            "id": "SC01",
            "act_id": "ACT-1",
            "shots": [
                {
                    "id": "M1.1",
                    "title": "Shot",
                    "implementation_status": "prototype_implemented",
                    "prototype_class": "S1_computational_demonstration",
                    "render_status": "not_rendered",
                    "visual_review_status": "pending",
                    "manim_class": "M11HeatEquation",
                }
            ],
        }
    ]
    shots = [
        {
            "id": "M1.1",
            "scene_id": "SC01",
            "act_id": "ACT-1",
            "title": "Shot",
            "implementation_status": "prototype_implemented",
            "prototype_class": "S1_computational_demonstration",
            "render_status": "not_rendered",
            "visual_review_status": "pending",
            "manim_class": "M11HeatEquation",
        }
    ]
    return {
        "work": {
            "act_count": 1,
            "manim_class_count": 1,
            "implemented_prototype_count": 1,
            "not_implemented_count": 0,
            "rendered_count": 0,
            "scene_count": 1,
            "shot_count": 1,
            "dense_narration_words": 140,
            "demonstrations_seconds": 240,
            "transitions_seconds": 120,
            "target_duration_seconds": 420,
            "target_timecode": "07:00",
            "duration_by_speech_rate": {
                "140_wpm": {
                    "speech_seconds": 60,
                    "total_seconds": 420,
                    "timecode": "07:00",
                }
            },
        },
        "validation_policy": {
            "required_acts": 1,
            "required_scenes": 1,
            "required_shots": 1,
        },
        "acts": acts,
        "scenes": scenes,
        "shots": shots,
    }


def test_valid_manifest_passes() -> None:
    assert validate_manifest(valid_manifest()) == []


def test_wrong_counts_are_reported() -> None:
    data = valid_manifest()
    data["work"]["shot_count"] = 2
    assert any("shot_count" in item for item in validate_manifest(data))


def test_scene_shot_association_is_checked() -> None:
    data = valid_manifest()
    data["shots"][0]["scene_id"] = "SC99"
    assert any("association mismatch" in item for item in validate_manifest(data))


def test_aggregate_runtime_is_checked() -> None:
    data = valid_manifest()
    data["work"]["duration_by_speech_rate"]["140_wpm"]["timecode"] = "06:59"
    assert any("timecode" in item for item in validate_manifest(data))


def test_duplicate_shot_ids_are_rejected() -> None:
    data = valid_manifest()
    data["shots"].append(copy.deepcopy(data["shots"][0]))
    assert any("duplicate shot IDs" in item for item in validate_manifest(data))


def test_timecode_requires_valid_seconds() -> None:
    with pytest.raises(ValueError, match="seconds"):
        timecode_seconds("03:60")


def test_canonical_repository_manifest_passes() -> None:
    manifest = load_manifest()
    assert len(manifest["acts"]) == 6
    assert len(manifest["scenes"]) == 12
    assert len(manifest["shots"]) == 52
    assert manifest["work"]["implemented_prototype_count"] == 52
    assert manifest["work"]["not_implemented_count"] == 0
    assert validate_manifest(manifest) == []


def test_invalid_implementation_status_is_rejected() -> None:
    data = load_manifest()
    data["shots"][0]["prototype_class"] = "invented_reproduction"
    assert any("invalid prototype class" in error for error in validate_manifest(data))


def test_nested_and_flat_render_states_must_match() -> None:
    data = load_manifest()
    nested_shot = data["scenes"][0]["shots"][0]
    nested_shot["render_status"] = (
        "not_rendered" if nested_shot["render_status"] == "rendered" else "rendered"
    )
    assert any("render_status mismatch" in error for error in validate_manifest(data))


def test_canonical_manim_class_mapping_is_complete_and_unique() -> None:
    manifest = load_manifest()
    classes = [shot["manim_class"] for shot in manifest["shots"]]
    assert len(classes) == 52
    assert len(set(classes)) == 52
    assert manifest["work"]["manim_class_count"] == 52


def test_duplicate_manim_class_mapping_is_rejected() -> None:
    data = load_manifest()
    data["shots"][1]["manim_class"] = data["shots"][0]["manim_class"]
    assert any("Manim class names must be unique" in error for error in validate_manifest(data))
