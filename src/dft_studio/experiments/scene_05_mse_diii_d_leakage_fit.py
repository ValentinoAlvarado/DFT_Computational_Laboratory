"""Analytical top-hat DFT fitting for the MSE DIII-D scene.

All waveforms produced here are S1 synthetic calibrations.  They are not DIII-D
measurements. Published DIII-D operating values are kept as metadata only.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from math import factorial
from typing import Any, Sequence

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]
ComplexArray = NDArray[np.complex128]

FS_DIIID_HZ = 500_000.0
LOCK_IN_CUTOFF_HZ = 500.0
RHO_DEFAULT = np.pi
MIXING_FREQUENCY_ORDER = ("3f2-f1", "2f1", "f1+f2", "2f2", "3f1-f2")


def _bessel_j(order: int, x: float) -> float:
    """Return J_order(x), preferring SciPy and falling back to its power series."""
    if order < 0 or not np.isfinite(x):
        raise ValueError("order must be non-negative and x finite")
    try:
        from scipy.special import jv  # type: ignore[import-not-found]

        return float(jv(order, x))
    except ImportError:
        # J_n(x) = sum_m (-1)^m (x/2)^(2m+n) / (m! (m+n)!).
        term = (x / 2.0) ** order / factorial(order)
        total = term
        for m in range(1, 160):
            term *= -(x * x / 4.0) / (m * (m + order))
            total += term
            if abs(term) <= 2.0 * np.finfo(float).eps * max(1.0, abs(total)):
                break
        return float(total)


def bessel_mixing_weights(rho1: float = RHO_DEFAULT, rho2: float = RHO_DEFAULT) -> FloatArray:
    """Return sideband coefficients transcribed from PELICULA.docx Table I.

    The central amplitudes A_(2f1), A_(2f2) remain the fitted unknowns. The
    source document notes a typographic label error on the final row; this code
    uses 3f1-f2, consistent with that row's phase and the surrounding prose.
    The table has not been independently checked against the article PDF.
    """
    if not np.isfinite(rho1) or not np.isfinite(rho2):
        raise ValueError("PEM retardances must be finite")
    j11, j21, j31 = (_bessel_j(n, rho1) for n in (1, 2, 3))
    j12, j22, j32 = (_bessel_j(n, rho2) for n in (1, 2, 3))
    return np.asarray(
        [j31 * j12 * j21, j11 * j12 * j21, j11 * j32 * j21],
        dtype=np.float64,
    )


def dirichlet_sum(cycles_per_sample: float | FloatArray, sample_count: int) -> ComplexArray:
    """Exact finite sum sum(exp(2π i q n), n=0..M-1), stably evaluated."""
    if isinstance(sample_count, bool) or not isinstance(sample_count, int) or sample_count < 1:
        raise ValueError("sample_count must be a positive integer")
    q = np.asarray(cycles_per_sample, dtype=np.float64)
    # M*sinc(Mq)/sinc(q) is the exact sine ratio. Protect its removable 0/0.
    integer_limit = np.abs(q - np.rint(q)) <= 8.0 * np.finfo(float).eps
    denominator = np.where(integer_limit, 1.0, np.sinc(q))
    ratio = sample_count * np.sinc(sample_count * q) / denominator
    phase = np.exp(1j * np.pi * q * (sample_count - 1))
    result = np.asarray(phase * ratio, dtype=np.complex128)
    # The finite geometric sum is exactly M at any integer q.
    if np.any(integer_limit):
        result = np.where(integer_limit, complex(sample_count, 0.0), result)
    return np.asarray(result, dtype=np.complex128)


def analytic_tophat_fft(
    amplitude: float,
    frequency_hz: float,
    phase_rad: float,
    sample_count: int,
    sample_rate_hz: float,
    bins: Sequence[int] | NDArray[np.integer] | None = None,
) -> ComplexArray:
    """Exact DFT coefficients of a real sinusoid sampled through a top-hat window.

    This finite geometric-sum expression includes the negative-frequency image;
    it is therefore exact for finite M, unlike a one-sided sinc approximation.
    """
    if not np.isfinite(amplitude) or not np.isfinite(frequency_hz) or not np.isfinite(phase_rad):
        raise ValueError("amplitude, frequency and phase must be finite")
    if not np.isfinite(sample_rate_hz) or sample_rate_hz <= 0:
        raise ValueError("sample_rate_hz must be finite and positive")
    if frequency_hz < 0 or frequency_hz >= sample_rate_hz / 2:
        raise ValueError("frequency_hz must lie in [0, Nyquist)")
    if isinstance(sample_count, bool) or not isinstance(sample_count, int) or sample_count < 2:
        raise ValueError("sample_count must be an integer greater than one")
    k = (
        np.arange(sample_count, dtype=np.int64)
        if bins is None
        else np.asarray(bins, dtype=np.int64)
    )
    nu = frequency_hz / sample_rate_hz
    q_pos = nu - k / sample_count
    q_neg = -nu - k / sample_count
    positive = np.exp(1j * phase_rad) * dirichlet_sum(q_pos, sample_count)
    negative = np.exp(-1j * phase_rad) * dirichlet_sum(q_neg, sample_count)
    return np.asarray(0.5 * amplitude * (positive + negative), dtype=np.complex128)


def five_peak_frequencies(f1_hz: float, f2_hz: float) -> FloatArray:
    """Frequencies of the five MSE PEM terms, in the document's Table-I order."""
    if not (np.isfinite(f1_hz) and np.isfinite(f2_hz) and 0 < f1_hz < f2_hz):
        raise ValueError("require finite frequencies 0 < f1_hz < f2_hz")
    return np.asarray(
        [3.0 * f2_hz - f1_hz, 2.0 * f1_hz, f1_hz + f2_hz, 2.0 * f2_hz, 3.0 * f1_hz - f2_hz],
        dtype=np.float64,
    )


