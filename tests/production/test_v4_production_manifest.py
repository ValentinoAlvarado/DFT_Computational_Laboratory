from __future__ import annotations

import csv
import importlib.util
import json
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


def test_v4_3_manifest_has_52_unique_plans_and_expected_act_counts() -> None:
    report = _load_validator().validate_manifest()
    assert report["status"] == "PASS"
    assert report["plans"] == 52
    assert report["acts"] == {1: 9, 2: 7, 3: 9, 4: 8, 5: 16, 6: 3}
    assert report["scenes"] == 12


def test_v4_3_narration_count_and_runtime_arithmetic_are_reproducible() -> None:
    report = _load_validator().validate_manifest()
    assert report["narration_words"] == 6222
    assert report["voice_only_seconds"] == {130: 2872, 140: 2667, 145: 2575, 150: 2489}
    assert report["total_seconds_including_declared_six_minutes"] == {
        130: 3232,
        140: 3027,
        145: 2935,
        150: 2849,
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


def test_manifest_uses_v4_3_source_and_corrected_act_i_equations() -> None:
    manifest_path = ROOT / "production/manifests/dft_studio_v4_52shot.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["source_pdf"] == "DFT-STUDIO_Guion_Definitivo_v4_3.pdf"
    assert manifest["source_pdf_pages"] == 23
    m11 = next(plan for plan in manifest["plans"] if plan["shot_id"] == "M1.1")
    m14 = next(plan for plan in manifest["plans"] if plan["shot_id"] == "M1.4")
    assert "T₀ Σ |c_n|²" in m11["equations_and_reported_data"]
    assert "|Δ|/2" in m14["equations_and_reported_data"]


def test_v4_3_csv_and_json_manifests_are_row_aligned() -> None:
    json_path = ROOT / "production/manifests/dft_studio_v4_52shot.json"
    csv_path = ROOT / "production/manifests/dft_studio_v4_52shot.csv"
    manifest = json.loads(json_path.read_text(encoding="utf-8"))
    with csv_path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    assert len(rows) == 52
    assert [row["shot_id"] for row in rows] == [plan["shot_id"] for plan in manifest["plans"]]
    for row, plan in zip(rows, manifest["plans"], strict=True):
        assert row["narration"] == plan["narration"]
        assert (
            int(row["narration_words_whitespace_count"])
            == (plan["narration_words_whitespace_count"])
        )


def test_v4_3_marks_only_the_thirty_nine_registered_shots_as_source_implemented() -> None:
    report = _load_validator().validate_manifest()
    assert report["status"] == "PASS"
    manifest_path = ROOT / "production/manifests/dft_studio_v4_52shot.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    implemented = [
        plan["shot_id"]
        for plan in manifest["plans"]
        if "MANIM_SOURCE_IMPLEMENTED" in plan["production_status"]
    ]
    assert implemented == [
        "M1.1",
        "M1.2",
        "M1.3",
        "M1.4",
        "M2.1",
        "M2.2",
        "M2.3",
        "M2.4",
        "M2.5",
        "M5.1",
        "M5.2",
        "M5.3",
        "M6.1",
        "M6.2",
        "M6.3",
        "M6.4",
        "M6.5",
        "M6.6",
        "M8.3",
        "M8.4",
        "M9.1",
        "M9.2",
        "M9.3",
        "M9.4",
        "M9.5",
        "M9.6",
        "M10.1",
        "M10.2",
        "M10.3",
        "M10.4",
        "M10.5",
        "M10.6",
        "M11.1",
        "M11.2",
        "M11.3",
        "M11.4",
        "M12.1",
        "M12.2",
        "M12.3",
    ]
