"""Deterministic Fourier data and numerical checks for the cinematic pilot.

The model separates a real-valued periodic signal (Hermitian coefficients) from
a genuinely complex periodic contour (no conjugate-symmetry assumption).
All frequencies use the normalized period T=1 and omega_0=2*pi rad/s.
"""

from __future__ import annotations

from collections.abc import Mapping

import numpy as np
from numpy.typing import NDArray

ComplexArray = NDArray[np.complex128]
FloatArray = NDArray[np.float64]

REAL_SIGNAL_COEFFICIENTS: dict[int, complex] = {
    0: 0.12 + 0.0j,
    1: 0.42 * np.exp(1j * 0.45),
    -1: 0.42 * np.exp(-1j * 0.45),
    2: 0.24 * np.exp(-1j * 0.82),
    -2: 0.24 * np.exp(1j * 0.82),
    3: 0.13 * np.exp(1j * 1.15),
    -3: 0.13 * np.exp(-1j * 1.15),
}

COMPLEX_CONTOUR_COEFFICIENTS: dict[int, complex] = {
    0: 0.10 + 0.05j,
    1: 0.72 + 0.22j,
    -2: 0.34 - 0.18j,
    3: -0.20 + 0.28j,
    5: 0.13 - 0.11j,
    -6: -0.07 + 0.06j,
    8: 0.045 + 0.03j,
}

ERROR_ORDERS = (0, 1, 2, 3, 5, 6, 8)
FUNDAMENTAL_PERIOD = 1.0
FUNDAMENTAL_ANGULAR_FREQUENCY = 2.0 * np.pi


def evaluate_fourier(
    coefficients: Mapping[int, complex],
    parameters: NDArray[np.floating] | list[float] | float,
) -> ComplexArray:
    """Evaluate sum_k c_k exp(j*2*pi*k*t) for normalized t."""
    if not coefficients:
        raise ValueError("At least one Fourier coefficient is required.")
    t = np.asarray(parameters, dtype=np.float64)
    if not np.all(np.isfinite(t)):
        raise ValueError("parameters must be finite.")
    values = np.zeros(t.shape, dtype=np.complex128)
    for harmonic, raw_coefficient in coefficients.items():
        if isinstance(harmonic, bool) or not isinstance(harmonic, (int, np.integer)):
            raise TypeError("Harmonic indices must be integers.")
        coefficient = complex(raw_coefficient)
        if not np.isfinite(coefficient.real) or not np.isfinite(coefficient.imag):
            raise ValueError(f"Coefficient c_{harmonic} must be finite.")
        values += coefficient * np.exp(2j * np.pi * int(harmonic) * t)
    return values


def real_signal(parameters: NDArray[np.floating] | list[float] | float) -> ComplexArray:
    """Return the Hermitian-symmetric real-valued periodic demonstration."""
    return evaluate_fourier(REAL_SIGNAL_COEFFICIENTS, parameters)


def complex_contour(parameters: NDArray[np.floating] | list[float] | float) -> ComplexArray:
    """Return a closed complex-valued contour with intentionally asymmetric spectrum."""
    return evaluate_fourier(COMPLEX_CONTOUR_COEFFICIENTS, parameters)


def hermitian_symmetry_residual(coefficients: Mapping[int, complex]) -> float:
    """Return max_k |c[-k] - conjugate(c[k])|, including the DC imaginary part."""
    if not coefficients:
        raise ValueError("At least one Fourier coefficient is required.")
    harmonics = tuple(coefficients)
    residuals: list[float] = []
    for harmonic in harmonics:
        if isinstance(harmonic, bool) or not isinstance(harmonic, (int, np.integer)):
            raise TypeError("Harmonic indices must be integers.")
        value = complex(coefficients[harmonic])
        partner = complex(coefficients.get(-int(harmonic), 0.0j))
        residuals.append(abs(partner - np.conjugate(value)))
    return float(max(residuals, default=0.0))


def truncated_coefficients(
    coefficients: Mapping[int, complex],
    order: int,
) -> dict[int, complex]:
    """Return coefficients satisfying |k| <= order."""
    if isinstance(order, bool) or not isinstance(order, (int, np.integer)):
        raise TypeError("order must be a non-negative integer.")
    if order < 0:
        raise ValueError("order must be a non-negative integer.")
    return {
        int(harmonic): complex(value)
        for harmonic, value in coefficients.items()
        if abs(int(harmonic)) <= int(order)
    }


def truncation_rmse(
    coefficients: Mapping[int, complex],
    order: int,
    *,
    sample_count: int = 8192,
) -> float:
    """Compute RMS residual from the exact finite source model on uniform samples."""
    if isinstance(sample_count, bool) or not isinstance(sample_count, int):
        raise TypeError("sample_count must be an integer.")
    if sample_count < 32:
        raise ValueError("sample_count must be at least 32.")
    t = np.arange(sample_count, dtype=np.float64) / sample_count
    reference = evaluate_fourier(coefficients, t)
    approximation = evaluate_fourier(truncated_coefficients(coefficients, order), t)
    return float(np.sqrt(np.mean(np.abs(reference - approximation) ** 2)))


def parseval_truncation_rmse(coefficients: Mapping[int, complex], order: int) -> float:
    """Predict finite-model truncation RMSE from omitted orthogonal coefficients."""
    if isinstance(order, bool) or not isinstance(order, (int, np.integer)):
        raise TypeError("order must be a non-negative integer.")
    if order < 0:
        raise ValueError("order must be a non-negative integer.")
    omitted_energy = sum(
        abs(complex(value)) ** 2
        for harmonic, value in coefficients.items()
        if abs(int(harmonic)) > int(order)
    )
    return float(np.sqrt(omitted_energy))


def error_curve(
    coefficients: Mapping[int, complex],
    orders: tuple[int, ...] = ERROR_ORDERS,
) -> tuple[FloatArray, FloatArray]:
    """Return exact finite-model Parseval RMSE samples indexed by truncation order."""
    x = np.asarray(orders, dtype=np.float64)
    y = np.asarray(
        [parseval_truncation_rmse(coefficients, order) for order in orders],
        dtype=np.float64,
    )
    return x, y


def coefficient_vector(
    coefficients: Mapping[int, complex],
    harmonic: int,
    parameter: float,
) -> complex:
    """Return v_k(t)=c_k exp(j k omega_0 t)."""
    if harmonic not in coefficients:
        raise KeyError(f"Harmonic {harmonic} is not in the coefficient map.")
    if not np.isfinite(parameter):
        raise ValueError("parameter must be finite.")
    return complex(coefficients[harmonic]) * np.exp(
        1j * harmonic * FUNDAMENTAL_ANGULAR_FREQUENCY * parameter
    )


def smooth_order_weights(
    coefficients: Mapping[int, complex],
    order: float,
) -> dict[int, complex]:
    """Continuously activate each harmonic across a one-order interval."""
    if not np.isfinite(order) or order < 0.0:
        raise ValueError("order must be finite and non-negative.")
    return {
        int(harmonic): complex(value)
        * float(np.clip(order + 1.0 - abs(int(harmonic)), 0.0, 1.0))
        for harmonic, value in coefficients.items()
    }


def smooth_order_rmse(coefficients: Mapping[int, complex], order: float) -> float:
    """Finite-model residual during a smooth harmonic activation transition."""
    weights = smooth_order_weights(coefficients, order)
    omitted_energy = sum(
        abs(complex(value) - weights[int(harmonic)]) ** 2
        for harmonic, value in coefficients.items()
    )
    return float(np.sqrt(omitted_energy))
