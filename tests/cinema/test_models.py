import pytest

from dft_studio.cinema.models import FrameContext, Rect, ShotSpec, TimeRange


def test_shot_spec_calculates_exact_frame_count() -> None:
    shot = ShotSpec(
        shot_id="I/1.2",
        title="Conjugate phasors",
        duration_seconds=30.0,
        fps=24,
        resolution=(1920, 1080),
        time_range=TimeRange(35.0, 65.0),
        source_refs=("script:p5",),
        evidence_class="demonstration",
    )

    assert shot.frame_count == 720


def test_time_range_is_half_open() -> None:
    interval = TimeRange(10.0, 20.0)

    assert interval.contains(10.0)
    assert interval.contains(19.999)
    assert not interval.contains(20.0)


def test_rect_intersection_supports_collision_gap() -> None:
    left = Rect(0, 0, 100, 100)
    right = Rect(108, 20, 40, 40)

    assert not left.intersects(right)
    assert left.intersects(right, gap=9)


def test_invalid_shot_duration_is_rejected() -> None:
    with pytest.raises(ValueError):
        ShotSpec("I/1.2", "Bad", 0, 24, (1920, 1080), TimeRange(0, 1))


def test_frame_context_requires_valid_resolution() -> None:
    with pytest.raises(ValueError):
        FrameContext(0, 0.0, 24, (0, 1080))
