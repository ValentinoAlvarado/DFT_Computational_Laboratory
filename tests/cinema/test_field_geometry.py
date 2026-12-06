import numpy as np
import pytest

from dft_studio.cinema.field_geometry import (
    DivergingFieldPalette,
    DivergingFieldScale,
    PerspectiveProjection,
)


def test_diverging_palette_has_neutral_zero_and_correct_sign_endpoints() -> None:
    palette = DivergingFieldPalette(DivergingFieldScale(minimum=-2, maximum=2))
    colors = palette.map(np.array([-2.0, 0.0, 2.0]))

    assert tuple(colors[1, :3]) == (26, 36, 49)
    assert tuple(colors[0, :3]) == (43, 147, 220)
    assert tuple(colors[2, :3]) == (255, 157, 61)
    assert np.all(colors[:, 3] == 255)


def test_diverging_palette_rejects_non_finite_data() -> None:
    with pytest.raises(ValueError, match="non-finite"):
        DivergingFieldPalette().map(np.array([0.0, np.nan]))


def test_perspective_projection_returns_shape_and_depth() -> None:
    camera = {"position": (0.0, -5.0, 2.0), "target": (0.0, 0.0, 0.0)}
    points = np.array([[[0.0, 0.0, 0.0], [1.0, 0.0, 0.0]]])
    projection = PerspectiveProjection((1288.0, 540.0), focal_length_px=1000)

    result = projection.project(points, camera)

    assert result.pixels.shape == (1, 2, 2)
    assert result.depth.shape == (1, 2)
    assert result.visible.all()
    assert result.pixels[0, 1, 0] > result.pixels[0, 0, 0]


def test_perspective_projection_rejects_malformed_points() -> None:
    projection = PerspectiveProjection((640.0, 360.0))
    with pytest.raises(ValueError, match="shape"):
        projection.project(np.zeros((4, 2)), {"position": (0, 0, 5), "target": (0, 0, 0)})
