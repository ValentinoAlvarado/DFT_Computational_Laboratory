"""Adaptive sampling for screen-space accurate parametric curves."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]
ComplexArray = NDArray[np.complex128]


def adaptive_sample_parametric(
    curve: Callable[[float], complex],
    *,
    start: float = 0.0,
    end: float = 1.0,
    pixels_per_unit: float = 135.0,
    tolerance_px: float = 0.30,
    max_segment_px: float = 7.0,
    max_depth: int = 20,
) -> tuple[FloatArray, ComplexArray]:
    """Sample a complex curve until chord error and screen-space segment length pass.

    The returned samples are connected as short segments by the renderer.
    No spline is fitted, so the mathematical curve is not replaced by an
    interpolating geometry.
    """
    scalars = (start, end, pixels_per_unit, tolerance_px, max_segment_px)
    if not all(np.isfinite(value) for value in scalars):
        raise ValueError("Sampling parameters must be finite.")
    if end <= start:
        raise ValueError("end must be greater than start.")
    if pixels_per_unit <= 0 or tolerance_px <= 0 or max_segment_px <= 0:
        raise ValueError("Pixel scale, tolerance and maximum segment must be positive.")
    if isinstance(max_depth, bool) or not isinstance(max_depth, int) or max_depth < 1:
        raise ValueError("max_depth must be a positive integer.")

    def evaluate(parameter: float) -> complex:
        value = complex(curve(float(parameter)))
        if not np.isfinite(value.real) or not np.isfinite(value.imag):
            raise ValueError(f"Curve returned a non-finite value at t={parameter}.")
        return value

    first_value = evaluate(start)
    last_value = evaluate(end)
    parameters: list[float] = [float(start)]
    values: list[complex] = [first_value]

    def refine(a: float, za: complex, b: float, zb: complex, depth: int) -> None:
        midpoint = 0.5 * (a + b)
        zm = evaluate(midpoint)
        chord_midpoint = 0.5 * (za + zb)
        sagitta_px = abs(zm - chord_midpoint) * pixels_per_unit
        chord_px = abs(zb - za) * pixels_per_unit

        if sagitta_px <= tolerance_px and chord_px <= max_segment_px:
            parameters.append(float(b))
            values.append(zb)
            return

        if depth >= max_depth:
            raise RuntimeError(
                "Adaptive curve sampling did not converge within max_depth; "
                f"interval=({a}, {b}), sagitta={sagitta_px:.4g}px, "
                f"chord={chord_px:.4g}px."
            )

        refine(a, za, midpoint, zm, depth + 1)
        refine(midpoint, zm, b, zb, depth + 1)

    refine(float(start), first_value, float(end), last_value, 0)
    return (
        np.asarray(parameters, dtype=np.float64),
        np.asarray(values, dtype=np.complex128),
    )
