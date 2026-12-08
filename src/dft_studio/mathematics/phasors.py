"""General complex-plane geometry for positive/negative Fourier phasors."""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import NDArray


Vector3 = NDArray[np.float64]


def _finite_complex(value: complex, name: str) -> complex:
    result = complex(value)
    if not (math.isfinite(result.real) and math.isfinite(result.imag)):
        raise ValueError(f"{name} must be finite.")
    return result


def complex_phasor_vectors(
    theta: float,
    *,
    positive_coefficient: complex,
    negative_coefficient: complex,
) -> tuple[Vector3, Vector3, Vector3]:
    """Return both counter-rotating phasors and their exact vector sum.

    z(theta) = a*exp(+i*theta) + b*exp(-i*theta).
    The coefficients may have arbitrary complex magnitudes and phases.
    """
    if not math.isfinite(float(theta)):
        raise ValueError("theta must be finite.")
    positive_coefficient = _finite_complex(
        positive_coefficient, "positive_coefficient"
    )
    negative_coefficient = _finite_complex(
        negative_coefficient, "negative_coefficient"
    )
    positive_value = positive_coefficient * np.exp(1j * float(theta))
    negative_value = negative_coefficient * np.exp(-1j * float(theta))

    def as_vector(value: complex) -> Vector3:
        return np.array([value.real, value.imag, 0.0], dtype=np.float64)

    positive = as_vector(positive_value)
    negative = as_vector(negative_value)
    resultant = as_vector(positive_value + negative_value)
    return positive, negative, resultant


def complex_phasor_locus(
    theta: NDArray[np.float64],
    *,
    positive_coefficient: complex,
    negative_coefficient: complex,
) -> Vector3:
    """Sample the complete locus of a*exp(i*theta)+b*exp(-i*theta)."""
    angles = np.asarray(theta, dtype=np.float64)
    if angles.ndim != 1 or angles.size < 2 or not np.isfinite(angles).all():
        raise ValueError(
            "theta must be a finite one-dimensional array with at least two values."
        )
    positive_coefficient = _finite_complex(
        positive_coefficient, "positive_coefficient"
    )
    negative_coefficient = _finite_complex(
        negative_coefficient, "negative_coefficient"
    )
    values = (
        positive_coefficient * np.exp(1j * angles)
        + negative_coefficient * np.exp(-1j * angles)
    )
    return np.column_stack(
        (values.real, values.imag, np.zeros_like(values.real))
    ).astype(np.float64, copy=False)


def interpolate_phasor_coefficients(
    progress: float,
    *,
    positive_coefficient: complex,
    negative_start: complex,
    negative_end: complex,
    transition_start: float = 0.58,
    transition_end: float = 0.85,
) -> tuple[complex, complex]:
    """Interpolate the negative-frequency coefficient with a C1 smoothstep.

    The caller supplies the conjugate-symmetric start and the explicitly
    selected non-conjugate end.  Ellipse orientation is therefore determined
    by the complex coefficients, never by a decorative scene rotation.
    """
    values = (progress, transition_start, transition_end)
    if not all(math.isfinite(float(value)) for value in values):
        raise ValueError("Transition parameters must be finite.")
    if not 0.0 <= transition_start < transition_end <= 1.0:
        raise ValueError("Transition bounds must satisfy 0 <= start < end <= 1.")

    positive = _finite_complex(positive_coefficient, "positive_coefficient")
    start = _finite_complex(negative_start, "negative_start")
    end = _finite_complex(negative_end, "negative_end")
    local = float(
        np.clip(
            (float(progress) - transition_start)
            / (transition_end - transition_start),
            0.0,
            1.0,
        )
    )
    smooth = local * local * (3.0 - 2.0 * local)
    return positive, start + (end - start) * smooth
