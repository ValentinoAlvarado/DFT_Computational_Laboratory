"""Causal discrete-time LTI operations using z^-1 coefficient arrays."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray


def moving_average_coefficients(length: int) -> NDArray[np.float64]:
    if isinstance(length, bool) or not isinstance(length, int) or length < 1:
        raise ValueError("length must be a positive integer")
    return np.full(length, 1.0 / length, dtype=np.float64)


def moving_average_zeros(length: int) -> NDArray[np.complex128]:
    """Return the nontrivial unit-circle zeros of a length-N moving average."""
    if isinstance(length, bool) or not isinstance(length, int) or length < 1:
        raise ValueError("length must be a positive integer")
    if length == 1:
        return np.empty(0, dtype=np.complex128)
    indices = np.arange(1, length, dtype=np.float64)
    return np.exp(2j * np.pi * indices / length).astype(np.complex128)


def moving_average_cascade_coefficients(lengths: ArrayLike) -> NDArray[np.float64]:
    sizes = np.asarray(lengths)
    if sizes.ndim != 1 or sizes.size == 0:
        raise ValueError("lengths must be a nonempty one-dimensional sequence")
    coefficients = np.array([1.0], dtype=np.float64)
    for raw_length in sizes:
        if isinstance(raw_length, (bool, np.bool_)) or not np.isfinite(raw_length):
            raise ValueError("each length must be a finite positive integer")
        length = int(raw_length)
        if length != raw_length or length < 1:
            raise ValueError("each length must be a finite positive integer")
        coefficients = np.convolve(coefficients, moving_average_coefficients(length))
    return coefficients


def frequency_response(
    numerator: ArrayLike,
    denominator: ArrayLike,
    omega_rad_per_sample: ArrayLike,
) -> NDArray[np.complex128]:
    """Evaluate B(z)/A(z) on z=exp(j*omega), using z^-1 coefficients."""
    b = np.asarray(numerator, dtype=np.complex128)
    a = np.asarray(denominator, dtype=np.complex128)
    omega = np.asarray(omega_rad_per_sample, dtype=np.float64)
    if b.ndim != 1 or b.size == 0 or not np.all(np.isfinite(b)):
        raise ValueError("numerator must be a finite nonempty one-dimensional array")
    if a.ndim != 1 or a.size == 0 or not np.all(np.isfinite(a)):
        raise ValueError("denominator must be a finite nonempty one-dimensional array")
    if np.isclose(a[0], 0.0):
        raise ValueError("denominator[0] must be nonzero")
    if not np.all(np.isfinite(omega)):
        raise ValueError("frequencies must be finite")
    powers_b = np.arange(b.size)
    powers_a = np.arange(a.size)
    delay = np.exp(-1j * np.expand_dims(omega, -1))
    top = np.sum(b * delay**powers_b, axis=-1)
    bottom = np.sum(a * delay**powers_a, axis=-1)
    with np.errstate(divide="ignore", invalid="ignore"):
        response = top / bottom
    return np.asarray(response, dtype=np.complex128)


def difference_equation_filter(
    signal: ArrayLike,
    numerator: ArrayLike,
    denominator: ArrayLike,
) -> NDArray[np.complex128]:
    """Apply a causal LTI difference equation with initial rest."""
    values = np.asarray(signal, dtype=np.complex128)
    b = np.asarray(numerator, dtype=np.complex128)
    a = np.asarray(denominator, dtype=np.complex128)
    if values.ndim != 1 or not np.all(np.isfinite(values)):
        raise ValueError("signal must be a finite one-dimensional array")
    if b.ndim != 1 or b.size == 0 or not np.all(np.isfinite(b)):
        raise ValueError("numerator must be a finite nonempty array")
    if a.ndim != 1 or a.size == 0 or not np.all(np.isfinite(a)):
        raise ValueError("denominator must be a finite nonempty array")
    if np.isclose(a[0], 0.0):
        raise ValueError("denominator[0] must be nonzero")
    output = np.zeros(values.size, dtype=np.complex128)
    for n in range(values.size):
        feedforward = sum(b[k] * values[n - k] for k in range(min(n, b.size - 1) + 1))
        feedback = sum(a[k] * output[n - k] for k in range(1, min(n, a.size - 1) + 1))
        output[n] = (feedforward - feedback) / a[0]
    return output
