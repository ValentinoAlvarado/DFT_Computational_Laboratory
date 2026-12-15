from __future__ import annotations

import ast
from pathlib import Path


SCENE_FILE = (
    Path(__file__).resolve().parents[1] / "production/manim/v5/scene_06_qft_stokes_bearings.py"
)
EXPECTED = {
    "_shot_e6_1_concordia_unbalanced_fft": 34,
    "_shot_e6_2_quaternion_qft_symmetry_3d": 38,
    "_shot_e6_3_stokes_poincare_sphere_3d": 38,
    "_shot_e6_4_bearing_welch_lda_results": 44,
    "_shot_e6_5_arc2_close_to_slepian": 51,
}


def _duration(node: ast.AST, target: float) -> float:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)
    if isinstance(node, ast.Name) and node.id == "duration":
        return target
    if isinstance(node, ast.BinOp):
        left, right = _duration(node.left, target), _duration(node.right, target)
        if isinstance(node.op, ast.Add):
            return left + right
        if isinstance(node.op, ast.Sub):
            return left - right
        if isinstance(node.op, ast.Mult):
            return left * right
        if isinstance(node.op, ast.Div):
            return left / right
    raise AssertionError(ast.dump(node))


def test_native_threedscene_and_exact_timing_contract() -> None:
    module = ast.parse(SCENE_FILE.read_text(encoding="utf-8"))
    scene = next(
        node
        for node in module.body
        if isinstance(node, ast.ClassDef) and node.name == "Scene06QFTStokesBearings"
    )
    assert any(isinstance(base, ast.Name) and base.id == "ThreeDScene" for base in scene.bases)
    methods = {node.name: node for node in scene.body if isinstance(node, ast.FunctionDef)}
    for name, seconds in EXPECTED.items():
        total = 0.0
        for node in ast.walk(methods[name]):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
                continue
            if not isinstance(node.func.value, ast.Name) or node.func.value.id != "self":
                continue
            if node.func.attr == "play":
                runtime = next((kw.value for kw in node.keywords if kw.arg == "run_time"), None)
                assert runtime is not None
                total += _duration(runtime, float(seconds))
            elif node.func.attr == "wait":
                total += _duration(node.args[0], float(seconds))
        assert total == seconds
    assert sum(EXPECTED.values()) == 205
    assert sum(EXPECTED.values()) * 60 == 12_300


def test_scene_configures_full_hd_sixty_fps() -> None:
    source = SCENE_FILE.read_text(encoding="utf-8")
    assert "config.pixel_width = 1920" in source
    assert "config.pixel_height = 1080" in source
    assert "config.frame_rate = 60" in source
