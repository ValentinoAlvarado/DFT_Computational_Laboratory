"""Pure geometry helpers for conjugate Fourier phasors and their locus."""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import NDArray


def conjugate_phasor_vectors(
    theta: float,
    *,
    radius: float = 1.48,
    asymmetry: float = 0.0,
) -> tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.float64]]:
    """Return positive, negative and resultant vectors in the complex plane.

    z(theta) = r*exp(+i theta) + r*(1-a)*exp(-i theta).

    At a=0 the two terms are conjugates and the imaginary parts cancel.
    For a>0 their unequal magnitudes produce an elliptical locus.
    """
    values = (theta, radius, asymmetry)
    if not all(math.isfinite(float(value)) for value in values):
        raise ValueError("Phasor parameters must be finite.")
    if radius <= 0.0:
        raise ValueError("Phasor radius must be positive.")
    if not 0.0 <= asymmetry < 1.0:
        raise ValueError("Asymmetry must lie in [0, 1).")

    positive = radius * np.array([math.cos(theta), math.sin(theta), 0.0])
    negative_radius = radius * (1.0 - asymmetry)
    negative = negative_radius * np.array([math.cos(theta), -math.sin(theta), 0.0])
    resultant = positive + negative
    return positive, negative, resultant


def conjugate_phasor_locus(
    theta: NDArray[np.float64],
    *,
    radius: float = 1.48,
    asymmetry: float = 0.0,
) -> NDArray[np.float64]:
    """Sample the complete resultant locus as an N×3 array."""
    angles = np.asarray(theta, dtype=np.float64)
    if angles.ndim != 1 or angles.size < 2 or not np.isfinite(angles).all():
        raise ValueError("theta must be a finite one-dimensional array with at least two values.")
    if not math.isfinite(float(radius)) or radius <= 0.0:
        raise ValueError("Phasor radius must be finite and positive.")
    if not math.isfinite(float(asymmetry)) or not 0.0 <= asymmetry < 1.0:
        raise ValueError("Asymmetry must be finite and lie in [0, 1).")

    x = radius * (2.0 - asymmetry) * np.cos(angles)
    y = radius * asymmetry * np.sin(angles)
    return np.column_stack((x, y, np.zeros_like(x)))


def phasor_asymmetry(
    progress: float,
    *,
    transition_start: float = 0.58,
    transition_end: float = 0.85,
    maximum: float = 0.42,
) -> float:
    """Apply smoothstep to break conjugate amplitude symmetry after the proof."""
    if not all(
        math.isfinite(float(value))
        for value in (progress, transition_start, transition_end, maximum)
    ):
        raise ValueError("Animation parameters must be finite.")
    if not 0.0 <= transition_start < transition_end <= 1.0:
        raise ValueError("Transition bounds must satisfy 0 <= start < end <= 1.")
    if not 0.0 <= maximum < 1.0:
        raise ValueError("Maximum asymmetry must lie in [0, 1).")

    local = float(np.clip(
        (progress - transition_start) / (transition_end - transition_start),
        0.0,
        1.0,
    ))
    smooth = local * local * (3.0 - 2.0 * local)
    return maximum * smooth
