from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "production" / "manifests" / "interlude_manifest_v4_4.json"
SCENE_SOURCE = ROOT / "production" / "manim" / "scenes" / "v4_4_feature_interludes.py"


def test_interlude_manifest_has_five_demos_and_twelve_bridges() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assets = manifest["assets"]
    demos = [asset for asset in assets if asset["kind"] == "demonstration"]
    transitions = [asset for asset in assets if asset["kind"] == "transition"]

    assert len(demos) == 5
    assert len(transitions) == 12
    assert sum(asset["duration_seconds"] for asset in demos) == 240
    assert sum(asset["duration_seconds"] for asset in transitions) == 120
    assert len({asset["segment_id"] for asset in assets}) == 17


def test_every_interlude_manifest_class_exists_in_manim_source() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    source = SCENE_SOURCE.read_text(encoding="utf-8")

    for asset in manifest["assets"]:
        assert f"class {asset['class_name']}(" in source


def test_interlude_durations_are_explicit_production_design_values() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert manifest["demonstration_allocation"]["status"] == "PROVISIONAL_DESIGN"
    assert manifest["transition_allocation"]["status"] == (
        "SOURCE_AGGREGATE_BUDGET_WITH_DESIGNED_ASSETS"
    )
