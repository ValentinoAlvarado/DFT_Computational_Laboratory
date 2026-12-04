"""Synthetic frequency-response experiment for cascaded moving-average FIR filters."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from dft_studio.signals.z_transform.lti import (
    frequency_response,
    moving_average_cascade_coefficients,
    moving_average_zeros,
)


@dataclass(frozen=True)
class MovingAverageCascadeResult:
    stage_lengths: tuple[int, ...]
    coefficients: NDArray[np.float64]
    omega_rad_per_sample: NDArray[np.float64]
    response: NDArray[np.complex128]
    unit_circle_zeros: NDArray[np.complex128]


def run_moving_average_cascade_experiment(
    stage_lengths: tuple[int, ...] = (8, 4, 8),
    frequency_points: int = 2049,
) -> MovingAverageCascadeResult:
    """Return a generic S1 FIR-cascade response, not a paper-specific estimator."""
    if not stage_lengths or any(
        isinstance(length, bool) or not isinstance(length, int) or length < 1
        for length in stage_lengths
    ):
        raise ValueError("stage_lengths must contain positive integers")
    if (
        isinstance(frequency_points, bool)
        or not isinstance(frequency_points, int)
        or frequency_points < 2
    ):
        raise ValueError("frequency_points must be an integer greater than one")
    coefficients = moving_average_cascade_coefficients(stage_lengths)
    omega = np.linspace(0.0, np.pi, frequency_points)
    response = frequency_response(coefficients, [1.0], omega)
    zeros = np.concatenate([moving_average_zeros(length) for length in stage_lengths])
    return MovingAverageCascadeResult(stage_lengths, coefficients, omega, response, zeros)