def five_peak_phases(phi1_rad: float, phi2_rad: float) -> FloatArray:
    """Global phases associated with the five MSE sidebands."""
    return np.asarray(
        [
            3.0 * phi2_rad - phi1_rad,
            2.0 * phi1_rad,
            phi1_rad + phi2_rad + np.pi,
            2.0 * phi2_rad,
            3.0 * phi1_rad - phi2_rad,
        ],
        dtype=np.float64,
    )


def _base_amplitudes(gamma_deg: float, rho1: float, rho2: float, intensity: float) -> FloatArray:
    gamma = np.deg2rad(gamma_deg)
    common = -intensity * _bessel_j(v2, rho1)
    a_2f1 = common * np.sin(2.0 * (gamma + np.pi / 8.0))
    a_2f2 = -intensity * _bessel_j(2, rho2) * np.cos(2.0 * (gamma + np.pi / 8.0))
    return np.asarray([a_2f1, a_2f2], dtype=np.float64)


def generate_mse_synthetic_signal(
    n_samples: int,
    fs: float = FS_DIIID_HZ,
    f1: float = 20_000.0,
    f2: float = 23_070.0,
    gamma_deg: float = 3.2,
    m0: int = 0,
    *,
    phi1_rad: float = 0.17,
    phi2_rad: float = -0.31,
    rho1: float = RHO_DEFAULT,
    rho2: float = RHO_DEFAULT,
    snr_db: float | None = 35.0,
    seed: int = 42,
    intensity: float = 1.0,
) -> tuple[FloatArray, dict[str, Any]]:
    """Generate an S1 MSE signal; f1, f2 and gamma are synthetic calibration values.

    ``m0`` is the global sample index at the beginning of this block.  The
    returned sample vector starts at local index zero, with global phase already
    propagated to ``m0``.
    """
    if isinstance(n_samples, bool) or not isinstance(n_samples, int) or n_samples < 2:
        raise ValueError("n_samples must be an integer greater than one")
    if isinstance(m0, bool) or not isinstance(m0, int) or m0 < 0:
        raise ValueError("m0 must be a non-negative integer")
    if not np.isfinite(fs) or fs <= 0:
        raise ValueError("fs must be finite and positive")
    if not (0 < f1 < f2 < fs / 6.0):
        raise ValueError("require 0 < f1 < f2 < fs/6 to keep all five terms below Nyquist")
    if not np.isfinite(gamma_deg) or not np.isfinite(intensity) or intensity <= 0:
        raise ValueError("gamma_deg must be finite and intensity positive")
    if snr_db is not None and (not np.isfinite(snr_db) or snr_db <= 0):
        raise ValueError("snr_db must be positive or None")
    if not all(np.isfinite(v) for v in (phi1_rad, phi2_rad, rho1, rho2)):
        raise ValueError("phase offsets and PEM retardances must be finite")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an integer")

    frequencies = five_peak_frequencies(f1, f2)
    if np.any(frequencies >= fs / 2.0):
        raise ValueError("all five mixing frequencies must lie below Nyquist")
    global_phases = five_peak_phases(phi1_rad, phi2_rad)
    amplitudes_2 = _base_amplitudes(gamma_deg, rho1, rho2, intensity)
    mixing = bessel_mixing_weights(rho1, rho2)
    amplitudes = np.asarray(
        [
            amplitudes_2[0] * mixing[0],
            amplitudes_2[0],
            amplitudes_2[0] * mixing[1],
            amplitudes_2[1],
            amplitudes_2[0] * mixing[2],
        ],
        dtype=np.float64,
    )
    block_phases = np.mod(global_phases + 2.0 * np.pi * frequencies * (m0 / fs), 2.0 * np.pi)
    local_time = np.arange(n_samples, dtype=np.float64) / fs
    clean = np.zeros(n_samples, dtype=np.float64)
    for amp, freq, phase in zip(amplitudes, frequencies, block_phases, strict=True):
        clean += amp * np.cos(2.0 * np.pi * freq * local_time + phase)

    signal = clean.copy()
    noise_std = 0.0
    if snr_db is not None:
        power = float(np.mean(clean**2))
        noise_std = float(np.sqrt(power / (10.0 ** (snr_db / 10.0))))
        signal += np.random.default_rng(seed).normal(0.0, noise_std, n_samples)

    metadata: dict[str, Any] = {
        "evidence_class": "S1_synthetic_calibration",
        "is_real_diiid_measurement": False,
        "sample_rate_hz": float(fs),
        "sample_interval_s": 1.0 / float(fs),
        "sample_count": n_samples,
        "block_start_sample": m0,
        "f1_hz_synthetic": float(f1),
        "f2_hz_synthetic": float(f2),
        "gamma_true_deg_synthetic": float(gamma_deg),
        "phi1_rad_synthetic": float(phi1_rad),
        "phi2_rad_synthetic": float(phi2_rad),
        "rho1_rad": float(rho1),
        "rho2_rad": float(rho2),
        "intensity_arb": float(intensity),
        "snr_db": None if snr_db is None else float(snr_db),
        "noise_standard_deviation": noise_std,
        "peak_order": list(MIXING_FREQUENCY_ORDER),
        "peak_frequencies_hz": frequencies.tolist(),
        "peak_phases_rad_block_origin": block_phases.tolist(),
        "peak_amplitudes_arb": amplitudes.tolist(),
        "base_amplitudes_2f1_2f2_arb": amplitudes_2.tolist(),
        "source_context": {
            "published_sample_rate_hz": FS_DIIID_HZ,
            "published_analog_lockin_cutoff_hz": LOCK_IN_CUTOFF_HZ,
            "published_data_note": "These operating values do not make the generated samples experimental data.",
        },
    }
    return np.asarray(signal, dtype=np.float64), metadata


