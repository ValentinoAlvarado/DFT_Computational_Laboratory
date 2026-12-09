"""GPU-accelerated Fourier truncation utilities for sampled contours."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy

ComplexArray = NDArray[np.complex128]
IntegerArray = NDArray[np.int64]


def _complex_samples(samples: NDArray[np.complex128]) -> ComplexArray:
    values = np.asarray(samples, dtype=np.complex128)
    if values.ndim != 1 or values.size < 2:
        raise ValueError("Contour samples must be a one-dimensional array of length >= 2.")
    if not np.isfinite(values.real).all() or not np.isfinite(values.imag).all():
        raise ValueError("Contour samples must contain only finite complex values.")
    return values


def discrete_fourier_spectrum(
    samples: NDArray[np.complex128],
) -> tuple[IntegerArray, ComplexArray]:
    """Return integer frequency bins and normalized CUDA FFT coefficients."""
    values = _complex_samples(samples)
    torch = get_torch()
    tensor = torch.as_tensor(values, dtype=torch.complex128, device=get_device())
    count = tensor.numel()
    modes = torch.round(
        torch.fft.fftfreq(count, dtype=torch.float64, device=tensor.device) * count
    ).to(torch.int64)
    coefficients = torch.fft.fft(tensor) / count
    return (
        np.asarray(to_numpy(modes), dtype=np.int64),
        np.asarray(to_numpy(coefficients), dtype=np.complex128),
    )


def evaluate_fourier_series(
    modes: NDArray[np.int64],
    coefficients: NDArray[np.complex128],
    phases: NDArray[np.float64],
) -> ComplexArray:
    """Evaluate the finite complex Fourier sum with a CUDA complex matrix product."""
    mode_values = np.asarray(modes, dtype=np.int64)
    coefficient_values = np.asarray(coefficients, dtype=np.complex128)
    phase_values = np.asarray(phases, dtype=np.float64)
    if mode_values.ndim != 1 or coefficient_values.ndim != 1:
        raise ValueError("Modes and coefficients must be one-dimensional arrays.")
    if mode_values.size != coefficient_values.size:
        raise ValueError("Modes and coefficients must have identical lengths.")
    if phase_values.ndim != 1 or not np.isfinite(phase_values).all():
        raise ValueError("Phases must be a finite one-dimensional array.")
    if (
        not np.isfinite(coefficient_values.real).all()
        or not np.isfinite(coefficient_values.imag).all()
    ):
        raise ValueError("Fourier coefficients must be finite.")
    torch = get_torch()
    device = get_device()
    m = torch.as_tensor(mode_values, dtype=torch.float64, device=device)
    c = torch.as_tensor(coefficient_values, dtype=torch.complex128, device=device)
    p = torch.as_tensor(phase_values, dtype=torch.float64, device=device)
    basis = torch.exp(2j * torch.pi * p[:, None] * m[None, :])
    result = basis @ c
    return np.asarray(to_numpy(result), dtype=np.complex128)


def fourier_partial_sum(
    samples: NDArray[np.complex128],
    max_harmonic: int,
) -> ComplexArray:
    """Reconstruct samples using exactly the discrete modes |k| <= max_harmonic."""
    values = _complex_samples(samples)
    if isinstance(max_harmonic, bool) or int(max_harmonic) != max_harmonic:
        raise ValueError("max_harmonic must be an integer.")
    if max_harmonic < 0:
        raise ValueError("max_harmonic must be non-negative.")
    modes, coefficients = discrete_fourier_spectrum(values)
    keep = np.abs(modes) <= int(max_harmonic)
    phases = np.arange(values.size, dtype=np.float64) / values.size
    return evaluate_fourier_series(modes[keep], coefficients[keep], phases)


def contour_rmse(
    reference: NDArray[np.complex128],
    reconstruction: NDArray[np.complex128],
) -> float:
    """Return the root-mean-square complex contour distance on the accelerator."""
    reference_values = _complex_samples(reference)
    reconstruction_values = _complex_samples(reconstruction)
    if reference_values.shape != reconstruction_values.shape:
        raise ValueError("Reference and reconstruction must have the same shape.")
    torch = get_torch()
    device = get_device()
    a = torch.as_tensor(reference_values, dtype=torch.complex128, device=device)
    b = torch.as_tensor(reconstruction_values, dtype=torch.complex128, device=device)
    return float(torch.sqrt(torch.mean(torch.abs(a - b).square())).item())


def spectral_tail_rmse(
    modes: NDArray[np.int64],
    coefficients: NDArray[np.complex128],
    max_harmonic: int,
) -> float:
    """Return the Parseval-equivalent omitted-mode RMS energy on the accelerator."""
    mode_values = np.asarray(modes, dtype=np.int64)
    coefficient_values = np.asarray(coefficients, dtype=np.complex128)
    if mode_values.ndim != 1 or coefficient_values.shape != mode_values.shape:
        raise ValueError("Modes and coefficients must be same-length 1D arrays.")
    if isinstance(max_harmonic, bool) or int(max_harmonic) != max_harmonic:
        raise ValueError("max_harmonic must be an integer.")
    if max_harmonic < 0:
        raise ValueError("max_harmonic must be non-negative.")
    torch = get_torch()
    device = get_device()
    m = torch.as_tensor(mode_values, dtype=torch.int64, device=device)
    c = torch.as_tensor(coefficient_values, dtype=torch.complex128, device=device)
    omitted = m.abs() > int(max_harmonic)
    return float(torch.sqrt(torch.sum(c[omitted].abs().square())).item())
