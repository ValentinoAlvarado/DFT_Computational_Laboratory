from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VALIDATOR = ROOT / "production" / "manim" / "validate_v4_production_manifest.py"


def _load_validator():
    spec = importlib.util.spec_from_file_location("validate_v4_production_manifest", VALIDATOR)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load validator: {VALIDATOR}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_v4_manifest_has_52_unique_plans_and_expected_act_counts() -> None:
    report = _load_validator().validate_manifest()
    assert report["status"] == "PASS"
    assert report["plans"] == 52
    assert report["acts"] == {1: 9, 2: 7, 3: 9, 4: 8, 5: 16, 6: 3}
    assert report["scenes"] == 12


def test_v4_narration_count_and_runtime_arithmetic_are_reproducible() -> None:
    report = _load_validator().validate_manifest()
    assert report["narration_words"] == 5915
    assert report["voice_only_seconds"] == {130: 2730, 140: 2535, 145: 2448, 150: 2366}
    assert report["total_seconds_including_declared_six_minutes"] == {
        130: 3090,
        140: 2895,
        145: 2808,
        150: 2726,
    }


def test_nautilus_is_only_a_four_shot_epicycle_example() -> None:
    report = _load_validator().validate_manifest()
    assert report["nautilus_role"] == "illustrative_epicycle_example_only"
    assert report["nautilus_plan_ids"] == ["M7.1", "M7.2", "M7.3", "M7.4"]


def test_per_shot_timecodes_and_demo_allocations_are_not_invented() -> None:
    report = _load_validator().validate_manifest()
    assert report["timecodes_locked"] is False
    assert report["rendered"] is False
    assert report["scientific_approval"] == "PENDING"
