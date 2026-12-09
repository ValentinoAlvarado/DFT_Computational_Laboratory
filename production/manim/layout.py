"""Geometry-derived fitting of Manim objects into reserved frame regions."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

import numpy as np
from numpy.typing import NDArray


class ScalableMobject(Protocol):
    width: float
    height: float

    def scale(self, factor: float) -> ScalableMobject: ...

    def move_to(self, point: NDArray[np.float64]) -> ScalableMobject: ...


@dataclass(frozen=True, slots=True)
class LayoutFit:
    scale: float
    center: tuple[float, float, float]
    available_width: float
    available_height: float


def fit_to_safe_region(
    mobject: ScalableMobject,
    *,
    frame_width: float,
    frame_height: float,
    top_reserved: float,
    bottom_reserved: float,
    side_margin: float,
    allow_enlarge: bool = False,
) -> LayoutFit:
    """Fit and center geometry inside a frame region using its actual bounds.

    Reserved margins are measured inward from the corresponding frame edges.
    The transform is computed from the object's bounding box; no per-shot
    offsets, hand-tuned scales, or camera-direction displacement are used.
    """
    values = (frame_width, frame_height, top_reserved, bottom_reserved, side_margin)
    if not np.isfinite(values).all():
        raise ValueError("Frame dimensions and margins must be finite.")
    if frame_width <= 0 or frame_height <= 0:
        raise ValueError("Frame dimensions must be positive.")
    if min(top_reserved, bottom_reserved, side_margin) < 0:
        raise ValueError("Reserved margins cannot be negative.")

    available_width = frame_width - 2.0 * side_margin
    available_height = frame_height - top_reserved - bottom_reserved
    if available_width <= 0 or available_height <= 0:
        raise ValueError("Reserved margins leave no usable frame region.")
    object_width = float(mobject.width)
    object_height = float(mobject.height)
    if not np.isfinite([object_width, object_height]).all() or min(
        object_width, object_height
    ) <= 0:
        raise ValueError("Mobject must have finite, non-zero width and height.")

    scale = min(available_width / object_width, available_height / object_height)
    if not allow_enlarge:
        scale = min(1.0, scale)
    center_y = (bottom_reserved - top_reserved) / 2.0
    center = (0.0, float(center_y), 0.0)
    mobject.scale(float(scale))
    mobject.move_to(np.asarray(center, dtype=np.float64))
    return LayoutFit(
        scale=float(scale),
        center=center,
        available_width=float(available_width),
        available_height=float(available_height),
    )
