"""GPU-accelerated periodogram and Welch PSD estimators.

Window construction, FFTs, power scaling and segment averaging execute on the
configured PyTorch device. Public results remain NumPy arrays for API stability.
"""

from __future__ import annotations

from typing import Literal

import numpy as np
from numpy.typing import ArrayLike, NDArray

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy

Window = Literal["boxcar", "rectangular", "hann", "hamming"]
Scaling = Literal["density", "spectrum"]


def make_window(window: Window | ArrayLike, size: int) -> NDArray[np.float64]:
    if isinstance(size, bool) or not isinstance(size, int) or size < 1:
        raise ValueError("size must be a positive integer")
    torch = get_torch()
    device = get_device()
    if isinstance(window, str):
        if window in {"boxcar", "rectangular"}:
            values = torch.ones(size, dtype=torch.float64, device=device)
        elif window == "hann":
            values = (
                torch.hann_window(size, periodic=False, dtype=torch.float64, device=device)
                if size > 1
                else torch.ones(1, dtype=torch.float64, device=device)
            )
        elif window == "hamming":
            values = (
                torch.hamming_window(size, periodic=False, dtype=torch.float64, device=device)
                if size > 1
                else torch.ones(1, dtype=torch.float64, device=device)
            )
        else:
            raise ValueError(f"unsupported window: {window}")
    else:
        raw = np.asarray(window, dtype=np.float64)
        if raw.ndim != 1 or raw.size != size or not np.all(np.isfinite(raw)):
            raise ValueError("custom window must be finite, one-dimensional and match size")
        values = torch.as_tensor(raw, dtype=torch.float64, device=device)
    return np.asarray(to_numpy(values), dtype=np.float64)


def _signal_1d(signal: ArrayLike) -> NDArray[np.generic]:
    values = np.asarray(signal)
    if values.ndim != 1 or values.size == 0 or not np.all(np.isfinite(values)):
        raise ValueError("signal must be a nonempty finite one-dimensional sequence")
    return values


def _torch_periodogram(
    values,
    weights,
    sample_rate_hz: float,
    *,
    nfft: int,
    detrend: bool,
    scaling: Scaling,
    one_sided: bool,
):
    torch = get_torch()
    real_input = not values.is_complex()
    if one_sided and not real_input:
        raise ValueError("one-sided output requires real-valued input")
    if detrend:
        values = values - values.mean(dim=-1, keepdim=True)
    spectrum_input = values * weights
    spectrum = (
        torch.fft.rfft(spectrum_input, n=nfft, dim=-1)
        if one_sided
        else torch.fft.fft(spectrum_input, n=nfft, dim=-1)
    )
    if scaling == "density":
        denominator = sample_rate_hz * torch.sum(weights.square())
    else:
        denominator = torch.sum(weights).abs().square()
        if torch.isclose(denominator, torch.zeros_like(denominator)):
            raise ValueError("spectrum scaling is undefined for a zero-sum window")
    power = spectrum.abs().square() / denominator
    if one_sided:
        if nfft % 2 == 0:
            if nfft > 2:
                power[..., 1:-1] *= 2.0
        elif nfft > 1:
            power[..., 1:] *= 2.0
        frequencies = torch.fft.rfftfreq(
            nfft, d=1.0 / sample_rate_hz, dtype=torch.float64, device=values.device
        )
    else:
        frequencies = torch.fft.fftfreq(
            nfft, d=1.0 / sample_rate_hz, dtype=torch.float64, device=values.device
        )
    return frequencies, power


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
    """Return frequencies and PSD/spectrum values calculated on CUDA by default."""
    original = _signal_1d(signal)
    real_input = np.isrealobj(original)
    if not np.isfinite(sample_rate_hz) or sample_rate_hz <= 0:
        raise ValueError("sample_rate_hz must be finite and positive")
    transform_size = original.size if nfft is None else nfft
    if isinstance(transform_size, bool) or not isinstance(transform_size, int):
        raise ValueError("nfft must be an integer")
    if transform_size < original.size:
        raise ValueError("nfft cannot be shorter than the signal")
    if scaling not in {"density", "spectrum"}:
        raise ValueError("scaling must be 'density' or 'spectrum'")
    if one_sided is None:
        one_sided = real_input
    if one_sided and not real_input:
        raise ValueError("one-sided output requires real-valued input")
    torch = get_torch()
    device = get_device()
    dtype = torch.float64 if real_input else torch.complex128
    values = torch.as_tensor(original, dtype=dtype, device=device)
    weights = torch.as_tensor(
        make_window(window, original.size),
        dtype=torch.float64,
        device=device,
    )
    frequencies, power = _torch_periodogram(
        values,
        weights,
        sample_rate_hz,
        nfft=transform_size,
        detrend=detrend,
        scaling=scaling,
        one_sided=bool(one_sided),
    )
    return (
        np.asarray(to_numpy(frequencies), dtype=np.float64),
        np.asarray(to_numpy(power), dtype=np.float64),
    )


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
    """Estimate PSD from overlapping segments in one batched accelerator FFT."""
    original = _signal_1d(signal)
    if not np.isfinite(sample_rate_hz) or sample_rate_hz <= 0:
        raise ValueError("sample_rate_hz must be finite and positive")
    if isinstance(nperseg, bool) or not isinstance(nperseg, int):
        raise ValueError("nperseg must be an integer")
    if not 1 <= nperseg <= original.size:
        raise ValueError("nperseg must be between one and signal length")
    overlap = nperseg // 2 if noverlap is None else noverlap
    if isinstance(overlap, bool) or not isinstance(overlap, int):
        raise ValueError("noverlap must be an integer")
    if not 0 <= overlap < nperseg:
        raise ValueError("noverlap must satisfy 0 <= noverlap < nperseg")
    transform_size = nperseg if nfft is None else nfft
    if isinstance(transform_size, bool) or not isinstance(transform_size, int):
        raise ValueError("nfft must be an integer")
    if transform_size < nperseg:
        raise ValueError("nfft cannot be shorter than each segment")
    if scaling not in {"density", "spectrum"}:
        raise ValueError("scaling must be 'density' or 'spectrum'")

    torch = get_torch()
    device = get_device()
    real_input = np.isrealobj(original)
    dtype = torch.float64 if real_input else torch.complex128
    values = torch.as_tensor(original, dtype=dtype, device=device)
    weights = torch.as_tensor(make_window(window, nperseg), dtype=torch.float64, device=device)
    segments = values.unfold(0, nperseg, nperseg - overlap)
    frequencies, estimates = _torch_periodogram(
        segments,
        weights,
        sample_rate_hz,
        nfft=transform_size,
        detrend=detrend,
        scaling=scaling,
        one_sided=real_input,
    )
    averaged = estimates.mean(dim=0)
    return (
        np.asarray(to_numpy(frequencies), dtype=np.float64),
        np.asarray(to_numpy(averaged), dtype=np.float64),
    )
