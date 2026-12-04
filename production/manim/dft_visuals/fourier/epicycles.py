"""Dynamic epicycle chains for complex Fourier series."""

from __future__ import annotations

from collections.abc import Mapping

import numpy as np
from manim import Arrow, Circle, VGroup

from dft_visuals.geometry.complex_plane import complex_to_point

PALETTE = ("#59C3C3", "#E8B44D", "#9B8CFF", "#EC7A85", "#83C77B", "#7BA7F0")


def build_epicycle_chain(
    coefficients: Mapping[int, complex],
    parameter: float,
    *,
    scale: float = 1.0,
    center: tuple[float, float, float] = (0.0, 0.0, 0.0),
    low_order: int = 2,
    higher_gain: float = 1.0,
) -> tuple[VGroup, np.ndarray]:
    """Build one instantaneous chain and return its terminal point.

    Harmonics with |k| > low_order are multiplied by higher_gain. This allows
    a truncated Fourier reconstruction to grow continuously into the fuller
    reconstruction while retaining the same rotating-vector construction.
    """
    if scale <= 0 or not np.isfinite(scale):
        raise ValueError("scale must be positive and finite.")
    if low_order < 0 or not 0.0 <= higher_gain <= 1.0:
        raise ValueError("low_order must be non-negative and higher_gain in [0, 1].")

    chain = VGroup()
    accumulated = 0j
    ordered = sorted(coefficients.items(), key=lambda item: (abs(item[0]), item[0]))

    for index, (harmonic, raw_coefficient) in enumerate(ordered):
        coefficient = complex(raw_coefficient)
        if abs(harmonic) > low_order:
            coefficient *= higher_gain
        vector = coefficient * np.exp(2j * np.pi * harmonic * parameter)
        radius = abs(vector) * scale
        if radius < 1e-3:
            continue

        start = complex_to_point(accumulated, scale=scale, center=center)
        accumulated += vector
        end = complex_to_point(accumulated, scale=scale, center=center)
        color = PALETTE[index % len(PALETTE)]

        circle = Circle(
            radius=radius,
            color=color,
            stroke_width=1.35,
            stroke_opacity=0.48,
        ).move_to(start)
        arrow = Arrow(
            start,
            end,
            buff=0,
            color=color,
            stroke_width=3.1,
            max_tip_length_to_length_ratio=0.18,
        )
        chain.add(circle, arrow)

    endpoint = complex_to_point(accumulated, scale=scale, center=center)
    return chain, endpoint
