"""Reproducible S1 experiments for film scene 11.

The module deliberately separates synthetic demonstrations from publication metrics.
Nothing in this module is a reproduction of a clinical, MRI, SAR, or THz dataset.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
from numpy.typing import ArrayLike, NDArray

FloatArray = NDArray[np.float64]
ComplexArray = NDArray[np.complex128]
BoolArray = NDArray[np.bool_]


@dataclass(frozen=True)
class OneBitWelchResult:
    frequency_hz: FloatArray
    binary_psd_corrected: FloatArray
    float_reference_psd: FloatArray
    binary_sequence: NDArray[np.int8]
    input_signal: FloatArray
    dither: FloatArray
    switch_indices: NDArray[np.int64]
    spectral_correlation: float
    lag_zero_correction: float


@dataclass(frozen=True)
class KSpaceAliasingResult:
    image: FloatArray
    kspace: ComplexArray
    sampling_mask: BoolArray
    undersampled_kspace: ComplexArray
    folded_image: ComplexArray
    expected_folded_image: FloatArray
    acceleration: int
    max_foldover_error: float


@dataclass(frozen=True)
class FresnelIFDResult:
    source_image: FloatArray
    diffracted_image: ComplexArray
    recovered_image: ComplexArray
    frequency_x: FloatArray
    frequency_y: FloatArray
    transfer_function: ComplexArray
    nmse_before: float
    nmse_after: float
    wavelength_m: float
    distance_m: float


def _validate_positive_finite(value: float, name: str) -> None:
    if not np.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be finite and positive")


def _pink_noise(rng: np.random.Generator, size: int) -> FloatArray:
    """Return unit-variance deterministic 1/f-shaped real noise."""
    white = rng.standard_normal(size)
    spectrum = np.fft.rfft(white)
    frequencies = np.fft.rfftfreq(size)
    shaping = np.ones_like(frequencies)
    shaping[1:] = 1.0 / np.sqrt(frequencies[1:])
    spectrum *= shaping
    noise = np.fft.irfft(spectrum, n=size)
    standard_deviation = float(np.std(noise))
    if standard_deviation <= np.finfo(float).eps:
        return np.zeros(size, dtype=np.float64)
    return np.asarray((noise - np.mean(noise)) / standard_deviation, dtype=np.float64)


def _mainlobe_3db_width(
    sample_rate_hz: float,
    sample_count: int,
    tone_frequency_hz: float,
    *,
    oversampling: int = 128,
) -> float:
    """Measure the -3 dB width from a dense DTFT grid, not the padded DFT grid."""
    time = np.arange(sample_count, dtype=np.float64) / sample_rate_hz
    signal = np.exp(2j * np.pi * tone_frequency_hz * time)
    dense_size = max(16_384, oversampling * sample_count)
    spectrum = np.fft.fft(signal, n=dense_size)
    frequency = np.fft.fftfreq(dense_size, d=1.0 / sample_rate_hz)
    positive = (frequency >= 0) & (frequency < sample_rate_hz / 2)
    frequency = frequency[positive]
    magnitude = np.abs(spectrum[positive])
    peak_index = int(np.argmax(magnitude))
    threshold = magnitude[peak_index] / np.sqrt(2.0)
    left = peak_index
    right = peak_index
    while left > 0 and magnitude[left] >= threshold:
        left -= 1
    while right < magnitude.size - 1 and magnitude[right] >= threshold:
        right += 1
    if left == peak_index or right == peak_index:
        raise RuntimeError("Could not bracket the -3 dB mainlobe crossings")
    return float(frequency[right] - frequency[left])


def ssvep_zero_padding_psd(
    fs: float,
    duration: float,
    m_fft: int,
    freqs: list[float],
) -> dict[str, Any]:
    """Generate 9-channel S1 EEG-like signals and compare native/padded FFT grids.

    The native DFT uses N=round(fs*duration). The padded transform uses m_fft.
    The output keeps both grids and reports a -3 dB width estimated from an
    independently oversampled DTFT, so display interpolation is not mistaken
    for physical resolution.
    """
    _validate_positive_finite(fs, "fs")
    _validate_positive_finite(duration, "duration")
    if isinstance(m_fft, bool) or not isinstance(m_fft, int):
        raise ValueError("m_fft must be an integer")
    if not freqs or any(not np.isfinite(f) or f <= 0 or f >= fs / 2 for f in freqs):
        raise ValueError("freqs must contain valid frequencies below Nyquist")

    sample_count = int(round(fs * duration))
    if sample_count < 8:
        raise ValueError("duration must provide at least eight samples")
    if m_fft < sample_count:
        raise ValueError("m_fft cannot be shorter than the observation record")

    rng = np.random.default_rng(202611)
    time = np.arange(sample_count, dtype=np.float64) / fs
    channel_phase = np.linspace(-0.7, 0.7, 9)
    channel_gain = np.linspace(0.82, 1.18, 9)
    signals = np.empty((len(freqs), 9, sample_count), dtype=np.float64)
    psd_native = np.empty((len(freqs), 9, sample_count // 2 + 1), dtype=np.float64)
    psd_padded = np.empty((len(freqs), 9, m_fft // 2 + 1), dtype=np.float64)

    for class_index, tone_hz in enumerate(freqs):
        for channel in range(9):
            phase = channel_phase[channel]
            fundamental = np.sin(2 * np.pi * tone_hz * time + phase)
            harmonic = 0.24 * np.sin(4 * np.pi * tone_hz * time + 0.35 * phase)
            white = rng.standard_normal(sample_count)
            pink = _pink_noise(rng, sample_count)
            noise = 0.22 * white + 0.16 * pink
            signal = channel_gain[channel] * (fundamental + harmonic) + noise
            signal = signal - np.mean(signal)
            signals[class_index, channel] = signal
            native = np.fft.rfft(signal, n=sample_count)
            padded = np.fft.rfft(signal, n=m_fft)
            psd_native[class_index, channel] = np.abs(native) ** 2 / sample_count
            psd_padded[class_index, channel] = np.abs(padded) ** 2 / sample_count

    frequency_native = np.fft.rfftfreq(sample_count, d=1.0 / fs)
    frequency_padded = np.fft.rfftfreq(m_fft, d=1.0 / fs)
    peaks_native = frequency_native[np.argmax(psd_native, axis=-1)]
    peaks_padded = frequency_padded[np.argmax(psd_padded, axis=-1)]
    mean_psd_native = np.mean(psd_native, axis=1)
    mean_psd_padded = np.mean(psd_padded, axis=1)
    mean_peak_native = frequency_native[np.argmax(mean_psd_native, axis=-1)]
    mean_peak_padded = frequency_padded[np.argmax(mean_psd_padded, axis=-1)]
    # A separate dense DTFT measurement prevents M-dependent grid quantization.
    mainlobe_widths = np.asarray(
        [
            _mainlobe_3db_width(fs, sample_count, float(frequency))
            for frequency in freqs
        ],
        dtype=np.float64,
    )
    return {
        "evidence": "S1 - synthetic EEG-like signals; not a clinical recording",
        "sample_rate_hz": float(fs),
        "duration_s": float(duration),
        "sample_count": sample_count,
        "channel_names": (
            "Pz", "PO5", "PO3", "POz", "PO4", "PO6", "O1", "Oz", "O2"
        ),
        "stimulus_frequencies_hz": np.asarray(freqs, dtype=np.float64),
        "time_s": time,
        "signals": signals,
        "frequency_native_hz": frequency_native,
        "psd_native": psd_native,
        "frequency_padded_hz": frequency_padded,
        "psd_padded": psd_padded,
        "mean_psd_native": mean_psd_native,
        "mean_psd_padded": mean_psd_padded,
        "native_peak_frequency_hz": peaks_native,
        "padded_peak_frequency_hz": peaks_padded,
        "mean_peak_native_hz": mean_peak_native,
        "mean_peak_padded_hz": mean_peak_padded,
        "native_grid_spacing_hz": fs / sample_count,
        "padded_grid_spacing_hz": fs / m_fft,
        "mainlobe_3db_width_hz": mainlobe_widths,
        "mainlobe_width_reference": "dense DTFT of a rectangularly windowed tone",
        "physical_resolution_changed": False,
    }


def _welch_one_sided(
    values: FloatArray,
    sample_rate_hz: float,
    nperseg: int,
) -> tuple[FloatArray, FloatArray, int]:
    if values.ndim != 1 or values.size < nperseg or nperseg < 8:
        raise ValueError("values must be 1-D and contain at least nperseg >= 8 samples")
    window = np.hanning(nperseg)
    window_energy = float(np.sum(window**2))
    if window_energy <= 0:
        raise ValueError("window energy must be positive")
    step = nperseg  # K=32 non-overlapping segments in the scene experiment.
    spectra: list[FloatArray] = []
    starts = range(0, values.size - nperseg + 1, step)
    count = 0
    for start in starts:
        segment = values[start : start + nperseg]
        segment = segment - np.mean(segment)
        transform = np.fft.rfft(segment * window)
        power = np.abs(transform) ** 2 / (sample_rate_hz * window_energy)
        if nperseg % 2 == 0:
            power[1:-1] *= 2.0
        else:
            power[1:] *= 2.0
        spectra.append(np.asarray(power, dtype=np.float64))
        count += 1
    if count == 0:
        raise ValueError("no complete Welch segment")
    average = np.mean(np.stack(spectra), axis=0)
    frequency = np.fft.rfftfreq(nperseg, d=1.0 / sample_rate_hz)
    return frequency, average, count


def binary_stochastic_welch_psd(
    x: ArrayLike,
    a_bound: float,
    nperseg: int,
    seed: int,
    sample_rate_hz: float = 250.0,
) -> tuple[FloatArray, FloatArray, FloatArray]:
    """Quantize with independent uniform dither and return lag-zero corrected PSD.

    The correction subtracts the *known synthetic conditional quantization variance*
    from the zero-lag term. This is an oracle correction for the controlled S1
    experiment, not an assertion that a physical one-bit instrument knows x[n].
    """
    values = np.asarray(x, dtype=np.float64)
    if values.ndim != 1 or values.size == 0 or not np.all(np.isfinite(values)):
        raise ValueError("x must be a nonempty finite one-dimensional array")
    _validate_positive_finite(a_bound, "a_bound")
    _validate_positive_finite(sample_rate_hz, "sample_rate_hz")
    if isinstance(nperseg, bool) or not isinstance(nperseg, int) or nperseg < 8:
        raise ValueError("nperseg must be an integer >= 8")
    if values.size < nperseg:
        raise ValueError("x must be at least nperseg samples long")
    if np.max(np.abs(values)) > a_bound + 1e-12:
        raise ValueError("x must satisfy |x[n]| <= a_bound")

    rng = np.random.default_rng(seed)
    dither = rng.uniform(-a_bound, a_bound, size=values.size)
    binary = np.where(values + dither >= 0.0, 1, -1).astype(np.int8)
    frequency, raw_psd, segment_count = _welch_one_sided(
        binary.astype(np.float64), sample_rate_hz, nperseg
    )
    ref_frequency, reference_psd, ref_count = _welch_one_sided(
        values / a_bound, sample_rate_hz, nperseg
    )
    if segment_count != ref_count or not np.array_equal(frequency, ref_frequency):
        raise RuntimeError("binary and reference Welch grids must be identical")

    conditional_variance = 1.0 - (values / a_bound) ** 2
    mean_conditional_variance = float(np.mean(conditional_variance))
    # A white zero-lag contribution has one-sided PSD 2*sigma_q^2/fs,
    # with the usual undoubled DC and Nyquist endpoints.
    correction = np.full_like(
        raw_psd, 2.0 * mean_conditional_variance / sample_rate_hz
    )
    correction[0] *= 0.5
    if nperseg % 2 == 0:
        correction[-1] *= 0.5
    corrected = np.maximum(raw_psd - correction, 0.0)
    return frequency, corrected, reference_psd


def run_one_bit_welch_experiment(
    *, sample_rate_hz: float = 250.0, nperseg: int = 256, segment_count: int = 32,
    seed: int = 11,
) -> OneBitWelchResult:
    """Create a bounded low-SNR broadband-plus-two-tone S1 sequence."""
    _validate_positive_finite(sample_rate_hz, "sample_rate_hz")
    if isinstance(segment_count, bool) or not isinstance(segment_count, int) or segment_count < 2:
        raise ValueError("segment_count must be an integer >= 2")
    if isinstance(nperseg, bool) or not isinstance(nperseg, int) or nperseg < 8:
        raise ValueError("nperseg must be an integer >= 8")
    rng = np.random.default_rng(seed)
    count = nperseg * segment_count
    time = np.arange(count, dtype=np.float64) / sample_rate_hz
    broadband = rng.standard_normal(count)
    broadband = np.convolve(broadband, np.array([0.25, 0.5, 0.25]), mode="same")
    broadband /= max(float(np.max(np.abs(broadband))), np.finfo(float).eps)
    tones = 0.28 * np.sin(2 * np.pi * 17.0 * time) + 0.20 * np.sin(
        2 * np.pi * 31.0 * time + 0.3
    )
    signal = 0.40 * broadband + tones
    signal *= 0.92 / max(float(np.max(np.abs(signal))), np.finfo(float).eps)
    frequency, corrected, reference = binary_stochastic_welch_psd(
        signal, 1.0, nperseg, seed + 1, sample_rate_hz
    )
    correlation = float(np.corrcoef(corrected, reference)[0, 1])
    if not np.isfinite(correlation):
        correlation = 0.0
    dither_rng = np.random.default_rng(seed + 1)
    dither = dither_rng.uniform(-1.0, 1.0, count)
    binary = np.where(signal + dither >= 0.0, 1, -1).astype(np.int8)
    switches = np.flatnonzero(np.diff(binary) != 0).astype(np.int64) + 1
    correction = float(np.mean(1.0 - signal**2))
    return OneBitWelchResult(
        frequency_hz=frequency,
        binary_psd_corrected=corrected,
        float_reference_psd=reference,
        binary_sequence=binary,
        input_signal=np.asarray(signal, dtype=np.float64),
        dither=dither,
        switch_indices=switches,
        spectral_correlation=correlation,
        lag_zero_correction=correction,
    )


def binary_dft_from_switch_events(binary: ArrayLike) -> ComplexArray:
    """Reconstruct a binary sequence's DFT using only switch-event updates.

    A sign change at sample t_i contributes +/-2 times the precomputed suffix
    of the complex exponential basis. The identity is exact up to round-off.
    """
    values = np.asarray(binary)
    if values.ndim != 1 or values.size == 0:
        raise ValueError("binary must be a nonempty one-dimensional sequence")
    if not np.all(np.isin(values, (-1, 1))):
        raise ValueError("binary values must be exactly -1 or +1")
    values = values.astype(np.int8, copy=False)
    size = values.size
    basis = np.exp(-2j * np.pi * np.outer(np.arange(size), np.arange(size)) / size)
    suffix = np.cumsum(basis[::-1, :], axis=0)[::-1, :]
    spectrum = values[0] * np.sum(basis, axis=0)
    switches = np.flatnonzero(np.diff(values) != 0) + 1
    for index in switches:
        delta = int(values[index]) - int(values[index - 1])
        spectrum += delta * suffix[index]
    return np.asarray(spectrum, dtype=np.complex128)


def make_brain_phantom(shape: tuple[int, int] = (128, 128)) -> FloatArray:
    """Create a deterministic 2-D elliptical brain-like phantom (S1 only)."""
    if len(shape) != 2 or min(shape) < 16:
        raise ValueError("shape must contain two dimensions >= 16")
    rows, cols = shape
    y, x = np.mgrid[-1.0:1.0:complex(rows), -1.0:1.0:complex(cols)]
    outer = (x / 0.88) ** 2 + (y / 0.96) ** 2 <= 1.0
    white_matter = (x / 0.72) ** 2 + (y / 0.82) ** 2 <= 1.0
    phantom = 0.12 * outer.astype(float) + 0.34 * white_matter.astype(float)
    for cx, cy, sx, sy, amplitude in (
        (-0.28, 0.10, 0.12, 0.22, 0.75),
        (0.28, 0.10, 0.12, 0.22, 0.75),
        (0.0, -0.32, 0.38, 0.09, 0.38),
        (-0.18, 0.52, 0.12, 0.08, 0.32),
        (0.18, 0.52, 0.12, 0.08, 0.32),
    ):
        phantom += amplitude * np.exp(
            -0.5 * (((x - cx) / sx) ** 2 + ((y - cy) / sy) ** 2)
        )
    phantom *= outer
    maximum = float(np.max(phantom))
    if maximum > 0:
        phantom /= maximum
    return np.asarray(phantom, dtype=np.float64)


def kspace_subsampling_aliasing_demo(
    shape: tuple[int, int], accel: int
) -> dict[str, Any]:
    """Subsample equally spaced k-space rows and verify exact fold-over replicas."""
    if len(shape) != 2 or any(isinstance(v, bool) or not isinstance(v, int) for v in shape):
        raise ValueError("shape must contain two integer dimensions")
    if min(shape) < 16:
        raise ValueError("shape dimensions must be >= 16")
    if isinstance(accel, bool) or not isinstance(accel, int) or accel < 2:
        raise ValueError("accel must be an integer >= 2")
    if shape[0] % accel:
        raise ValueError("the first image dimension must be divisible by accel")

    image = make_brain_phantom(shape)
    kspace = np.fft.fft2(image)
    mask = np.zeros(shape, dtype=bool)
    mask[::accel, :] = True
    undersampled = np.where(mask, kspace, 0.0)
    folded = np.fft.ifft2(undersampled)
    expected = np.zeros(shape, dtype=np.float64)
    shift = shape[0] // accel
    for replica in range(accel):
        expected += np.roll(image, shift=-replica * shift, axis=0) / accel
    error = float(np.max(np.abs(folded - expected)))
    return {
        "evidence": "S1 - synthetic phantom; not patient or scanner data",
        "image": image,
        "kspace": kspace,
        "sampling_mask": mask,
        "undersampled_kspace": undersampled,
        "folded_image": folded,
        "expected_folded_image": expected,
        "acceleration": accel,
        "max_foldover_error": error,
        "foldover_shift_pixels": shift,
    }


def bayesian_kspace_interpolation_demo(
    shape: tuple[int, int] = (32, 32),
    *,
    accel: int = 4,
    length_scale: float = 0.15,
    noise_variance: float = 1e-5,
) -> dict[str, Any]:
    """Interpolate missing k-space rows with a periodic Gaussian-process prior (S1).

    This compact controlled example is not BGRAPPA. It makes the Bayesian
    conditioning step explicit: a periodic RBF covariance models smoothness
    across the phase-encode coordinate; observed rows are retained exactly.
    """
    if len(shape) != 2 or any(
        isinstance(value, bool) or not isinstance(value, int) for value in shape
    ):
        raise ValueError("shape must contain two integer dimensions")
    rows, columns = shape
    if min(rows, columns) < 16 or rows % accel:
        raise ValueError("shape must be >= 16 and rows divisible by accel")
    if isinstance(accel, bool) or not isinstance(accel, int) or accel < 2:
        raise ValueError("accel must be an integer >= 2")
    _validate_positive_finite(length_scale, "length_scale")
    _validate_positive_finite(noise_variance, "noise_variance")

    image = make_brain_phantom(shape)
    full_kspace = np.fft.fftshift(np.fft.fft2(image))
    observed_rows = np.arange(0, rows, accel, dtype=np.int64)
    coordinate = np.fft.fftshift(np.fft.fftfreq(rows))
    observed_coordinate = coordinate[observed_rows]

    def covariance(first: FloatArray, second: FloatArray) -> FloatArray:
        difference = first[:, None] - second[None, :]
        periodic_distance = np.sin(np.pi * difference)
        return np.exp(-2.0 * periodic_distance**2 / length_scale**2)

    prior_observed = covariance(observed_coordinate, observed_coordinate)
    prior_all = covariance(coordinate, observed_coordinate)
    regularized = prior_observed + noise_variance * np.eye(observed_rows.size)
    observed_values = full_kspace[observed_rows, :]
    posterior_kspace = prior_all @ np.linalg.solve(regularized, observed_values)
    posterior_kspace[observed_rows, :] = observed_values

    sampling_mask = np.zeros(shape, dtype=bool)
    sampling_mask[observed_rows, :] = True
    zero_filled_kspace = np.where(sampling_mask, full_kspace, 0.0)
    posterior_image = np.fft.ifft2(np.fft.ifftshift(posterior_kspace)).real
    zero_filled_image = (
        np.fft.ifft2(np.fft.ifftshift(zero_filled_kspace)).real * accel
    )
    denominator = float(np.sum(image**2))
    posterior_nmse = float(np.sum((posterior_image - image) ** 2) / denominator)
    zero_filled_nmse = float(np.sum((zero_filled_image - image) ** 2) / denominator)
    return {
        "evidence": "S1 - Gaussian-process k-space interpolation on a synthetic phantom; not BGRAPPA",
        "image": image,
        "full_kspace": full_kspace,
        "sampling_mask": sampling_mask,
        "posterior_kspace": posterior_kspace,
        "posterior_image": np.asarray(posterior_image, dtype=np.float64),
        "zero_filled_image": np.asarray(zero_filled_image, dtype=np.float64),
        "acceleration": accel,
        "length_scale": float(length_scale),
        "noise_variance": float(noise_variance),
        "posterior_nmse": posterior_nmse,
        "zero_filled_nmse": zero_filled_nmse,
        "observed_rows_preserved": bool(
            np.array_equal(posterior_kspace[observed_rows, :], observed_values)
        ),
    }


def complex_to_real_block_matrix(matrix: ArrayLike) -> FloatArray:
    """Represent complex multiplication as a real 2×2 block operator."""
    values = np.asarray(matrix, dtype=np.complex128)
    if values.ndim != 2 or not np.all(np.isfinite(values)):
        raise ValueError("matrix must be a finite two-dimensional complex array")
    real = values.real
    imag = values.imag
    return np.block([[real, -imag], [imag, real]]).astype(np.float64)


def bayesian_ridge_posterior(
    design: ArrayLike,
    observations: ArrayLike,
    *,
    prior_precision: float = 1.0,
    noise_precision: float = 1.0,
) -> tuple[FloatArray, FloatArray]:
    """Compute Gaussian linear-model posterior mean and covariance (S1 primitive)."""
    matrix = np.asarray(design, dtype=np.float64)
    target = np.asarray(observations, dtype=np.float64)
    _validate_positive_finite(prior_precision, "prior_precision")
    _validate_positive_finite(noise_precision, "noise_precision")
    if matrix.ndim != 2 or target.ndim != 1 or matrix.shape[0] != target.size:
        raise ValueError("design and observations dimensions are incompatible")
    precision = prior_precision * np.eye(matrix.shape[1]) + noise_precision * (
        matrix.T @ matrix
    )
    covariance = np.linalg.inv(precision)
    mean = noise_precision * covariance @ matrix.T @ target
    return np.asarray(mean), np.asarray(covariance)


def voronoi_uv_partition(
    *, layout: str = "y", grid_size: int = 96, seed: int = 7
) -> dict[str, Any]:
    """Rasterized S1 Voronoi partition for a synthetic uv sampling layout."""
    if layout not in {"y", "random"}:
        raise ValueError("layout must be 'y' or 'random'")
    if isinstance(grid_size, bool) or not isinstance(grid_size, int) or grid_size < 16:
        raise ValueError("grid_size must be an integer >= 16")
    if layout == "y":
        radius = np.linspace(0.08, 0.92, 14)
        sites = []
        for angle in (np.pi / 2, np.pi / 2 + 2 * np.pi / 3, np.pi / 2 + 4 * np.pi / 3):
            sites.extend(np.column_stack((radius * np.cos(angle), radius * np.sin(angle))))
        sites_array = np.asarray(sites, dtype=np.float64)
    else:
        rng = np.random.default_rng(seed)
        sites_array = rng.uniform(-0.92, 0.92, size=(42, 2))
    axis = np.linspace(-1.0, 1.0, grid_size)
    u, v = np.meshgrid(axis, axis)
    coordinates = np.column_stack((u.ravel(), v.ravel()))
    nearest = np.argmin(
        np.sum((coordinates[:, None, :] - sites_array[None, :, :]) ** 2, axis=-1), axis=1
    )
    labels = nearest.reshape(grid_size, grid_size)
    areas = np.bincount(nearest, minlength=sites_array.shape[0]).astype(np.float64)
    areas /= float(np.sum(areas))
    coefficient_of_variation = float(np.std(areas) / np.mean(areas))
    return {
        "evidence": "S1 - rasterized synthetic uv layout; not a NASR benchmark",
        "layout": layout,
        "sites_uv": sites_array,
        "voronoi_labels": labels,
        "cell_area_fractions": areas,
        "cell_area_cv": coefficient_of_variation,
    }


def _thz_letter_phantom(size: int = 32) -> FloatArray:
    """Rasterize T/H/Z letters on a small plate using deterministic line segments."""
    if size < 16:
        raise ValueError("size must be >= 16")
    image = np.zeros((size, size), dtype=np.float64)

    def line(x0: int, y0: int, x1: int, y1: int, width: int = 2) -> None:
        count = max(abs(x1 - x0), abs(y1 - y0), 1) * 4
        xs = np.rint(np.linspace(x0, x1, count)).astype(int)
        ys = np.rint(np.linspace(y0, y1, count)).astype(int)
        for x, y in zip(xs, ys, strict=True):
            image[max(0, y - width) : min(size, y + width + 1),
                  max(0, x - width) : min(size, x + width + 1)] = 1.0

    margin = size // 10
    third = size // 3
    # T
    line(margin, margin, third - 2, margin)
    line(third // 2 + margin // 2, margin, third // 2 + margin // 2, size - margin)
    # H
    x_left, x_right = third + 2, 2 * third - 2
    line(x_left, margin, x_left, size - margin)
    line(x_right, margin, x_right, size - margin)
    line(x_left, size // 2, x_right, size // 2)
    # Z
    x0, x1 = 2 * third + 2, size - margin
    line(x0, margin, x1, margin)
    line(x1, margin, x0, size - margin)
    line(x0, size - margin, x1, size - margin)
    return image


def fresnel_propagate(
    field: ArrayLike, *, wavelength_m: float, distance_m: float, pixel_pitch_m: float
) -> tuple[ComplexArray, ComplexArray, FloatArray, FloatArray]:
    """Propagate a 2-D scalar field with the paraxial Fresnel transfer function."""
    values = np.asarray(field, dtype=np.complex128)
    if values.ndim != 2 or min(values.shape) < 2:
        raise ValueError("field must be a two-dimensional array")
    _validate_positive_finite(wavelength_m, "wavelength_m")
    _validate_positive_finite(distance_m, "distance_m")
    _validate_positive_finite(pixel_pitch_m, "pixel_pitch_m")
    fy = np.fft.fftfreq(values.shape[0], d=pixel_pitch_m)
    fx = np.fft.fftfreq(values.shape[1], d=pixel_pitch_m)
    fx_grid, fy_grid = np.meshgrid(fx, fy)
    wavenumber = 2.0 * np.pi / wavelength_m
    transfer = np.exp(-1j * wavenumber * distance_m) * np.exp(
        -1j * np.pi * wavelength_m * distance_m * (fx_grid**2 + fy_grid**2)
    )
    propagated = np.fft.ifft2(np.fft.fft2(values) * transfer)
    return (
        np.asarray(propagated, dtype=np.complex128),
        np.asarray(transfer, dtype=np.complex128),
        fx.astype(np.float64),
        fy.astype(np.float64),
    )


def fresnel_thz_ifd_demo(
    *, wavelength_m: float = 1.0e-3, distance_m: float = 1.0e-2,
    pixel_pitch_m: float = 0.5e-3,
) -> FresnelIFDResult:
    """Synthetic T/H/Z diffraction and exact inverse-Fresnel demonstration (S1)."""
    image = _thz_letter_phantom(32)
    blurred, transfer, fx, fy = fresnel_propagate(
        image,
        wavelength_m=wavelength_m,
        distance_m=distance_m,
        pixel_pitch_m=pixel_pitch_m,
    )
    recovered = np.fft.ifft2(np.fft.fft2(blurred) * np.conj(transfer))
    scale = float(np.sum(np.abs(image) ** 2))
    nmse_before = float(np.sum(np.abs(blurred - image) ** 2) / scale)
    nmse_after = float(np.sum(np.abs(recovered - image) ** 2) / scale)
    return FresnelIFDResult(
        source_image=image,
        diffracted_image=blurred,
        recovered_image=np.asarray(recovered, dtype=np.complex128),
        frequency_x=fx,
        frequency_y=fy,
        transfer_function=transfer,
        nmse_before=nmse_before,
        nmse_after=nmse_after,
        wavelength_m=wavelength_m,
        distance_m=distance_m,
    )


def mimo_sar_kw_synthetic_demo(
    *, shape: tuple[int, int, int] = (24, 24, 16), coupling: float = 0.08
) -> dict[str, Any]:
    """Synthetic 3-D phase-decoupling illustration, not a measured SAR reconstruction."""
    if len(shape) != 3 or min(shape) < 4:
        raise ValueError("shape must contain three dimensions >= 4")
    if not np.isfinite(coupling):
        raise ValueError("coupling must be finite")
    z, y, x = np.mgrid[-1.0:1.0:complex(shape[0]),
                       -1.0:1.0:complex(shape[1]),
                       -1.0:1.0:complex(shape[2])]
    volume = (
        np.exp(-((x + 0.35) ** 2 + (y - 0.1) ** 2 + (z + 0.1) ** 2) / 0.08)
        + 0.72 * np.exp(-((x - 0.28) ** 2 + (y + 0.25) ** 2 + (z - 0.25) ** 2) / 0.05)
    )
    spectrum = np.fft.fftn(volume)
    kz = np.fft.fftfreq(shape[0]) * 2 * np.pi
    kx = np.fft.fftfreq(shape[2]) * 2 * np.pi
    phase = np.exp(1j * coupling * kz[:, None, None] * kx[None, None, :])
    coupled_spectrum = spectrum * phase
    decoupled_spectrum = coupled_spectrum * np.conj(phase)
    reconstruction = np.fft.ifftn(decoupled_spectrum)
    relative_error = float(
        np.linalg.norm(reconstruction.real - volume) / np.linalg.norm(volume)
    )
    fft_complexity_proxy = float(np.prod(shape) * np.log2(np.prod(shape)))
    return {
        "evidence": "S1 - synthetic 3-D volume; not a 0.1 THz radar benchmark",
        "volume": np.asarray(volume, dtype=np.float64),
        "coupled_spectrum": np.asarray(coupled_spectrum, dtype=np.complex128),
        "phase_decoupling_factor": np.asarray(np.conj(phase), dtype=np.complex128),
        "reconstruction": np.asarray(reconstruction.real, dtype=np.float64),
        "relative_reconstruction_error": relative_error,
        "fft_complexity_proxy": fft_complexity_proxy,
    }


def oam_fresnel_modes(
    *, modes: tuple[int, ...] = (0, 2, -4), distances_m: tuple[float, ...] = (0.1, 0.11, 0.12),
    size: int = 96, wavelength_m: float = 1.0e-3, pixel_pitch_m: float = 0.25e-3,
) -> dict[str, Any]:
    """Propagate ideal aperture-limited OAM modes at the three requested distances."""
    if size < 16:
        raise ValueError("size must be >= 16")
    if not modes or any(isinstance(mode, bool) or not isinstance(mode, int) for mode in modes):
        raise ValueError("modes must be a nonempty tuple of integers")
    if not distances_m or any(not np.isfinite(d) or d <= 0 for d in distances_m):
        raise ValueError("distances_m must be positive")
    axis = (np.arange(size) - (size - 1) / 2) * pixel_pitch_m
    x, y = np.meshgrid(axis, axis)
    radius = np.sqrt(x**2 + y**2)
    phi = np.arctan2(y, x)
    aperture_radius = 0.42 * size * pixel_pitch_m
    aperture = (radius <= aperture_radius).astype(np.float64)
    fields: dict[int, dict[float, ComplexArray]] = {}
    for mode in modes:
        source = aperture * np.exp(1j * mode * phi)
        fields[mode] = {}
        for distance in distances_m:
            propagated, _, _, _ = fresnel_propagate(
                source,
                wavelength_m=wavelength_m,
                distance_m=distance,
                pixel_pitch_m=pixel_pitch_m,
            )
            fields[mode][float(distance)] = propagated
    return {
        "evidence": "S1 - ideal scalar OAM modes; not a measured EDOF hologram",
        "modes": modes,
        "distances_m": distances_m,
        "x_m": x,
        "y_m": y,
        "aperture": aperture,
        "fields": fields,
    }


def source_metric_register() -> dict[str, Any]:
    """Store source-reported metrics separately from all computed S1 outputs."""
    return {
        "classification": "source-reported metrics; no computational reproduction performed",
        "reproduction_status": "not_performed",
        "ssvep_beta_1s": {
            "accuracy_percent": 89.99,
            "itr_bits_per_min": 167.36,
            "source_status": "verified_in_primary_article_table_2",
            "doi": "10.3389/fnhum.2022.815163",
        },
        "ssmvep_0_7s": {
            "accuracy_percent": 89.84,
            "itr_bits_per_min": 198.64,
            "source_status": "verified_in_primary_article_table_3",
            "doi": "10.3389/fnhum.2022.815163",
        },
        "bgrappa_vs_grappa": {
            "magnitude_mse_inside_brain_percent_higher_grappa": 114,
            "magnitude_mse_outside_brain_percent_higher_grappa": 51,
            "phase_mse_inside_brain_percent_higher_grappa": 12,
            "phase_mse_outside_brain_percent_higher_grappa": 3,
            "source_status": "verified_in_primary_article_section_4_2",
            "doi": "10.1214/24-AOAS1962",
        },
        "mimo_sar_0_1_thz": {
            "method_time_s": 3,
            "rma_time_s": 37,
            "backprojection_time_s": 50982,
            "method_flops": 0.3e10,
            "backprojection_flops": 431.8e10,
            "source_status": "method_verified_benchmark_table_not_yet_located",
            "doi": "10.1364/OE.382857",
        },
        "nasr_uv": {
            "y_array_nf": 2.7,
            "y_array_error_k": 3.4,
            "random_array_nf": 88.4,
            "random_array_error_k": 16.4,
            "source_status": "primary_source_locator_pending",
        },
        "thz_ifd": {
            "carrier_thz": 0.3,
            "distance_mm": 10,
            "hadamard_masks": 1024,
            "sampling_fraction_percent": 20,
            "sampling_case": "letter_T_only",
            "source_status": "method_and_reported_20_percent_T_case_verified",
            "doi": "10.1364/OE.27.014725",
        },
        "oam_edof": {
            "modes": [0, 2, -4],
            "distances_mm": [100, 110, 120],
            "source_status": "primary_source_locator_pending",
        },
        "policy": "Source metrics are not computed or validated by the S1 synthetic experiment functions.",
    }


def scene11_synthetic_bundle() -> dict[str, Any]:
    """Execute all light-weight scene-11 demonstrations with deterministic inputs."""
    ssvep = ssvep_zero_padding_psd(250.0, 0.5, 1000, [11.6, 11.8, 12.0])
    one_bit = run_one_bit_welch_experiment()
    kspace = kspace_subsampling_aliasing_demo((128, 128), 2)
    bayesian_kspace = bayesian_kspace_interpolation_demo((32, 32), accel=4)
    thz = fresnel_thz_ifd_demo()
    sar = mimo_sar_kw_synthetic_demo()
    oam = oam_fresnel_modes()
    return {
        "ssvep": ssvep,
        "one_bit": one_bit,
        "kspace": kspace,
        "bayesian_kspace": bayesian_kspace,
        "thz": thz,
        "sar": sar,
        "oam": oam,
        "source_metrics": source_metric_register(),
    }