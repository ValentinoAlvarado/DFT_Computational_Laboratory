"""GPU-backed complex-plane geometry for positive/negative Fourier phasors."""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import NDArray

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy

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
    """Return both counter-rotating phasors and their exact vector sum."""
    if not math.isfinite(float(theta)):
        raise ValueError("theta must be finite.")
    positive_coefficient = _finite_complex(positive_coefficient, "positive_coefficient")
    negative_coefficient = _finite_complex(negative_coefficient, "negative_coefficient")
    torch = get_torch()
    device = get_device()
    angle = torch.tensor(float(theta), dtype=torch.float64, device=device)
    positive_value = positive_coefficient * torch.exp(1j * angle)
    negative_value = negative_coefficient * torch.exp(-1j * angle)

    def as_vector(value):
        return torch.stack(
            (value.real, value.imag, torch.zeros((), dtype=torch.float64, device=device))
        )

    vectors = (
        as_vector(positive_value),
        as_vector(negative_value),
        as_vector(positive_value + negative_value),
    )
    return tuple(np.asarray(to_numpy(value), dtype=np.float64) for value in vectors)


def complex_phasor_locus(
    theta: NDArray[np.float64],
    *,
    positive_coefficient: complex,
    negative_coefficient: complex,
) -> Vector3:
    """Sample the complete locus on the configured accelerator."""
    raw_angles = np.asarray(theta, dtype=np.float64)
    if (
        raw_angles.ndim != 1
        or raw_angles.size < 2
        or not np.isfinite(raw_angles).all()
    ):
        raise ValueError("theta must be a finite one-dimensional array with at least two values.")
    positive_coefficient = _finite_complex(positive_coefficient, "positive_coefficient")
    negative_coefficient = _finite_complex(negative_coefficient, "negative_coefficient")
    torch = get_torch()
    angles = torch.as_tensor(
        raw_angles,
        dtype=torch.float64,
        device=get_device(),
    )
    values = (
        positive_coefficient * torch.exp(1j * angles)
        + negative_coefficient * torch.exp(-1j * angles)
    )
    points = torch.stack((values.real, values.imag, torch.zeros_like(values.real)), dim=-1)
    return np.asarray(to_numpy(points), dtype=np.float64)


def interpolate_phasor_coefficients(
    progress: float,
    *,
    positive_coefficient: complex,
    negative_start: complex,
    negative_end: complex,
    transition_start: float = 0.58,
    transition_end: float = 0.85,
) -> tuple[complex, complex]:
    """Interpolate the negative-frequency coefficient with a C1 smoothstep."""
    values = (progress, transition_start, transition_end)
    if not all(math.isfinite(float(value)) for value in values):
        raise ValueError("Transition parameters must be finite.")
    if not 0.0 <= transition_start < transition_end <= 1.0:
        raise ValueError("Transition bounds must satisfy 0 <= start < end <= 1.")
    positive = _finite_complex(positive_coefficient, "positive_coefficient")
    start = _finite_complex(negative_start, "negative_start")
    end = _finite_complex(negative_end, "negative_end")
    torch = get_torch()
    device = get_device()
    p = torch.tensor(float(progress), dtype=torch.float64, device=device)
    local = torch.clamp((p - transition_start) / (transition_end - transition_start), 0.0, 1.0)
    smooth = local.square() * (3.0 - 2.0 * local)
    result = start + (end - start) * float(smooth.item())
    return positive, complex(result)
