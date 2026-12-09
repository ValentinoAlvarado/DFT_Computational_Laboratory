from __future__ import annotations

import numpy as np
import pytest

from production.manim.scenes.outside_in_eversion import _guide_base_curve


def test_guide_base_curve_is_embedded_in_three_dimensions() -> None:
    parameter = np.asarray([0.0, 0.5, 1.0])

    points = _guide_base_curve(parameter)

    assert points.shape == (3, 3)
    np.testing.assert_allclose(points[:, 0], [-2.5, 0.0, 2.5])
    np.testing.assert_allclose(points[:, 1:], 0.0)


def test_guide_base_curve_rejects_non_vector_parameter() -> None:
    with pytest.raises(ValueError, match="one-dimensional"):
        _guide_base_curve(np.zeros((2, 2)))
