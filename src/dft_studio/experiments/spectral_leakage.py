"""CUDA synthetic off-bin sinusoid experiment for spectral-leakage visualization."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy


@dataclass(frozen=True)
class SpectralLeakageResult:
    sample_rate_hz: float
    sample_count: int
    observation_time_s: float
    tone_frequency_hz: float
    original_bin_spacing_hz: float
    zero_padded_bin_spacing_hz: float
    time_s: NDArray[np.float64]
    signal: NDArray[np.float64]
    boxcar_frequency_hz: NDArray[np.float64]
    boxcar_magnitude: NDArray[np.float64]
    hann_frequency_hz: NDArray[np.float64]
    hann_magnitude: NDArray[np.float64]
    padded_frequency_hz: NDArray[np.float64]
    padded_magnitude: NDArray[np.float64]


def run_spectral_leakage_experiment(
    *,
    sample_rate_hz: float = 1024.0,
    sample_count: int = 128,
    bin_index: float = 10.25,
    zero_padding_factor: int = 8,
) -> SpectralLeakageResult:
    """Generate the off-bin sinusoid and all DFT variants on CUDA."""
    if not np.isfinite(sample_rate_hz) or sample_rate_hz <= 0:
        raise ValueError("sample_rate_hz must be finite and positive")
    if isinstance(sample_count, bool) or not isinstance(sample_count, int) or sample_count < 2:
        raise ValueError("sample_count must be an integer greater than one")
    if not np.isfinite(bin_index) or not 0 < bin_index < sample_count / 2:
        raise ValueError("bin_index must lie strictly between DC and Nyquist")
    if (
        isinstance(zero_padding_factor, bool)
        or not isinstance(zero_padding_factor, int)
        or zero_padding_factor < 1
    ):
        raise ValueError("zero_padding_factor must be a positive integer")

    torch = get_torch()
    device = get_device()
    time = torch.arange(sample_count, dtype=torch.float64, device=device) / sample_rate_hz
    tone_hz = bin_index * sample_rate_hz / sample_count
    signal = torch.cos(2.0 * torch.pi * tone_hz * time)
    padded_size = sample_count * zero_padding_factor

    boxcar = torch.ones(sample_count, dtype=torch.float64, device=device)
    hann = (
        torch.hann_window(
            sample_count,
            periodic=False,
            dtype=torch.float64,
            device=device,
        )
        if sample_count > 1
        else boxcar
    )
    boxcar_spectrum = torch.fft.rfft(signal * boxcar)
    hann_spectrum = torch.fft.rfft(signal * hann)
    padded_spectrum = torch.fft.rfft(signal * boxcar, n=padded_size)
    box_f = torch.fft.rfftfreq(
        sample_count,
        d=1.0 / sample_rate_hz,
        dtype=torch.float64,
        device=device,
    )
    padded_f = torch.fft.rfftfreq(
        padded_size,
        d=1.0 / sample_rate_hz,
        dtype=torch.float64,
        device=device,
    )

    return SpectralLeakageResult(
        sample_rate_hz=sample_rate_hz,
        sample_count=sample_count,
        observation_time_s=sample_count / sample_rate_hz,
        tone_frequency_hz=tone_hz,
        original_bin_spacing_hz=sample_rate_hz / sample_count,
        zero_padded_bin_spacing_hz=sample_rate_hz / padded_size,
        time_s=np.asarray(to_numpy(time), dtype=np.float64),
        signal=np.asarray(to_numpy(signal), dtype=np.float64),
        boxcar_frequency_hz=np.asarray(to_numpy(box_f), dtype=np.float64),
        boxcar_magnitude=np.asarray(to_numpy(boxcar_spectrum.abs()), dtype=np.float64),
        hann_frequency_hz=np.asarray(to_numpy(box_f), dtype=np.float64),
        hann_magnitude=np.asarray(to_numpy(hann_spectrum.abs()), dtype=np.float64),
        padded_frequency_hz=np.asarray(to_numpy(padded_f), dtype=np.float64),
        padded_magnitude=np.asarray(to_numpy(padded_spectrum.abs()), dtype=np.float64),
    )
