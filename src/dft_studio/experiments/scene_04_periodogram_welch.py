"""Reproducible periodogram, Welch and one-bit dither experiments (S1).

The resonant process is a sum of two independent AR(2) resonators plus white
noise. It is deliberately described as a *sum of AR(2) components*: a single
real AR(2) model has only one complex-conjugate pole pair and cannot produce
two independent narrow resonances at 120 Hz and 165 Hz.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TypeAlias

import numpy as np
from numpy.typing import ArrayLike, NDArray

from dft_studio.signals.fourier.spectral import make_window, periodogram

FloatArray: TypeAlias = NDArray[np.float64]
ComplexArray: TypeAlias = NDArray[np.complex128]
WindowSpec: TypeAlias = str | ArrayLike | Callable[[int], ArrayLike]


@dataclass(frozen=True)
class Scene04Experiment:
    """Numerical state consumed by the Manim scene; all arrays are deterministic S1."""

    sample_rate_hz: float
    incoming_sc03_signal: FloatArray
    incoming_sc03_spectrum: FloatArray
    incoming_sc03_bin_index: FloatArray
    signal: FloatArray
    frequencies_hz: FloatArray
    theoretical_psd: FloatArray
    periodogram_frequencies: dict[int, FloatArray]
    periodograms: dict[int, FloatArray]
    welch_frequencies_hz: FloatArray
    welch_psd: FloatArray
    welch_segment_psds: FloatArray
    binary_signal: FloatArray
    binary_raw_psd: FloatArray
    binary_corrected_psd: FloatArray
    binary_frequencies_hz: FloatArray
    binary_transition_indices: NDArray[np.int64]
    quantizer_level: float


def _validate_sample_rate(sample_rate_hz: float) -> float:
    value = float(sample_rate_hz)
    if not np.isfinite(value) or value <= 0.0:
        raise ValueError("fs must be finite and positive")
    return value


def _as_real_signal(signal: ArrayLike, *, name: str = "signal") -> FloatArray:
    values = np.asarray(signal)
    if values.ndim != 1 or values.size < 2 or not np.all(np.isfinite(values)):
        raise ValueError(f"{name} must be a finite one-dimensional array of length >= 2")
    if np.iscomplexobj(values):
        raise ValueError(f"{name} must be real-valued")
    return np.asarray(values, dtype=np.float64)


def _window_array(window_fn: WindowSpec, length: int) -> FloatArray:
    if isinstance(window_fn, str):
        return make_window(window_fn, length)
    if callable(window_fn):
        values = np.asarray(window_fn(length), dtype=np.float64)
    else:
        values = make_window(window_fn, length)
    if values.ndim != 1 or values.size != length or not np.all(np.isfinite(values)):
        raise ValueError("window must be finite, one-dimensional and match seg_len")
    if float(np.sum(values**2)) <= 0.0:
        raise ValueError("window must have positive energy")
    return np.asarray(values, dtype=np.float64)


def _ar2_resonator(
    n_samples: int,
    sample_rate_hz: float,
    resonance_hz: float,
    pole_radius: float,
    innovation_std: float,
    rng: np.random.Generator,
    *,
    burn_in: int = 4096,
) -> tuple[FloatArray, float]:
    """Simulate y[n]-2r cos(w0)y[n-1]+r²y[n-2]=e[n]."""
    if not 0.0 < resonance_hz < sample_rate_hz / 2.0:
        raise ValueError("resonance_hz must lie strictly between DC and Nyquist")
    if not 0.0 < pole_radius < 1.0 or innovation_std <= 0.0:
        raise ValueError("pole_radius must be in (0, 1) and innovation_std positive")
    total = n_samples + burn_in
    innovations = rng.normal(0.0, innovation_std, size=total)
    output = np.zeros(total, dtype=np.float64)
    omega = 2.0 * np.pi * resonance_hz / sample_rate_hz
    coefficient_1 = 2.0 * pole_radius * np.cos(omega)
    coefficient_2 = -(pole_radius**2)
    for index in range(2, total):
        output[index] = (
            coefficient_1 * output[index - 1]
            + coefficient_2 * output[index - 2]
            + innovations[index]
        )
    return output[burn_in:], innovation_std**2


def simulate_ar2_process(
    n_samples: int,
    fs: float = 1000.0,
    seed: int = 42,
) -> tuple[FloatArray, FloatArray, FloatArray]:
    """Return a two-resonance AR(2)-bank signal and its analytical one-sided PSD.

    The deterministic synthetic process contains resonances at 120 Hz and
    165 Hz, plus additive white noise. It is an S1 simulation, not a laboratory
    record or a reproduction of an external measurement.
    """
    if isinstance(n_samples, bool) or not isinstance(n_samples, int) or n_samples < 256:
        raise ValueError("n_samples must be an integer >= 256")
    sample_rate_hz = _validate_sample_rate(fs)
    if sample_rate_hz <= 2.0 * 165.0:
        raise ValueError("fs must exceed 330 Hz to represent both documented resonances")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an integer")

    rng = np.random.default_rng(seed)
    first, q_first = _ar2_resonator(
        n_samples, sample_rate_hz, 120.0, 0.985, 0.045, rng
    )
    second, q_second = _ar2_resonator(
        n_samples, sample_rate_hz, 165.0, 0.982, 0.040, rng
    )
    white_std = 0.030
    white = rng.normal(0.0, white_std, size=n_samples)
    signal = first + second + white
    signal -= float(np.mean(signal))

    # Keep the complete record inside the documented 0.9 A dynamic range.
    scale = 0.9 / float(np.max(np.abs(signal)))
    signal *= scale
    q_first *= scale**2
    q_second *= scale**2
    white_variance = white_std**2 * scale**2

    frequencies_hz = np.fft.rfftfreq(n_samples, d=1.0 / sample_rate_hz)
    angular_frequency = 2.0 * np.pi * frequencies_hz / sample_rate_hz
    psd_two_sided = np.full_like(frequencies_hz, white_variance / sample_rate_hz)
    for resonance_hz, radius, innovation_variance in (
        (120.0, 0.985, q_first),
        (165.0, 0.982, q_second),
    ):
        omega_0 = 2.0 * np.pi * resonance_hz / sample_rate_hz
        denominator = (
            1.0
            - 2.0 * radius * np.cos(omega_0) * np.exp(-1j * angular_frequency)
            + radius**2 * np.exp(-2j * angular_frequency)
        )
        psd_two_sided += innovation_variance / (
            sample_rate_hz * np.abs(denominator) ** 2
        )
    theoretical_psd = psd_two_sided.copy()
    if n_samples % 2 == 0:
        theoretical_psd[1:-1] *= 2.0
    else:
        theoretical_psd[1:] *= 2.0
    return signal, frequencies_hz, theoretical_psd


def compute_welch_manual(
    x: ArrayLike,
    fs: float,
    seg_len: int,
    hop: int,
    window_fn: WindowSpec = "hann",
) -> tuple[FloatArray, FloatArray, FloatArray]:
    """Return frequencies, mean modified periodogram and its (K, F) stack.

    Uses the package's density-scaled periodogram so window normalization is
    U = (1/L) sum(w[n]**2). Detrending is intentionally disabled: it would
    alter the zero-lag correction used for the one-bit estimator.
    """
    values = _as_real_signal(x)
    sample_rate_hz = _validate_sample_rate(fs)
    if isinstance(seg_len, bool) or not isinstance(seg_len, int) or not 2 <= seg_len <= values.size:
        raise ValueError("seg_len must be an integer in [2, len(x)]")
    if isinstance(hop, bool) or not isinstance(hop, int) or not 1 <= hop <= seg_len:
        raise ValueError("hop must be an integer in [1, seg_len]")
    window = _window_array(window_fn, seg_len)
    starts = range(0, values.size - seg_len + 1, hop)
    individual: list[FloatArray] = []
    frequencies_hz: FloatArray | None = None
    for start in starts:
        frequencies_hz, estimate = periodogram(
            values[start : start + seg_len],
            sample_rate_hz,
            window=window,
            detrend=False,
            scaling="density",
            one_sided=True,
        )
        individual.append(estimate)
    if not individual or frequencies_hz is None:
        raise ValueError("no complete Welch segments available")
    segment_psds = np.stack(individual, axis=0)
    return frequencies_hz, np.mean(segment_psds, axis=0), segment_psds


def event_based_windowed_dft(
    binary_signal: ArrayLike,
    window: ArrayLike,
    *,
    nfft: int | None = None,
) -> ComplexArray:
    """Evaluate a windowed DFT by summing constant-sign runs between transitions.

    Windowed complex exponentials and their tail transforms are pretabulated.
    The initial sign contributes the full tail and every later transition adds
    its signed jump times the corresponding tail transform. The event loop
    itself therefore consists only of additions/subtractions. This is an exact
    discrete finite-sequence formulation inspired by the discrete-event
    approach discussed by Yakimov (2021), not a reproduction of his analog
    estimator or published implementation.
    """
    values = _as_real_signal(binary_signal, name="binary_signal")
    if not np.all(np.isin(values, (-1.0, 1.0))):
        raise ValueError("binary_signal must contain only -1 and +1")
    weights = np.asarray(window, dtype=np.float64)
    if weights.ndim != 1 or weights.size != values.size or not np.all(np.isfinite(weights)):
        raise ValueError("window must be finite and match binary_signal")
    transform_size = values.size if nfft is None else nfft
    if isinstance(transform_size, bool) or not isinstance(transform_size, int):
        raise ValueError("nfft must be an integer")
    if transform_size < values.size:
        raise ValueError("nfft cannot be shorter than binary_signal")

    transitions = np.flatnonzero(np.diff(values) != 0.0) + 1
    sample_indices = np.arange(values.size, dtype=np.float64)
    frequencies = np.arange(transform_size, dtype=np.float64)
    kernel = np.exp(-2j * np.pi * np.outer(frequencies, sample_indices) / transform_size)
    weighted_kernel = kernel * weights[np.newaxis, :]

    # Tail transforms W_k(t) = sum_{n=t}^{N-1} w[n] exp(-j 2πkn/N).
    # They are tabulated once; each transition then contributes only Δy_i W_k(t_i).
    tails = np.cumsum(weighted_kernel[:, ::-1], axis=1)[:, ::-1]
    spectrum = values[0] * tails[:, 0]
    for transition in transitions:
        delta = values[transition] - values[transition - 1]
        spectrum += delta * tails[:, transition]
    return np.asarray(spectrum, dtype=np.complex128)


def _one_sided_density_from_spectrum(
    spectrum: ComplexArray,
    sample_rate_hz: float,
    window_energy: float,
    nfft: int,
) -> tuple[FloatArray, FloatArray]:
    power = np.abs(spectrum[: nfft // 2 + 1]) ** 2 / (sample_rate_hz * window_energy)
    if nfft % 2 == 0:
        power[1:-1] *= 2.0
    else:
        power[1:] *= 2.0
    frequencies_hz = np.fft.rfftfreq(nfft, d=1.0 / sample_rate_hz)
    return frequencies_hz, np.asarray(power, dtype=np.float64)


def compute_welch_event_manual(
    y: ArrayLike,
    fs: float,
    seg_len: int,
    hop: int,
    window_fn: WindowSpec = "hann",
) -> tuple[FloatArray, FloatArray, FloatArray]:
    """Welch PSD for a binary signal using transition-event DFTs per segment."""
    values = _as_real_signal(y, name="y")
    sample_rate_hz = _validate_sample_rate(fs)
    if isinstance(seg_len, bool) or not isinstance(seg_len, int) or not 2 <= seg_len <= values.size:
        raise ValueError("seg_len must be an integer in [2, len(y)]")
    if isinstance(hop, bool) or not isinstance(hop, int) or not 1 <= hop <= seg_len:
        raise ValueError("hop must be an integer in [1, seg_len]")
    window = _window_array(window_fn, seg_len)
    window_energy = float(np.sum(window**2))
    estimates: list[FloatArray] = []
    frequencies_hz: FloatArray | None = None
    for start in range(0, values.size - seg_len + 1, hop):
        segment = values[start : start + seg_len]
        if not np.all(np.isin(segment, (-1.0, 1.0))):
            raise ValueError("y must contain only -1 and +1")
        transformed = event_based_windowed_dft(segment, window)
        frequencies_hz, estimate = _one_sided_density_from_spectrum(
            transformed, sample_rate_hz, window_energy, seg_len
        )
        estimates.append(estimate)
    if not estimates or frequencies_hz is None:
        raise ValueError("no complete event-based Welch segments available")
    segment_psds = np.stack(estimates, axis=0)
    return frequencies_hz, np.mean(segment_psds, axis=0), segment_psds


def binary_sign_dither_psd(
    x: ArrayLike,
    A: float,
    fs: float,
    seg_len: int,
    hop: int,
    seed: int = 42,
) -> tuple[FloatArray, FloatArray, FloatArray]:
    """Quantize x to +/-1, estimate Welch PSD and correct the white lag-zero bias.

    For independent per-sample xi ~ U[-A, A] and |x[n]| <= A,
    E[y[n] | x[n]] = x[n]/A. For n != m, independent dithers give
    E[y[n]y[m] | x] = x[n]x[m]/A**2, while E[y[n]**2 | x] = 1.
    Therefore, in each windowed segment, the excess diagonal contribution is
    b_m = sum(w[n]**2 * (1 - x[n]**2/A**2)) / sum(w[n]**2).
    The corresponding one-sided white floor is b_m/fs at DC and Nyquist
    and 2*b_m/fs at interior bins. Each segment is corrected before Welch
    averaging. This is the exact conditional lag-zero correction for this
    discrete, independently dithered, segment-wise S1 estimator.

    Returns (frequencies_hz, corrected_psd, binary_signal). This is an S1
    implementation, not a reproduction of Yakimov's source code.
    """
    values = _as_real_signal(x, name="x")
    amplitude = float(A)
    sample_rate_hz = _validate_sample_rate(fs)
    if not np.isfinite(amplitude) or amplitude <= 0.0:
        raise ValueError("A must be finite and positive")
    if float(np.max(np.abs(values))) > amplitude * (1.0 + 1e-12):
        raise ValueError("x violates the required dynamic range |x[n]| <= A")
    if isinstance(seg_len, bool) or not isinstance(seg_len, int) or not 2 <= seg_len <= values.size:
        raise ValueError("seg_len must be an integer in [2, len(x)]")
    if isinstance(hop, bool) or not isinstance(hop, int) or not 1 <= hop <= seg_len:
        raise ValueError("hop must be an integer in [1, seg_len]")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an integer")

    rng = np.random.default_rng(seed)
    dither = rng.uniform(-amplitude, amplitude, size=values.size)
    binary = np.where(values + dither >= 0.0, 1.0, -1.0).astype(np.float64)
    window = _window_array("hann", seg_len)
    window_energy = float(np.sum(window**2))
    corrected_segments: list[FloatArray] = []
    frequencies_hz: FloatArray | None = None

    # Conditioned on x, independent dithers make y[n] and y[m] uncorrelated
    # for n != m. The only excess is the diagonal (lag-zero) term. For a
    # modified periodogram this correction is weighted by the actual window
    # energy of each segment, not by one global unweighted variance.
    for start in range(0, values.size - seg_len + 1, hop):
        x_segment = values[start : start + seg_len]
        y_segment = binary[start : start + seg_len]
        spectrum = event_based_windowed_dft(y_segment, window)
        frequencies_hz, raw_segment_psd = _one_sided_density_from_spectrum(
            spectrum, sample_rate_hz, window_energy, seg_len
        )
        lag_zero_bias = float(
            np.sum(window**2 * (1.0 - (x_segment / amplitude) ** 2)) / window_energy
        )
        white_floor = np.full_like(raw_segment_psd, 2.0 * lag_zero_bias / sample_rate_hz)
        white_floor[0] = lag_zero_bias / sample_rate_hz
        if seg_len % 2 == 0:
            white_floor[-1] = lag_zero_bias / sample_rate_hz
        corrected_segments.append(amplitude**2 * (raw_segment_psd - white_floor))

    if not corrected_segments or frequencies_hz is None:
        raise ValueError("no complete one-bit Welch segments available")
    corrected = np.mean(np.stack(corrected_segments, axis=0), axis=0)
    return frequencies_hz, np.asarray(corrected, dtype=np.float64), binary


def estimate_conditional_mean(
    x: ArrayLike,
    A: float,
    *,
    realizations: int = 500,
    seed: int = 42,
) -> FloatArray:
    """Monte-Carlo estimate of E[sign(x+xi)|x] with independent uniform dithers."""
    values = _as_real_signal(x)
    amplitude = float(A)
    if not np.isfinite(amplitude) or amplitude <= 0.0:
        raise ValueError("A must be finite and positive")
    if np.max(np.abs(values)) > amplitude:
        raise ValueError("x violates |x[n]| <= A")
    if isinstance(realizations, bool) or not isinstance(realizations, int) or realizations < 1:
        raise ValueError("realizations must be a positive integer")
    rng = np.random.default_rng(seed)
    totals = np.zeros(values.size, dtype=np.float64)
    # Chunking bounds temporary memory for long records and large ensembles.
    chunk_size = min(realizations, max(1, 1_000_000 // values.size))
    completed = 0
    while completed < realizations:
        count = min(chunk_size, realizations - completed)
        dither = rng.uniform(-amplitude, amplitude, size=(count, values.size))
        totals += np.sum(np.where(values[np.newaxis, :] + dither >= 0.0, 1.0, -1.0), axis=0)
        completed += count
    return totals / realizations


def run_scene04_experiment(seed: int = 42) -> Scene04Experiment:
    """Build deterministic SC04 data and consume the exact SC03 outgoing state.

    SC03 specifies ``run_scene03_experiment(seed=2026)`` with a 256-sample
    standard-normal record and its raw, unaveraged 129-bin rFFT magnitude. The
    same NumPy generator call is repeated here so the boundary arrays are
    bit-for-bit identical without changing SC03-owned files. SC04 assigns
    fs=1000 Hz for its own process and for the receiving display's frequency
    coordinate; the incoming SC03 magnitude values and bin order are untouched.
    """
    sample_rate_hz = 1000.0
    sc03_rng = np.random.default_rng(2026)
    incoming_sc03_signal = np.asarray(sc03_rng.normal(0.0, 1.0, size=256), dtype=np.float64)
    incoming_sc03_spectrum = np.asarray(np.abs(np.fft.rfft(incoming_sc03_signal)), dtype=np.float64)
    incoming_sc03_bin_index = np.arange(incoming_sc03_spectrum.size, dtype=np.float64)
    signal, frequencies_hz, theoretical_psd = simulate_ar2_process(8192, sample_rate_hz, seed)
    periodogram_frequencies: dict[int, FloatArray] = {}
    periodograms: dict[int, FloatArray] = {}
    for length in (512, 2048, 8192):
        freq, estimate = periodogram(
            signal[:length], sample_rate_hz, window="boxcar", detrend=False,
            scaling="density", one_sided=True,
        )
        periodogram_frequencies[length] = freq
        periodograms[length] = estimate

    welch_frequencies, welch_psd, welch_segments = compute_welch_manual(
        signal, sample_rate_hz, 256, 128, "hann"
    )
    binary_frequencies, binary_corrected, binary_signal = binary_sign_dither_psd(
        signal, 1.0, sample_rate_hz, 256, 128, seed + 100
    )
    _, binary_raw, _ = compute_welch_manual(
        binary_signal, sample_rate_hz, 256, 128, "hann"
    )
    transition_indices = np.flatnonzero(np.diff(binary_signal) != 0.0) + 1
    return Scene04Experiment(
        sample_rate_hz=sample_rate_hz,
        incoming_sc03_signal=incoming_sc03_signal,
        incoming_sc03_spectrum=incoming_sc03_spectrum,
        incoming_sc03_bin_index=incoming_sc03_bin_index,
        signal=signal,
        frequencies_hz=frequencies_hz,
        theoretical_psd=theoretical_psd,
        periodogram_frequencies=periodogram_frequencies,
        periodograms=periodograms,
        welch_frequencies_hz=welch_frequencies,
        welch_psd=welch_psd,
        welch_segment_psds=welch_segments,
        binary_signal=binary_signal,
        binary_raw_psd=binary_raw,
        binary_corrected_psd=binary_corrected,
        binary_frequencies_hz=binary_frequencies,
        binary_transition_indices=transition_indices.astype(np.int64),
        quantizer_level=1.0,
    )