def _select_nine_bins(f1: float, f2: float, sample_count: int, fs: float) -> NDArray[np.int64]:
    """Select nine DFT bins spanning the two carrier harmonics and their skirts."""
    k1 = 2.0 * f1 * sample_count / fs
    k2 = 2.0 * f2 * sample_count / fs
    lo, hi = int(np.floor(min(k1, k2))), int(np.ceil(max(k1, k2)))
    if hi - lo <= 8:
        center = int(np.rint(0.5 * (k1 + k2)))
        bins = np.arange(center - 4, center + 5, dtype=np.int64)
    else:
        bins = np.rint(np.linspace(lo - 1.0, hi + 1.0, 9)).astype(np.int64)
        if np.unique(bins).size != 9:
            center = int(np.rint(0.5 * (k1 + k2)))
            bins = np.arange(center - 4, center + 5, dtype=np.int64)
    return bins


def build_five_peak_resolution_matrix(
    k_bins: Sequence[int] | NDArray[np.integer],
    M: int,
    fs: float,
    freqs: Sequence[float],
    phases: Sequence[float],
) -> FloatArray:
    """Return an 18×5 real dictionary for the five independently resolved peaks.

    This matrix is a *resolution diagnostic*, not the constrained 18×2 fit
    matrix. Its columns expose how distinguishable the five complex DFT kernels
    are over the selected nine bins as the observation window is shortened.
    """
    bins = np.asarray(k_bins, dtype=np.int64)
    frequencies = np.asarray(freqs, dtype=np.float64)
    phases_array = np.asarray(phases, dtype=np.float64)
    if bins.ndim != 1 or bins.size != 9:
        raise ValueError("k_bins must contain exactly nine integer bins")
    if frequencies.shape != (5,) or phases_array.shape != (5,):
        raise ValueError("freqs and phases must each contain the five Table-I terms")
    complex_columns = np.column_stack(
        [
            analytic_tophat_fft(1.0, float(freq), float(phase), M, fs, bins)
            for freq, phase in zip(frequencies, phases_array, strict=True)
        ]
    )
    return np.vstack((complex_columns.real, complex_columns.imag)).astype(np.float64)


