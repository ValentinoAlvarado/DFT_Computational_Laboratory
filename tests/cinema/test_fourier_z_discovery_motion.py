from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCENE_PATH = ROOT / "production" / "manim" / "scenes" / "fourier_z_discovery.py"
EXPECTED_SCENES = {
    "S01NautilusContour",
    "S02GibbsProjection",
    "S03CauchyLaurentResidues",
    "S04SEMDrudeSpectralZones",
    "S05MobiusDPSS",
    "S06DFTButterflies",
    "S07ZPlaneMAF",
    "S08QuaternionStokes",
    "S09GraphHilbert",
    "S10PDEVonNeumann",
    "S11InverseKSpace",
    "S12OrbitalSynthesis",
}


def _scene_classes() -> dict[str, ast.ClassDef]:
    tree = ast.parse(SCENE_PATH.read_text(encoding="utf-8"))
    return {
        node.name: node
        for node in tree.body
        if isinstance(node, ast.ClassDef) and node.name in EXPECTED_SCENES
    }


def _is_self_method(call: ast.Call, method: str) -> bool:
    return (
        isinstance(call.func, ast.Attribute)
        and call.func.attr == method
        and isinstance(call.func.value, ast.Name)
        and call.func.value.id == "self"
    )


def test_all_twelve_discovery_scenes_are_present() -> None:
    assert set(_scene_classes()) == EXPECTED_SCENES


def test_no_discovery_scene_uses_a_long_static_pause() -> None:
    for name, scene in _scene_classes().items():
        for node in ast.walk(scene):
            if not isinstance(node, ast.Call) or not _is_self_method(node, "pause"):
                continue
            assert len(node.args) == 1, f"{name}: pause must have one duration argument"
            duration = node.args[0]
            assert isinstance(duration, ast.Constant) and isinstance(
                duration.value, (int, float)
            ), f"{name}: pause duration must remain statically auditable"
            assert duration.value <= 10.0, (
                f"{name}: {duration.value:.2f}s static pause; long screen time must "
                "be carried by an explicit scene animation."
            )


def test_each_scene_has_multiple_managed_animation_segments() -> None:
    for name, scene in _scene_classes().items():
        play_calls = [
            node
            for node in ast.walk(scene)
            if isinstance(node, ast.Call) and _is_self_method(node, "play")
        ]
        assert len(play_calls) >= 4, (
            f"{name}: expected multiple managed animation segments, got {len(play_calls)}"
        )
