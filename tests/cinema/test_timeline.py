import pytest

from dft_studio.cinema.models import ShotSpec, TimeRange
from dft_studio.cinema.timeline import CinematicTimeline, TimelineValidationError


def make_shot(shot_id: str, start: float, end: float, fps: int = 24) -> ShotSpec:
    return ShotSpec(
        shot_id=shot_id,
        title=shot_id,
        duration_seconds=end - start,
        fps=fps,
        resolution=(1920, 1080),
        time_range=TimeRange(start, end),
    )


def test_timeline_locates_shots_on_absolute_time() -> None:
    first = make_shot("I/1.1", 0.0, 35.0)
    second = make_shot("I/1.2", 35.0, 65.0)
    timeline = CinematicTimeline((first, second))

    position = timeline.locate(36.5)

    assert timeline.duration_seconds == 65.0
    assert timeline.frame_count == 1560
    assert position is not None
    assert position.shot.shot_id == "I/1.2"
    assert position.local_time_seconds == 1.5
    assert position.local_frame_index == 36
    assert timeline.locate(65.0) is None


def test_timeline_rejects_gaps_and_overlaps() -> None:
    first = make_shot("I/1.1", 0.0, 35.0)
    gap = make_shot("I/1.2", 36.0, 65.0)
    overlap = make_shot("I/1.2", 34.0, 65.0)

    with pytest.raises(TimelineValidationError, match="Gap"):
        CinematicTimeline((first, gap))
    with pytest.raises(TimelineValidationError, match="overlaps"):
        CinematicTimeline((first, overlap))


def test_timeline_rejects_mixed_frame_rates() -> None:
    first = make_shot("I/1.1", 0.0, 35.0, 24)
    second = make_shot("I/1.2", 35.0, 65.0, 60)

    with pytest.raises(TimelineValidationError, match="share FPS"):
        CinematicTimeline((first, second))
