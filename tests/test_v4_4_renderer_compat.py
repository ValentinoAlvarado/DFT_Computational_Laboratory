from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType

import numpy as np
import pytest

manim = pytest.importorskip(
    "manim",
    reason="Manim renderer compatibility requires the optional cinema extra",
)
Axes = manim.Axes
tempconfig = manim.tempconfig
get_vectorized_mobject_class = importlib.import_module(
    "manim.mobject.utils"
).get_vectorized_mobject_class

SCENE_SOURCE = (
    Path(__file__).resolve().parents[1]
    / "production"
    / "manim"
    / "scenes"
    / "v4_4_critical_scenes.py"
)


def _load_scene_module() -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        "v4_4_critical_scenes_renderer_test",
        SCENE_SOURCE,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load Manim scene module from {SCENE_SOURCE}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_SCENE_MODULE = _load_scene_module()
_curve = _SCENE_MODULE._curve
_nautilus_curve = _SCENE_MODULE._nautilus_curve


@pytest.mark.parametrize("renderer", ["cairo", "opengl"])
def test_custom_curve_helpers_follow_active_renderer(renderer: str) -> None:
    with tempconfig({"renderer": renderer}):
        expected_type = get_vectorized_mobject_class()
        axes = Axes(
            x_range=[0, 1, 1],
            y_range=[0, 1, 1],
            x_length=2,
            y_length=2,
            tips=False,
        )

        curve = _curve(
            axes,
            np.array([0.0, 0.5, 1.0]),
            np.array([0.0, 1.0, 0.0]),
            color="#FFFFFF",
        )
        contour = _nautilus_curve(
            np.array(
                [
                    [0.0, 0.0],
                    [1.0, 0.0],
                    [1.0, 1.0],
                    [0.0, 1.0],
                ],
                dtype=float,
            )
        )

        assert isinstance(curve, expected_type)
        assert isinstance(contour, expected_type)