def build_analytic_fft_design_matrix(
    k_bins: Sequence[int] | NDArray[np.integer],
    M: int,
    fs: float,
    freqs: Sequence[float],
    phases: Sequence[float],
    use_five_peaks: bool,
    *,
    rho1: float = RHO_DEFAULT,
    rho2: float = RHO_DEFAULT,
) -> FloatArray:
    """Build the 18×2 real design matrix for nine complex bins.

    ``freqs`` and ``phases`` use the order returned by ``five_peak_frequencies``
    and ``five_peak_phases``.  For the two-peak model, only entries 1 and 3
    (2f1 and 2f2) contribute.  Columns correspond to A_(2f1) and A_(2f2).
    """
    bins = np.asarray(k_bins, dtype=np.int64)
    frequencies = np.asarray(freqs, dtype=np.float64)
    phases_array = np.asarray(phases, dtype=np.float64)
    if bins.ndim != 1 or bins.size != 9:
        raise ValueError("k_bins must contain exactly nine integer bins")
    if frequencies.shape != (5,) or phases_array.shape != (5,):
        raise ValueError("freqs and phases must each contain the five Table-I terms")
    if np.any(frequencies < 0) or np.any(frequencies >= fs / 2):
        raise ValueError("all peak frequencies must lie below Nyquist")
    if isinstance(M, bool) or not isinstance(M, int) or M < 2:
        raise ValueError("M must be an integer greater than one")

    weights = bessel_mixing_weights(rho1, rho2)
    selected = (0, 1, 2, 3, 4) if use_five_peaks else (1, 3)
    complex_columns = np.zeros((bins.size, 2), dtype=np.complex128)
    for peak_index in selected:
        base_column = 1 if peak_index == 3 else 0
        relative_amplitude = {0: weights[0], 1: 1.0, 2: weights[1], 3: 1.0, 4: weights[2]}[
            peak_index
        ]
        # For a 2-peak model, sidebands are omitted; carrier terms map one-to-one.
        if not use_five_peaks and peak_index == 1:
            relative_amplitude = 1.0
        if not use_five_peaks and peak_index == 3:
            relative_amplitude = 1.0
        complex_columns[:, base_column] += relative_amplitude * analytic_tophat_fft(
            1.0, float(frequencies[peak_index]), float(phases_array[peak_index]), M, fs, bins
        )
    return np.vstack((complex_columns.real, complex_columns.imag)).astype(np.float64)


@dataclass(frozen=True)
class MSEFitResult:
    sample_count: int
    bin_spacing_hz: float
    response_bandwidth_hz: float
    delta_k: float
    gamma_2peak_deg: float
    gamma_5peak_deg: float
    gamma_true_deg: float
    gamma_error_2peak_deg: float
    gamma_error_5peak_deg: float
    condition_number_5peak: float
    condition_number_constrained_18x2: float
    r2_2peak: float
    r2_5peak: float
    rank_2peak: int
    rank_5peak: int


def _fit_gamma(matrix: FloatArray, observed: FloatArray) -> tuple[FloatArray, float, int, float]:
    coefficients, _, rank, _ = np.linalg.lstsq(matrix, observed, rcond=None)
    prediction = matrix @ coefficients
    residual = float(np.sum((observed - prediction) ** 2))
    total = float(np.sum((observed - np.mean(observed)) ** 2))
    r_squared = 1.0 if total == 0.0 else 1.0 - residual / total
    if abs(float(coefficients[1])) <= np.finfo(float).tiny:
        gamma_deg = float("nan")
    else:
        gamma = 0.5 * np.arctan(coefficients[0] / coefficients[1]) - np.pi / 8.0
        gamma_deg = float(np.rad2deg(gamma))
    return coefficients, gamma_deg, int(rank), r_squared


