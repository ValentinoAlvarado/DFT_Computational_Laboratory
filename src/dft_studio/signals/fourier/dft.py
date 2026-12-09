"""Finite-length DFT operations with explicit normalization conventions."""

from __future__ import annotations

from typing import Literal

import numpy as np
from numpy.typing import ArrayLike, NDArray

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy

Norm = Literal["backward", "ortho", "forward"]


def _validate_axis_array(values: ArrayLike, axis: int) -> NDArray[np.generic]:
    array = np.asarray(values)
    if array.ndim == 0:
        raise ValueError("input must contain at least one dimension")
    if array.shape[axis] == 0:
        raise ValueError("transform axis cannot be empty")
    return array


def dft(signal: ArrayLike, *, axis: int = -1, norm: Norm = "backward") -> NDArray[np.complex128]:
    """Compute an N-point DFT on the configured accelerator."""
    array = _validate_axis_array(signal, axis)
    if norm not in {"backward", "ortho", "forward"}:
        raise ValueError("norm must be 'backward', 'ortho', or 'forward'")
    torch = get_torch()
    values = torch.as_tensor(array, dtype=torch.complex128, device=get_device())
    transformed = torch.fft.fft(values, dim=axis, norm=norm)
    return np.asarray(to_numpy(transformed), dtype=np.complex128)


def idft(spectrum: ArrayLike, *, axis: int = -1, norm: Norm = "backward") -> NDArray[np.complex128]:
    """Compute the inverse DFT on the configured accelerator."""
    array = _validate_axis_array(spectrum, axis)
    if norm not in {"backward", "ortho", "forward"}:
        raise ValueError("norm must be 'backward', 'ortho', or 'forward'")
    torch = get_torch()
    values = torch.as_tensor(array, dtype=torch.complex128, device=get_device())
    transformed = torch.fft.ifft(values, dim=axis, norm=norm)
    return np.asarray(to_numpy(transformed), dtype=np.complex128)


def dft_matrix(size: int, *, unitary: bool = False) -> NDArray[np.complex128]:
    """Return the negative-exponent DFT matrix, formed on the configured accelerator."""
    if isinstance(size, bool) or not isinstance(size, int) or size < 1:
        raise ValueError("size must be a positive integer")
    torch = get_torch()
    device = get_device()
    indices = torch.arange(size, dtype=torch.float64, device=device)
    matrix = torch.exp(-2j * torch.pi * torch.outer(indices, indices) / size)
    if unitary:
        matrix = matrix / np.sqrt(size)
    return np.asarray(to_numpy(matrix), dtype=np.complex128)




def frequency_bins(
    size: int, sample_rate_hz: float, *, centered: bool = False
) -> NDArray[np.float64]:
    """Return DFT bin frequencies in hertz, generated on the accelerator."""
    if isinstance(size, bool) or not isinstance(size, int) or size < 1:
        raise ValueError("size must be a positive integer")
    if not np.isfinite(sample_rate_hz) or sample_rate_hz <= 0:
        raise ValueError("sample_rate_hz must be finite and positive")
    torch = get_torch()
    device = get_device()
    bins = torch.fft.fftfreq(size, d=1.0 / sample_rate_hz, dtype=torch.float64, device=device)
    if centered:
        bins = torch.fft.fftshift(bins)
    return np.asarray(to_numpy(bins), dtype=np.float64)
