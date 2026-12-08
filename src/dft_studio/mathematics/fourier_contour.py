"""Numerically explicit Fourier truncation utilities for sampled contours."""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import NDArray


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
    """Return integer frequency bins and normalized DFT coefficients."""
    values = _complex_samples(samples)
    count = values.size
    modes = np.rint(np.fft.fftfreq(count) * count).astype(np.int64)
    coefficients = (np.fft.fft(values) / count).astype(np.complex128)
    return modes, coefficients


def evaluate_fourier_series(
    modes: NDArray[np.int64],
    coefficients: NDArray[np.complex128],
    phases: NDArray[np.float64],
) -> ComplexArray:
    """Evaluate a finite complex Fourier sum at normalized phases in [0, 1)."""
    mode_values = np.asarray(modes, dtype=np.int64)
    coefficient_values = np.asarray(coefficients, dtype=np.complex128)
    phase_values = np.asarray(phases, dtype=np.float64)
    if mode_values.ndim != 1 or coefficient_values.ndim != 1:
        raise ValueError("Modes and coefficients must be one-dimensional arrays.")
    if mode_values.size != coefficient_values.size:
        raise ValueError("Modes and coefficients must have identical lengths.")
    if phase_values.ndim != 1 or not np.isfinite(phase_values).all():
        raise ValueError("Phases must be a finite one-dimensional array.")
    if not np.isfinite(coefficient_values.real).all() or not np.isfinite(
        coefficient_values.imag
    ).all():
        raise ValueError("Fourier coefficients must be finite.")
    if not np.isfinite(mode_values).all():
        raise ValueError("Fourier modes must be finite.")
    basis = np.exp(
        2j * np.pi * np.outer(phase_values, mode_values.astype(np.float64))
    )
    return (basis @ coefficient_values).astype(np.complex128, copy=False)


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
    """Return the root-mean-square complex distance between two contours."""
    reference_values = _complex_samples(reference)
    reconstruction_values = _complex_samples(reconstruction)
    if reference_values.shape != reconstruction_values.shape:
        raise ValueError("Reference and reconstruction must have the same shape.")
    return float(np.sqrt(np.mean(np.abs(reference_values - reconstruction_values) ** 2)))


def spectral_tail_rmse(
    modes: NDArray[np.int64],
    coefficients: NDArray[np.complex128],
    max_harmonic: int,
) -> float:
    """Return the Parseval-equivalent RMS energy in omitted DFT modes."""
    mode_values = np.asarray(modes, dtype=np.int64)
    coefficient_values = np.asarray(coefficients, dtype=np.complex128)
    if mode_values.ndim != 1 or coefficient_values.shape != mode_values.shape:
        raise ValueError("Modes and coefficients must be same-length 1D arrays.")
    if isinstance(max_harmonic, bool) or int(max_harmonic) != max_harmonic:
        raise ValueError("max_harmonic must be an integer.")
    if max_harmonic < 0:
        raise ValueError("max_harmonic must be non-negative.")
    omitted = np.abs(mode_values) > int(max_harmonic)
    return float(np.sqrt(np.sum(np.abs(coefficient_values[omitted]) ** 2)))
