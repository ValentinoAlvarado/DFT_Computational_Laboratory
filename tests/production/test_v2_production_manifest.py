from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VALIDATOR = ROOT / "production" / "manim" / "validate_v2_production_manifest.py"


def _load_validator():
    spec = importlib.util.spec_from_file_location("validate_v2_production_manifest", VALIDATOR)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load validator: {VALIDATOR}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_v2_manifest_has_49_unique_plans_and_all_production_fields() -> None:
    report = _load_validator().validate_manifest()
    assert report["status"] == "PASS"
    assert report["plans"] == 49
    assert report["acts"] == {1: 9, 2: 10, 3: 10, 4: 4, 5: 13, 6: 3}
    assert report["scenes"] == 12


def test_duration_discrepancy_remains_explicit() -> None:
    report = _load_validator().validate_manifest()
    assert report["per_shot_duration_seconds"] == 1818
    assert report["declared_act_subtotal_seconds"] == 1793
    assert report["duration_discrepancy_seconds"] == 25
    assert report["rendered"] is False


def test_nautilus_is_only_an_illustrative_epicycle_case_study() -> None:
    report = _load_validator().validate_manifest()
    assert report["nautilus_role"] == "illustrative_case_study"
    assert len(report["nautilus_plan_ids"]) == 10
    assert report["nautilus_plan_ids"][0] == "7.1"
    assert report["nautilus_plan_ids"][-1] == "7.6"


def test_nautilus_case_study_is_not_the_narrative_protagonist() -> None:
    report = _load_validator().validate_manifest()
    assert report["act_three_title"] == (
        "Aplicación geométrica: un contorno cerrado como ejemplo de epiciclos"
    )
