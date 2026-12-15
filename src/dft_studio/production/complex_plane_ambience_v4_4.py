"""Subtle, time-varying linear-algebra basis vectors for complex-plane shots.

The vectors are a visual reference field, not measured data. Their low opacity
keeps the scientific construction in the foreground while making the complex
plane feel spatially active.
"""

from __future__ import annotations

from typing import Any

import numpy as np


def moving_basis_matrix(phase: float) -> np.ndarray:
    """Return a smooth, invertible 2-D rotation/shear transform with det(A)=1."""
    if not np.isfinite(phase):
        raise ValueError("The ambient basis phase must be finite.")

    angle = 0.075 * np.sin(0.55 * phase)
    shear = 0.09 * np.sin(0.37 * phase + np.pi / 5.0)
    cosine, sine = np.cos(angle), np.sin(angle)

    rotation = np.array(
        [[cosine, -sine], [sine, cosine]],
        dtype=np.float64,
    )
    shear_matrix = np.array(
        [[1.0, shear], [0.0, 1.0]],
        dtype=np.float64,
    )
    return rotation @ shear_matrix


def build_complex_plane_ambient_vectors(
    axes: Any,
    phase_tracker: Any,
    *,
    grid_coordinates: tuple[float, ...] = (-1.2, 0.0, 1.2),
    vector_length: float = 0.16,
    opacity: float = 0.14,
    color: str = "#7193AA",
    stroke_width: float = 0.8,
) -> Any:
    """Build a faint moving basis-vector field on an existing complex plane.

    Two transformed basis vectors are repeated at a sparse lattice of anchors.
    The central anchor is omitted so the primary Fourier construction retains
    visual priority. Each vector follows A(t)e_1 or A(t)e_2 for a smooth,
    area-preserving rotation/shear A(t).
    """
    if vector_length <= 0:
        raise ValueError("Ambient vector length must be positive.")
    if not 0.0 <= opacity <= 1.0:
        raise ValueError("Ambient vector opacity must lie in [0, 1].")

    from manim import Arrow, VGroup, always_redraw

    vectors = VGroup()
    anchors = [
        (x, y)
        for x in grid_coordinates
        for y in grid_coordinates
        if abs(x) + abs(y) > 1e-9
    ]

    for x_anchor, y_anchor in anchors:
        for basis_index in (0, 1):

            def redraw(
                x: float = x_anchor,
                y: float = y_anchor,
                column: int = basis_index,
            ) -> Any:
                matrix = moving_basis_matrix(float(phase_tracker.get_value()))
                delta = vector_length * matrix[:, column]
                return Arrow(
                    axes.c2p(x, y),
                    axes.c2p(x + float(delta[0]), y + float(delta[1])),
                    buff=0,
                    color=color,
                    stroke_width=stroke_width,
                    max_tip_length_to_length_ratio=0.16,
                ).set_opacity(opacity)

            vectors.add(always_redraw(redraw))

    return vectors
