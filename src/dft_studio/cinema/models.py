"""Typed domain models shared by the cinematic production engine."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class TimeRange:
    """Half-open time interval measured in seconds."""

    start_seconds: float
    end_seconds: float

    def __post_init__(self) -> None:
        if self.start_seconds < 0:
            raise ValueError("start_seconds must be non-negative.")
        if self.end_seconds <= self.start_seconds:
            raise ValueError("end_seconds must be greater than start_seconds.")

    @property
    def duration_seconds(self) -> float:
        return self.end_seconds - self.start_seconds

    def contains(self, time_seconds: float) -> bool:
        return self.start_seconds <= time_seconds < self.end_seconds


@dataclass(frozen=True, slots=True)
class Rect:
    """Axis-aligned rectangle in output-pixel coordinates."""

    x: float
    y: float
    width: float
    height: float

    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("Rectangle width and height must be positive.")

    @property
    def right(self) -> float:
        return self.x + self.width

    @property
    def bottom(self) -> float:
        return self.y + self.height

    def intersects(self, other: Rect, gap: float = 0.0) -> bool:
        """Return whether two rectangles overlap, including the requested gap."""
        if gap < 0:
            raise ValueError("gap must be non-negative.")
        return not (
            self.right + gap <= other.x
            or other.right + gap <= self.x
            or self.bottom + gap <= other.y
            or other.bottom + gap <= self.y
        )


@dataclass(frozen=True, slots=True)
class ShotSpec:
    """Immutable specification for one rendered shot."""

    shot_id: str
    title: str
    duration_seconds: float
    fps: int
    resolution: tuple[int, int]
    time_range: TimeRange
    source_refs: tuple[str, ...] = ()
    evidence_class: str = "model"

    def __post_init__(self) -> None:
        if not self.shot_id.strip():
            raise ValueError("shot_id cannot be empty.")
        if not self.title.strip():
            raise ValueError("title cannot be empty.")
        if self.duration_seconds <= 0:
            raise ValueError("duration_seconds must be positive.")
        if self.fps <= 0:
            raise ValueError("fps must be positive.")
        if min(self.resolution) <= 0:
            raise ValueError("resolution dimensions must be positive.")
        if abs(self.time_range.duration_seconds - self.duration_seconds) > 1e-6:
            raise ValueError("time_range duration must match duration_seconds.")

    @property
    def frame_count(self) -> int:
        return round(self.duration_seconds * self.fps)


@dataclass(frozen=True, slots=True)
class FrameContext:
    """Immutable context supplied to every layer for one output frame."""

    frame_index: int
    time_seconds: float
    fps: int
    resolution: tuple[int, int]
    camera_state: Mapping[str, object] = field(default_factory=dict)
    random_seed: int = 0

    def __post_init__(self) -> None:
        if self.frame_index < 0:
            raise ValueError("frame_index must be non-negative.")
        if self.time_seconds < 0:
            raise ValueError("time_seconds must be non-negative.")
        if self.fps <= 0:
            raise ValueError("fps must be positive.")
        if min(self.resolution) <= 0:
            raise ValueError("resolution dimensions must be positive.")
