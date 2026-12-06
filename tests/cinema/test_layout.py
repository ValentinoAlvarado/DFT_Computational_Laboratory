import pytest

from dft_studio.cinema.layout import CollisionEngine, LayoutCollisionError, Placement
from dft_studio.cinema.models import Rect


def test_layout_selects_first_non_colliding_candidate() -> None:
    engine = CollisionEngine(minimum_gap_px=10)
    obstacle = Rect(500, 100, 300, 220)
    candidates = [
        Placement("equation", Rect(520, 120, 180, 60)),
        Placement("equation", Rect(80, 120, 300, 80)),
    ]

    result = engine.place("equation", candidates, [obstacle])

    assert result.bounds == candidates[1].bounds


def test_layout_fails_loudly_when_every_position_collides() -> None:
    engine = CollisionEngine()
    obstacle = Rect(0, 0, 500, 400)
    candidates = [Placement("equation", Rect(30, 30, 100, 50))]

    with pytest.raises(LayoutCollisionError):
        engine.place("equation", candidates, [obstacle])


def test_frame_validation_reports_formula_over_geometry_collision() -> None:
    engine = CollisionEngine()
    formula = Placement("equation", Rect(100, 100, 250, 60))
    geometry = Rect(300, 120, 100, 100)

    errors = engine.validate_frame([formula], [geometry])

    assert errors == ("equation collides with protected geometry.",)
