"""Finite-length DFT operations with explicit normalization conventions."""

from __future__ import annotations

from typing import Literal

import numpy as np
from numpy.typing import ArrayLike, NDArray

Norm = Literal["backward", "ortho", "forward"]


def _validate_axis_array(values: ArrayLike, axis: int) -> NDArray[np.generic]:
    array = np.asarray(values)
    if array.ndim == 0:
        raise ValueError("input must contain at least one dimension")
    if array.shape[axis] == 0:
        raise ValueError("transform axis cannot be empty")
    return array


def dft(
    signal: ArrayLike, *, axis: int = -1, norm: Norm = "backward"
) -> NDArray[np.complex128]:
    """Compute an N-point DFT; the default forward transform is unscaled."""
    array = _validate_axis_array(signal, axis)
    if norm not in {"backward", "ortho", "forward"}:
        raise ValueError("norm must be 'backward', 'ortho', or 'forward'")
    return np.asarray(np.fft.fft(array, axis=axis, norm=norm), dtype=np.complex128)


def idft(
    spectrum: ArrayLike, *, axis: int = -1, norm: Norm = "backward"
) -> NDArray[np.complex128]:
    """Compute the inverse DFT using the matching NumPy normalization."""
    array = _validate_axis_array(spectrum, axis)
    if norm not in {"backward", "ortho", "forward"}:
        raise ValueError("norm must be 'backward', 'ortho', or 'forward'")
    return np.asarray(np.fft.ifft(array, axis=axis, norm=norm), dtype=np.complex128)


def dft_matrix(size: int, *, unitary: bool = False) -> NDArray[np.complex128]:
    """Return the negative-exponent DFT matrix, optionally divided by sqrt(N)."""
    if isinstance(size, bool) or not isinstance(size, int) or size < 1:
        raise ValueError("size must be a positive integer")
    indices = np.arange(size, dtype=np.float64)
    matrix = np.exp(-2j * np.pi * np.outer(indices, indices) / size)
    if unitary:
        matrix /= np.sqrt(size)
    return np.asarray(matrix, dtype=np.complex128)


def frequency_bins(
    size: int, sample_rate_hz: float, *, centered: bool = False
) -> NDArray[np.float64]:
    """Return DFT bin frequencies in hertz."""
    if isinstance(size, bool) or not isinstance(size, int) or size < 1:
        raise ValueError("size must be a positive integer")
    if not np.isfinite(sample_rate_hz) or sample_rate_hz <= 0:
        raise ValueError("sample_rate_hz must be finite and positive")
    bins = np.fft.fftfreq(size, d=1.0 / sample_rate_hz)
    return np.fft.fftshift(bins) if centered else bins
