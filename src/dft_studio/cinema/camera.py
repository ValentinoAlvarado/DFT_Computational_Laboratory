"""Deterministic camera paths sampled on the absolute film timeline."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True, slots=True)
class CameraKeyframe:
    """One camera pose at an absolute time in seconds."""

    time_seconds: float
    position: tuple[float, float, float]
    target: tuple[float, float, float]
    field_of_view_degrees: float = 35.0

    def __post_init__(self) -> None:
        if self.time_seconds < 0:
            raise ValueError("Camera keyframe time must be non-negative.")
        if not 1.0 <= self.field_of_view_degrees <= 170.0:
            raise ValueError("Camera field of view must lie in [1, 170] degrees.")


class KeyframedCameraRig:
    """Interpolate camera poses continuously without depending on a render engine.

    Render backends convert the sampled world-space pose into their native camera
    representation. Cubic smoothstep interpolation provides zero velocity at
    keyframe boundaries; dense render QA remains responsible for checking the
    perceived camera trajectory between keys.
    """

    def __init__(self, keyframes: tuple[CameraKeyframe, ...]) -> None:
        if len(keyframes) < 2:
            raise ValueError("At least two camera keyframes are required.")
        if any(
            right.time_seconds <= left.time_seconds
            for left, right in zip(keyframes, keyframes[1:])
        ):
            raise ValueError("Camera keyframe times must be strictly increasing.")
        self._keyframes = keyframes

    @property
    def keyframes(self) -> tuple[CameraKeyframe, ...]:
        return self._keyframes

    def sample(self, time_seconds: float) -> dict[str, object]:
        """Sample position, target and field of view at absolute timeline time."""
        if time_seconds < self._keyframes[0].time_seconds:
            raise ValueError("Camera sample precedes the first keyframe.")
        if time_seconds > self._keyframes[-1].time_seconds:
            raise ValueError("Camera sample exceeds the last keyframe.")

        times = [key.time_seconds for key in self._keyframes]
        right_index = int(np.searchsorted(times, time_seconds, side="right"))
        if right_index == 0:
            left = right = self._keyframes[0]
            progress = 0.0
        elif right_index >= len(self._keyframes):
            left = right = self._keyframes[-1]
            progress = 0.0
        else:
            left = self._keyframes[right_index - 1]
            right = self._keyframes[right_index]
            duration = right.time_seconds - left.time_seconds
            progress = (time_seconds - left.time_seconds) / duration

        eased = progress * progress * (3.0 - 2.0 * progress)
        position = _lerp_tuple(left.position, right.position, eased)
        target = _lerp_tuple(left.target, right.target, eased)
        fov = left.field_of_view_degrees + (
            right.field_of_view_degrees - left.field_of_view_degrees
        ) * eased

        return {
            "time_seconds": float(time_seconds),
            "position": position,
            "target": target,
            "field_of_view_degrees": float(fov),
        }


def _lerp_tuple(
    start: tuple[float, ...],
    end: tuple[float, ...],
    alpha: float,
) -> tuple[float, ...]:
    if len(start) != len(end):
        raise ValueError("Camera vectors must have matching dimensions.")
    return tuple(float(a + (b - a) * alpha) for a, b in zip(start, end, strict=True))
