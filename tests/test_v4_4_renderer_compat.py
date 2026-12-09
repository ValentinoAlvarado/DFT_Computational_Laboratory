from __future__ import annotations

import numpy as np
import pytest
from manim import Axes, tempconfig
from manim.mobject.utils import get_vectorized_mobject_class

from production.manim.scenes.v4_4_critical_scenes import _curve, _nautilus_curve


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
