"""Coordinate transforms for complex-valued curves and vectors."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

Point3D = NDArray[np.float64]


def complex_to_point(
    value: complex,
    *,
    scale: float = 1.0,
    center: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> Point3D:
    """Map a complex number to the xy-plane in Manim scene coordinates."""
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError("scale must be a positive finite number.")
    origin = np.asarray(center, dtype=np.float64)
    if origin.shape != (3,):
        raise ValueError("center must contain exactly three coordinates.")
    return origin + np.array([value.real * scale, value.imag * scale, 0.0])


def complex_curve_points(
    values: NDArray[np.complexfloating],
    *,
    scale: float = 1.0,
    center: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> list[Point3D]:
    """Map sampled complex values to Manim points."""
    data = np.asarray(values, dtype=np.complex128)
    if data.ndim != 1 or data.size < 2:
        raise ValueError("values must be a one-dimensional array of at least 2 points.")
    return [complex_to_point(value, scale=scale, center=center) for value in data]
