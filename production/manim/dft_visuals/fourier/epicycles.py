from __future__ import annotations

from collections.abc import Mapping

import numpy as np
from manim import DOWN, LEFT, Arrow, Circle, Dot, Text, VGroup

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
    max_order: int | None = None,
    show_radii: bool = True,
    show_vectors: bool = True,
    show_endpoint_dots: bool = False,
) -> tuple[VGroup, np.ndarray]:
    """Build signed-frequency epicycles, optionally truncating to |k| <= max_order."""
    if scale <= 0 or not np.isfinite(scale):
        raise ValueError("scale must be positive and finite.")
    if isinstance(low_order, bool) or not isinstance(low_order, int) or low_order < 0:
        raise ValueError("low_order must be a non-negative integer.")
    if not np.isfinite(higher_gain) or not 0.0 <= higher_gain <= 1.0:
        raise ValueError("higher_gain must be finite and in [0, 1].")
    if max_order is not None:
        if isinstance(max_order, bool) or not isinstance(max_order, int):
            raise TypeError("max_order must be a non-negative integer or None.")
        if max_order < 0:
            raise ValueError("max_order must be a non-negative integer or None.")
    if not np.isfinite(parameter):
        raise ValueError("parameter must be finite.")

    chain = VGroup()
    accumulated = 0j
    ordered = sorted(
        coefficients.items(),
        key=lambda item: (abs(item[0]), item[0] < 0),
    )

    for index, (harmonic, raw_coefficient) in enumerate(ordered):
        if isinstance(harmonic, bool) or not isinstance(harmonic, int):
            raise TypeError("harmonic indices must be integers.")
        if max_order is not None and abs(harmonic) > max_order:
            continue

        coefficient = complex(raw_coefficient)
        if not np.isfinite(coefficient.real) or not np.isfinite(coefficient.imag):
            raise ValueError(f"Coefficient for harmonic {harmonic} must be finite.")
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

        if show_radii:
            chain.add(
                Circle(
                    radius=radius,
                    color=color,
                    stroke_width=1.5,
                    stroke_opacity=0.78,
                ).move_to(start)
            )
        if show_vectors:
            chain.add(
                Arrow(
                    start,
                    end,
                    buff=0,
                    color=color,
                    stroke_width=4.0,
                    max_tip_length_to_length_ratio=0.20,
                )
            )
        if show_endpoint_dots:
            chain.add(Dot(end, radius=0.035, color=color))

    endpoint = complex_to_point(accumulated, scale=scale, center=center)
    return chain, endpoint


def build_harmonic_legend(coefficients: Mapping[int, complex]) -> VGroup:
    """Return a compact legend sorted in the exact order of the epicycle chain."""
    legend = VGroup()
    ordered = sorted(
        coefficients.items(),
        key=lambda item: (abs(item[0]), item[0] < 0),
    )
    for index, (harmonic, coefficient) in enumerate(ordered):
        color = PALETTE[index % len(PALETTE)]
        label = Text(
            f"k={harmonic:+d}   |cₖ|={abs(coefficient):.2f}",
            font_size=17,
            color=color,
        )
        legend.add(label)
    legend.arrange(DOWN, aligned_edge=LEFT, buff=0.12)
    return legend
