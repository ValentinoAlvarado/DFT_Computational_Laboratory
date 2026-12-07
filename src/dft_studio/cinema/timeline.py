"""Validated, absolute-time shot timeline for continuous film production."""

from __future__ import annotations

from dataclasses import dataclass

from dft_studio.cinema.models import ShotSpec


class TimelineValidationError(ValueError):
    """Raised when shot ranges overlap, gap or use inconsistent frame rates."""


@dataclass(frozen=True, slots=True)
class TimelinePosition:
    shot: ShotSpec
    local_time_seconds: float
    local_frame_index: int


class CinematicTimeline:
    """Immutable sequence of shots with explicit no-overlap/continuity rules."""

    def __init__(
        self,
        shots: tuple[ShotSpec, ...],
        *,
        require_contiguous: bool = True,
    ) -> None:
        if not shots:
            raise TimelineValidationError("A production timeline needs at least one shot.")
        if len({shot.shot_id for shot in shots}) != len(shots):
            raise TimelineValidationError("Shot identifiers must be unique.")
        if len({shot.fps for shot in shots}) != 1:
            raise TimelineValidationError("All shots in one workprint timeline must share FPS.")

        for previous, current in zip(shots, shots[1:], strict=False):
            if current.time_range.start_seconds < previous.time_range.end_seconds:
                raise TimelineValidationError(
                    f"Shot {current.shot_id} overlaps {previous.shot_id}."
                )
            if (
                require_contiguous
                and current.time_range.start_seconds
                != previous.time_range.end_seconds
            ):
                raise TimelineValidationError(
                    f"Gap between {previous.shot_id} and {current.shot_id}."
                )
        self._shots = shots
        self._fps = shots[0].fps
        self._start = shots[0].time_range.start_seconds
        self._end = shots[-1].time_range.end_seconds

    @property
    def shots(self) -> tuple[ShotSpec, ...]:
        return self._shots

    @property
    def fps(self) -> int:
        return self._fps

    @property
    def duration_seconds(self) -> float:
        return self._end - self._start

    @property
    def frame_count(self) -> int:
        return round(self.duration_seconds * self._fps)

    def locate(self, absolute_time_seconds: float) -> TimelinePosition | None:
        """Locate a time using half-open shot intervals [start, end)."""
        if absolute_time_seconds < self._start or absolute_time_seconds >= self._end:
            return None
        for shot in self._shots:
            if shot.time_range.contains(absolute_time_seconds):
                local_time = absolute_time_seconds - shot.time_range.start_seconds
                return TimelinePosition(
                    shot=shot,
                    local_time_seconds=local_time,
                    local_frame_index=round(local_time * self._fps),
                )
        return None