def sweep_window_length_mse(
    *,
    fs: float = FS_DIIID_HZ,
    f1: float = 20_000.0,
    f2: float = 23_070.0,
    gamma_deg: float = 3.2,
    window_lengths: Sequence[int] = (
        1200,
        1000,
        900,
        800,
        640,
        512,
        384,
        256,
        192,
        160,
        140,
        125,
        115,
        110,
        100,
        90,
        80,
    ),
    phi1_rad: float = 0.17,
    phi2_rad: float = -0.31,
    rho1: float = RHO_DEFAULT,
    rho2: float = RHO_DEFAULT,
) -> dict[str, Any]:
    """Evaluate two- and five-peak fits against a deterministic noiseless S1 signal."""
    raw_lengths = tuple(window_lengths)
    if not raw_lengths or any(
        isinstance(m, bool) or not isinstance(m, (int, np.integer)) for m in raw_lengths
    ):
        raise ValueError("window_lengths must contain integers >= 2")
    lengths = tuple(int(m) for m in raw_lengths)
    if any(m < 2 for m in lengths):
        raise ValueError("window_lengths must contain integers >= 2")
    if len(set(lengths)) != len(lengths):
        raise ValueError("window_lengths must not contain duplicates")
    max_length = max(lengths)
    signal, metadata = generate_mse_synthetic_signal(
        max_length,
        fs,
        f1,
        f2,
        gamma_deg,
        0,
        phi1_rad=phi1_rad,
        phi2_rad=phi2_rad,
        rho1=rho1,
        rho2=rho2,
        snr_db=None,
    )
    frequencies = five_peak_frequencies(f1, f2)
    phases = five_peak_phases(phi1_rad, phi2_rad)
    results: list[MSEFitResult] = []

    for M in lengths:
        bins = _select_nine_bins(f1, f2, M, fs)
        observed_complex = np.fft.fft(signal[:M])[bins % M]
        observed = np.concatenate((observed_complex.real, observed_complex.imag))
        a2 = build_analytic_fft_design_matrix(
            bins, M, fs, frequencies, phases, False, rho1=rho1, rho2=rho2
        )
        a5 = build_analytic_fft_design_matrix(
            bins, M, fs, frequencies, phases, True, rho1=rho1, rho2=rho2
        )
        _, gamma2, rank2, r2_2 = _fit_gamma(a2, observed)
        _, gamma5, rank5, r2_5 = _fit_gamma(a5, observed)
        resolution_matrix = build_five_peak_resolution_matrix(bins, M, fs, frequencies, phases)
        delta_k = (2.0 * f2 - 2.0 * f1) * M / fs
        results.append(
            MSEFitResult(
                sample_count=M,
                bin_spacing_hz=fs / M,
                response_bandwidth_hz=fs / M,
                delta_k=delta_k,
                gamma_2peak_deg=gamma2,
                gamma_5peak_deg=gamma5,
                gamma_true_deg=gamma_deg,
                gamma_error_2peak_deg=abs(gamma2 - gamma_deg),
                gamma_error_5peak_deg=abs(gamma5 - gamma_deg),
                condition_number_5peak=float(np.linalg.cond(resolution_matrix)),
                condition_number_constrained_18x2=float(np.linalg.cond(a5)),
                r2_2peak=r2_2,
                r2_5peak=r2_5,
                rank_2peak=rank2,
                rank_5peak=rank5,
            )
        )

    return {
        "evidence_class": "S1_synthetic_calibration",
        "is_real_diiid_measurement": False,
        "source_doi": "10.1063/5.0043325",
        "published_context": {
            "sample_rate_hz": FS_DIIID_HZ,
            "analog_lockin_cutoff_hz": LOCK_IN_CUTOFF_HZ,
            "reported_shortest_fft_window_samples": 100,
            "reported_frequency_response_at_100_samples_hz": 5_000.0,
        },
        "synthetic_parameters": {
            "f1_hz": f1,
            "f2_hz": f2,
            "gamma_true_deg": gamma_deg,
            "phi1_rad": phi1_rad,
            "phi2_rad": phi2_rad,
            "rho1_rad": rho1,
            "rho2_rad": rho2,
            "window_lengths": list(lengths),
        },
        "results": [asdict(result) for result in results],
    }


__all__ = [
    "FS_DIIID_HZ",
    "LOCK_IN_CUTOFF_HZ",
    "MIXING_FREQUENCY_ORDER",
    "MSEFitResult",
    "analytic_tophat_fft",
    "bessel_mixing_weights",
    "build_analytic_fft_design_matrix",
    "build_five_peak_resolution_matrix",
    "dirichlet_sum",
    "five_peak_frequencies",
    "five_peak_phases",
    "generate_mse_synthetic_signal",
    "sweep_window_length_mse",
]
