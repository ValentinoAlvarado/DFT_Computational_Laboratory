"""Synthetic off-bin sinusoid experiment for spectral-leakage visualization."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from dft_studio.signals.fourier.dft import frequency_bins
from dft_studio.signals.fourier.spectral import make_window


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
    """Generate S1 data; padding changes the DFT grid, not observation duration."""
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

    time = np.arange(sample_count, dtype=np.float64) / sample_rate_hz
    tone_hz = bin_index * sample_rate_hz / sample_count
    signal = np.cos(2.0 * np.pi * tone_hz * time)
    padded_size = sample_count * zero_padding_factor

    boxcar = make_window("boxcar", sample_count)
    hann = make_window("hann", sample_count)
    boxcar_spectrum = np.fft.rfft(signal * boxcar)
    hann_spectrum = np.fft.rfft(signal * hann)
    padded_spectrum = np.fft.rfft(signal * boxcar, n=padded_size)

    box_f = frequency_bins(sample_count, sample_rate_hz)[: sample_count // 2 + 1]
    padded_f = np.fft.rfftfreq(padded_size, d=1.0 / sample_rate_hz)
    return SpectralLeakageResult(
        sample_rate_hz=sample_rate_hz,
        sample_count=sample_count,
        observation_time_s=sample_count / sample_rate_hz,
        tone_frequency_hz=tone_hz,
        original_bin_spacing_hz=sample_rate_hz / sample_count,
        zero_padded_bin_spacing_hz=sample_rate_hz / padded_size,
        time_s=time,
        signal=signal,
        boxcar_frequency_hz=box_f,
        boxcar_magnitude=np.abs(boxcar_spectrum),
        hann_frequency_hz=box_f,
        hann_magnitude=np.abs(hann_spectrum),
        padded_frequency_hz=padded_f,
        padded_magnitude=np.abs(padded_spectrum),
    )
