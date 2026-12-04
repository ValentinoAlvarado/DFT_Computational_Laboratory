from __future__ import annotations

from collections.abc import Mapping

import numpy as np
from manim import Arc, Arrow, Circle, DOWN, Dot, LEFT, Text, VGroup

from dft_visuals.geometry.complex_plane import complex_to_point

PALETTE = (
    "#65E6F4",
    "#A78BFA",
    "#FF7AB6",
    "#FFB86B",
    "#8DE1B0",
    "#79A9FF",
)


def build_epicycle_chain(
    coefficients: Mapping[int, complex],
    parameter: float,
    *,
    scale: float = 1.0,
    center: tuple[float, float, float] = (0.0, 0.0, 0.0),
    low_order: int = 2,
    higher_gain: float = 1.0,
    max_order: float | None = None,
    show_radii: bool = True,
    show_vectors: bool = True,
    show_endpoint_dots: bool = False,
) -> tuple[VGroup, np.ndarray]:
    """Build luminous epicycles; max_order can fade new harmonics in continuously."""
    if scale <= 0 or not np.isfinite(scale):
        raise ValueError("scale must be positive and finite.")
    if isinstance(low_order, bool) or not isinstance(low_order, int) or low_order < 0:
        raise ValueError("low_order must be a non-negative integer.")
    if not np.isfinite(higher_gain) or not 0.0 <= higher_gain <= 1.0:
        raise ValueError("higher_gain must be finite and in [0, 1].")
    if max_order is not None:
        if isinstance(max_order, bool) or not isinstance(max_order, (int, float)):
            raise TypeError("max_order must be a non-negative finite number or None.")
        if not np.isfinite(max_order) or max_order < 0:
            raise ValueError("max_order must be a non-negative finite number or None.")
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

        activation = 1.0
        if max_order is not None:
            activation = float(np.clip(max_order + 1.0 - abs(harmonic), 0.0, 1.0))
        if activation <= 1e-3:
            continue

        coefficient = complex(raw_coefficient)
        if not np.isfinite(coefficient.real) or not np.isfinite(coefficient.imag):
            raise ValueError(f"Coefficient for harmonic {harmonic} must be finite.")
        if abs(harmonic) > low_order:
            coefficient *= higher_gain
        coefficient *= activation

        vector = coefficient * np.exp(2j * np.pi * harmonic * parameter)
        radius = abs(vector) * scale
        if radius < 1e-3:
            accumulated += vector
            continue

        start = complex_to_point(accumulated, scale=scale, center=center)
        accumulated += vector
        end = complex_to_point(accumulated, scale=scale, center=center)
        color = PALETTE[index % len(PALETTE)]
        phase_angle = float(np.angle(vector))

        if show_radii:
            orbit = Circle(radius=radius, color=color, stroke_width=0.8)
            orbit.set_stroke(color=color, width=0.8, opacity=0.12 + 0.16 * activation)
            orbit.move_to(start)
            chain.add(orbit)

            sweep = 1.10 if harmonic >= 0 else -1.10
            direction_arc = Arc(
                radius=radius,
                start_angle=phase_angle - sweep / 2.0,
                angle=sweep,
                color=color,
                stroke_width=2.2,
            )
            direction_arc.set_stroke(opacity=0.72 * activation)
            direction_arc.move_to(start)
            chain.add(direction_arc)

        if show_vectors:
            halo = Arrow(
                start,
                end,
                buff=0,
                color=color,
                stroke_width=10.0,
                max_tip_length_to_length_ratio=0.18,
            ).set_opacity(0.12 * activation)
            core = Arrow(
                start,
                end,
                buff=0,
                color=color,
                stroke_width=2.8,
                max_tip_length_to_length_ratio=0.16,
            ).set_opacity(0.96 * activation)
            chain.add(halo, core)

        if show_endpoint_dots:
            chain.add(Dot(end, radius=0.025, color=color).set_opacity(activation))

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
