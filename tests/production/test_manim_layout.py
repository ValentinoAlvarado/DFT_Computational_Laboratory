from __future__ import annotations

from dataclasses import dataclass

import pytest

from production.manim.layout import fit_to_safe_region


@dataclass
class FakeMobject:
    width: float
    height: float
    center: tuple[float, float, float] = (0.0, 0.0, 0.0)

    def scale(self, factor: float) -> FakeMobject:
        self.width *= factor
        self.height *= factor
        return self

    def move_to(self, point) -> FakeMobject:
        self.center = tuple(float(value) for value in point)
        return self


def test_geometry_is_fitted_inside_reserved_region_without_enlargement() -> None:
    art = FakeMobject(width=20.0, height=10.0)
    fit = fit_to_safe_region(
        art,
        frame_width=14.222,
        frame_height=8.0,
        top_reserved=1.2,
        bottom_reserved=1.8,
        side_margin=0.9,
    )
    assert fit.scale < 1.0
    assert art.width <= fit.available_width + 1e-9
    assert art.height <= fit.available_height + 1e-9
    assert art.center == pytest.approx((0.0, 0.3, 0.0))


def test_small_geometry_is_not_arbitrarily_enlarged() -> None:
    art = FakeMobject(width=2.0, height=1.0)
    fit = fit_to_safe_region(
        art,
        frame_width=14.222,
        frame_height=8.0,
        top_reserved=1.0,
        bottom_reserved=1.0,
        side_margin=1.0,
    )
    assert fit.scale == 1.0
    assert art.width == 2.0
    assert art.height == 1.0


def test_optional_enlargement_is_bounded_by_safe_region() -> None:
    art = FakeMobject(width=2.0, height=1.0)
    fit = fit_to_safe_region(
        art,
        frame_width=10.0,
        frame_height=6.0,
        top_reserved=1.0,
        bottom_reserved=1.0,
        side_margin=1.0,
        allow_enlarge=True,
    )
    assert fit.scale == 4.0
    assert art.width == 8.0
    assert art.height == 4.0


def test_layout_rejects_invalid_dimensions_and_empty_safe_region() -> None:
    with pytest.raises(ValueError, match="non-zero"):
        fit_to_safe_region(
            FakeMobject(0.0, 1.0),
            frame_width=10,
            frame_height=6,
            top_reserved=1,
            bottom_reserved=1,
            side_margin=1,
        )
    with pytest.raises(ValueError, match="no usable"):
        fit_to_safe_region(
            FakeMobject(1.0, 1.0),
            frame_width=2,
            frame_height=2,
            top_reserved=1,
            bottom_reserved=1,
            side_margin=1,
        )
