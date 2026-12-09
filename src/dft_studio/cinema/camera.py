"""CUDA-backed deterministic camera paths sampled on the absolute film timeline."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy


@dataclass(frozen=True, slots=True)
class CameraKeyframe:
    """One camera pose at an absolute time in seconds."""

    time_seconds: float
    position: tuple[float, float, float]
    target: tuple[float, float, float]
    field_of_view_degrees: float = 35.0

    def __post_init__(self) -> None:
        if not math.isfinite(self.time_seconds) or self.time_seconds < 0:
            raise ValueError("Camera keyframe time must be finite and non-negative.")
        if not math.isfinite(self.field_of_view_degrees) or not (
            1.0 <= self.field_of_view_degrees <= 170.0
        ):
            raise ValueError("Camera field of view must lie in [1, 170] degrees.")


class KeyframedCameraRig:
    """Interpolate camera poses continuously without depending on a render engine.

    Timeline interval selection is scalar control flow; pose interpolation runs
    through PyTorch on the configured accelerator.
    """

    def __init__(self, keyframes: tuple[CameraKeyframe, ...]) -> None:
        if len(keyframes) < 2:
            raise ValueError("At least two camera keyframes are required.")
        if any(
            right.time_seconds <= left.time_seconds
            for left, right in zip(keyframes, keyframes[1:], strict=False)
        ):
            raise ValueError("Camera keyframe times must be strictly increasing.")
        self._keyframes = keyframes

    @property
    def keyframes(self) -> tuple[CameraKeyframe, ...]:
        return self._keyframes

    def sample(self, time_seconds: float) -> dict[str, object]:
        """Sample position, target and field of view at absolute timeline time."""
        if not math.isfinite(time_seconds):
            raise ValueError("Camera sample time must be finite.")
        if time_seconds < self._keyframes[0].time_seconds:
            raise ValueError("Camera sample precedes the first keyframe.")
        if time_seconds > self._keyframes[-1].time_seconds:
            raise ValueError("Camera sample exceeds the last keyframe.")

        torch = get_torch()
        device = get_device()
        times = torch.tensor(
            [key.time_seconds for key in self._keyframes],
            dtype=torch.float64,
            device=device,
        )
        query = torch.tensor(time_seconds, dtype=torch.float64, device=device)
        right_index = int(torch.searchsorted(times, query, right=True).item())
        if right_index == 0:
            left = right = self._keyframes[0]
            progress = torch.zeros((), dtype=torch.float64, device=device)
        elif right_index >= len(self._keyframes):
            left = right = self._keyframes[-1]
            progress = torch.zeros((), dtype=torch.float64, device=device)
        else:
            left = self._keyframes[right_index - 1]
            right = self._keyframes[right_index]
            progress = (query - times[right_index - 1]) / (
                times[right_index] - times[right_index - 1]
            )

        eased = progress.square() * (3.0 - 2.0 * progress)
        position = _lerp_tuple(left.position, right.position, eased)
        target = _lerp_tuple(left.target, right.target, eased)
        left_fov = torch.tensor(
            left.field_of_view_degrees,
            dtype=torch.float64,
            device=device,
        )
        right_fov = torch.tensor(
            right.field_of_view_degrees,
            dtype=torch.float64,
            device=device,
        )
        fov = left_fov + (right_fov - left_fov) * eased

        return {
            "time_seconds": float(time_seconds),
            "position": position,
            "target": target,
            "field_of_view_degrees": float(fov.item()),
        }


def _lerp_tuple(
    start: tuple[float, ...],
    end: tuple[float, ...],
    alpha,
) -> tuple[float, ...]:
    if len(start) != len(end):
        raise ValueError("Camera vectors must have matching dimensions.")
    torch = get_torch()
    device = get_device()
    start_t = torch.tensor(start, dtype=torch.float64, device=device)
    end_t = torch.tensor(end, dtype=torch.float64, device=device)
    alpha_t = torch.as_tensor(alpha, dtype=torch.float64, device=device)
    result = start_t + (end_t - start_t) * alpha_t
    return tuple(float(value) for value in to_numpy(result).tolist())
