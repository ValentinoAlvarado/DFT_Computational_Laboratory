"""Periodogram and Welch PSD estimators with explicit physical scaling."""

from __future__ import annotations

from typing import Literal

import numpy as np
from numpy.typing import ArrayLike, NDArray

Window = Literal["boxcar", "rectangular", "hann", "hamming"]
Scaling = Literal["density", "spectrum"]


def make_window(window: Window | ArrayLike, size: int) -> NDArray[np.float64]:
    if isinstance(size, bool) or not isinstance(size, int) or size < 1:
        raise ValueError("size must be a positive integer")
    if isinstance(window, str):
        if window in {"boxcar", "rectangular"}:
            values = np.ones(size)
        elif window == "hann":
            values = np.hanning(size) if size > 1 else np.ones(1)
        elif window == "hamming":
            values = np.hamming(size) if size > 1 else np.ones(1)
        else:
            raise ValueError(f"unsupported window: {window}")
    else:
        values = np.asarray(window, dtype=np.float64)
        if values.ndim != 1 or values.size != size or not np.all(np.isfinite(values)):
            raise ValueError("custom window must be finite, one-dimensional and match size")
    return np.asarray(values, dtype=np.float64)


def _signal_1d(signal: ArrayLike) -> NDArray[np.generic]:
    values = np.asarray(signal)
    if values.ndim != 1 or values.size == 0 or not np.all(np.isfinite(values)):
        raise ValueError("signal must be a nonempty finite one-dimensional sequence")
    return values


def periodogram(
    signal: ArrayLike,
    sample_rate_hz: float,
    *,
    window: Window | ArrayLike = "hann",
    nfft: int | None = None,
    detrend: bool = False,
    scaling: Scaling = "density",
    one_sided: bool | None = None,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Return frequencies and a modified periodogram with PSD or spectrum scaling."""
    original = _signal_1d(signal)
    real_input = np.isrealobj(original)
    values = np.asarray(original, dtype=np.float64 if real_input else np.complex128)
    if not np.isfinite(sample_rate_hz) or sample_rate_hz <= 0:
        raise ValueError("sample_rate_hz must be finite and positive")
    transform_size = values.size if nfft is None else nfft
    if isinstance(transform_size, bool) or not isinstance(transform_size, int):
        raise ValueError("nfft must be an integer")
    if transform_size < values.size:
        raise ValueError("nfft cannot be shorter than the signal")
    if scaling not in {"density", "spectrum"}:
        raise ValueError("scaling must be 'density' or 'spectrum'")
    weights = make_window(window, values.size)
    if detrend:
        values = values - np.mean(values)
    if one_sided is None:
        one_sided = real_input
    if one_sided and not real_input:
        raise ValueError("one-sided output requires real-valued input")
    transform = np.fft.rfft if one_sided else np.fft.fft
    spectrum = transform(values * weights, n=transform_size)
    if scaling == "density":
        denominator = sample_rate_hz * float(np.sum(weights**2))
    else:
        denominator = abs(float(np.sum(weights))) ** 2
        if np.isclose(denominator, 0.0):
            raise ValueError("spectrum scaling is undefined for a zero-sum window")
    power = np.abs(spectrum) ** 2 / denominator
    if one_sided:
        if transform_size % 2 == 0:
            power[1:-1] *= 2.0
        else:
            power[1:] *= 2.0
        frequencies = np.fft.rfftfreq(transform_size, d=1.0 / sample_rate_hz)
    else:
        frequencies = np.fft.fftfreq(transform_size, d=1.0 / sample_rate_hz)
    return frequencies.astype(np.float64), power.astype(np.float64)


def welch_psd(
    signal: ArrayLike,
    sample_rate_hz: float,
    *,
    nperseg: int,
    noverlap: int | None = None,
    window: Window | ArrayLike = "hann",
    nfft: int | None = None,
    detrend: bool = True,
    scaling: Scaling = "density",
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Estimate PSD by averaging modified periodograms of overlapping segments."""
    values = _signal_1d(signal)
    if isinstance(nperseg, bool) or not isinstance(nperseg, int):
        raise ValueError("nperseg must be an integer")
    if not 1 <= nperseg <= values.size:
        raise ValueError("nperseg must be between one and signal length")
    overlap = nperseg // 2 if noverlap is None else noverlap
    if isinstance(overlap, bool) or not isinstance(overlap, int):
        raise ValueError("noverlap must be an integer")
    if not 0 <= overlap < nperseg:
        raise ValueError("noverlap must satisfy 0 <= noverlap < nperseg")
    step = nperseg - overlap
    estimates = []
    frequencies = None
    for start in range(0, values.size - nperseg + 1, step):
        frequencies, estimate = periodogram(
            values[start : start + nperseg],
            sample_rate_hz,
            window=window,
            nfft=nfft,
            detrend=detrend,
            scaling=scaling,
        )
        estimates.append(estimate)
    if not estimates or frequencies is None:
        raise ValueError("no complete segments available")
    return frequencies, np.mean(np.stack(estimates), axis=0)
