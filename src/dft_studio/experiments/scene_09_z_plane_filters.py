"""Reproducible mathematics for Scene 09: Z plane, ROC, Möbius and LTI filters.

The module reuses the repository's finite-LTI primitives. It does not claim to
reproduce raw shipboard measurements from Terriche et al.; the MAF response is
an analytic S1 calculation from the explicitly stated window parameters.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import ArrayLike, NDArray

from dft_studio.signals.z_transform.lti import (
    frequency_response,
    moving_average_cascade_coefficients,
)

COMPLEX = NDArray[np.complex128]
FLOAT = NDArray[np.float64]

MAF_WINDOWS_SELECTED_S = (0.005, 0.010, 0.005)
MAF_WINDOWS_ALTERNATIVE_S = (0.010, 0.005, 0.010)


@dataclass(frozen=True)
class ROCRegion:
    name: str
    inner_radius: float
    outer_radius: float
    causal: bool
    unit_circle_in_roc: bool
    bibo_stable: bool


@dataclass(frozen=True)
class MicrogridTransition:
    sample_rate_hz: float
    time_s: FLOAT
    signal: FLOAT
    instantaneous_frequency_hz: FLOAT
    spectrum_frequency_hz: FLOAT
    spectrum_magnitude: FLOAT
    drift_time_s: float


@dataclass(frozen=True)
class Scene09ExperimentResult:
    sample_rate_hz: float
    sample_period_s: float
    butterworth_analog_poles: COMPLEX
    butterworth_digital_poles: COMPLEX
    butterworth_b: FLOAT
    butterworth_a: FLOAT
    butterworth_digital_cutoff_hz: float
    iir_b: FLOAT
    iir_a: FLOAT
    iir_zeros: COMPLEX
    iir_poles: COMPLEX
    iir_gain: complex
    fir_b: FLOAT
    fir_a: FLOAT
    fir_zeros: COMPLEX
    fir_poles: COMPLEX
    fir_gain: complex
    omega_rad_per_sample: FLOAT
    iir_magnitude: FLOAT
    iir_phase_rad: FLOAT
    fir_magnitude: FLOAT
    fir_phase_rad: FLOAT
    roc_poles: FLOAT
    roc_regions: tuple[ROCRegion, ...]
    impulse_a_values: tuple[float, ...]
    impulse_n: FLOAT
    impulse_responses: FLOAT
    maf_sample_rate_hz: float
    maf_windows_s: tuple[float, ...]
    maf_stage_lengths: tuple[int, ...]
    maf_frequency_hz: FLOAT
    maf_single_magnitude_db: FLOAT
    maf_double_magnitude_db: FLOAT
    maf_magnitude_db: FLOAT
    maf_classical_lp_magnitude_db: FLOAT
    maf_classical_lp_time_constant_s: float
    maf_classical_lp_cutoff_hz: float
    maf_harmonic_db: FLOAT
    maf_alternative_stage_lengths: tuple[int, ...]
    microgrid: MicrogridTransition


def _finite_complex(values: ArrayLike, name: str) -> COMPLEX:
    array = np.asarray(values, dtype=np.complex128)
    if not np.all(np.isfinite(array)):
        raise ValueError(f"{name} must contain only finite values")
    return array


def _finite_float(values: ArrayLike, name: str) -> FLOAT:
    array = np.asarray(values, dtype=np.float64)
    if not np.all(np.isfinite(array)):
        raise ValueError(f"{name} must contain only finite values")
    return array


def _positive_scalar(value: float, name: str) -> float:
    scalar = float(value)
    if not np.isfinite(scalar) or scalar <= 0:
        raise ValueError(f"{name} must be finite and strictly positive")
    return scalar


def exponential_s_to_z(s: ArrayLike, sample_period_s: float) -> complex | COMPLEX:
    ts = _positive_scalar(sample_period_s, "sample_period_s")
    points = _finite_complex(s, "s")
    mapped = np.exp(points * ts)
    return complex(mapped) if mapped.ndim == 0 else mapped.astype(np.complex128)


def mobius_s_to_z(s: ArrayLike, sample_period_s: float) -> complex | COMPLEX:
    ts = _positive_scalar(sample_period_s, "sample_period_s")
    points = _finite_complex(s, "s")
    denominator = 1.0 - 0.5 * ts * points
    if np.any(np.abs(denominator) <= 32 * np.finfo(float).eps):
        raise ValueError("s contains the bilinear-transform pole at 2/T")
    mapped = (1.0 + 0.5 * ts * points) / denominator
    return complex(mapped) if mapped.ndim == 0 else mapped.astype(np.complex128)


def bilinear_transform_coefficients(
    numerator_s: ArrayLike,
    denominator_s: ArrayLike,
    sample_rate_hz: float,
) -> tuple[FLOAT, FLOAT]:
    fs = _positive_scalar(sample_rate_hz, "sample_rate_hz")
    b_s = _finite_float(numerator_s, "numerator_s")
    a_s = _finite_float(denominator_s, "denominator_s")
    if b_s.ndim != 1 or a_s.ndim != 1 or not b_s.size or not a_s.size:
        raise ValueError("numerator_s and denominator_s must be nonempty 1-D arrays")
    if np.isclose(a_s[0], 0.0):
        raise ValueError("denominator_s must have a nonzero leading coefficient")
    degree_b, degree_a = b_s.size - 1, a_s.size - 1
    if degree_b > degree_a:
        raise ValueError("bilinear transform requires a proper or biproper transfer function")
    z_minus_one, z_plus_one = np.poly1d([1.0, -1.0]), np.poly1d([1.0, 1.0])
    scale = 2.0 * fs
    numerator_z, denominator_z = np.poly1d([0.0]), np.poly1d([0.0])
    for index, coefficient in enumerate(b_s):
        power = degree_b - index
        basis = z_minus_one**power * z_plus_one ** (degree_a - power)
        numerator_z = numerator_z + basis * float(coefficient * scale**power)
    for index, coefficient in enumerate(a_s):
        power = degree_a - index
        basis = z_minus_one**power * z_plus_one ** (degree_a - power)
        denominator_z = denominator_z + basis * float(coefficient * scale**power)
    a_z = np.asarray(denominator_z.c, dtype=np.float64)
    b_z = np.asarray(numerator_z.c, dtype=np.float64)
    b_z = np.pad(b_z, (a_z.size - b_z.size, 0))
    return b_z / a_z[0], a_z / a_z[0]


def _zpk_from_zinv_coefficients(
    numerator: ArrayLike, denominator: ArrayLike
) -> tuple[COMPLEX, COMPLEX, complex]:
    b, a = _finite_complex(numerator, "numerator"), _finite_complex(denominator, "denominator")
    if b.ndim != 1 or a.ndim != 1 or not b.size or not a.size:
        raise ValueError("numerator and denominator must be nonempty 1-D arrays")
    if np.isclose(a[0], 0.0) or np.isclose(b[0], 0.0):
        raise ValueError("leading z^-1 coefficients must be nonzero")
    order = max(b.size, a.size) - 1
    bp, ap = np.pad(b, (0, order + 1 - b.size)), np.pad(a, (0, order + 1 - a.size))
    return (
        np.roots(bp).astype(np.complex128) if order else np.empty(0, dtype=np.complex128),
        np.roots(ap).astype(np.complex128) if order else np.empty(0, dtype=np.complex128),
        complex(bp[0] / ap[0]),
    )


def pole_zero_freq_response(
    omega_rad_per_sample: ArrayLike, zeros: ArrayLike, poles: ArrayLike, gain: complex = 1.0
) -> tuple[FLOAT, FLOAT]:
    omega = _finite_float(omega_rad_per_sample, "omega_rad_per_sample")
    z0, p0, k = (
        _finite_complex(zeros, "zeros").reshape(-1),
        _finite_complex(poles, "poles").reshape(-1),
        complex(gain),
    )
    points = np.exp(1j * omega)
    numerator = np.ones(points.shape, dtype=np.complex128) * k
    denominator = np.ones(points.shape, dtype=np.complex128)
    if z0.size:
        numerator *= np.prod(points[..., np.newaxis] - z0, axis=-1)
    if p0.size:
        denominator *= np.prod(points[..., np.newaxis] - p0, axis=-1)
    with np.errstate(divide="ignore", invalid="ignore"):
        response = numerator / denominator
    return np.abs(response).astype(np.float64), np.unwrap(np.angle(response)).astype(np.float64)


def _second_order_iir_notch(omega_0: float, radius: float = 0.92) -> tuple[FLOAT, FLOAT]:
    if not 0.0 < omega_0 < np.pi or not 0.0 < radius < 1.0:
        raise ValueError("omega_0 and radius must define a stable notch")
    zeros = np.array([np.exp(1j * omega_0), np.exp(-1j * omega_0)])
    poles = radius * zeros
    b = np.real(np.poly(zeros))
    a = np.real(np.poly(poles))
    return b / np.sum(b), a / a[0]


def _symmetric_fir_lowpass(length: int, cutoff_rad: float) -> FLOAT:
    if length < 3 or length % 2 == 0 or not 0 < cutoff_rad < np.pi:
        raise ValueError("FIR length must be odd and cutoff inside (0, pi)")
    index = np.arange(length, dtype=float) - (length - 1) / 2.0
    ideal = np.where(index == 0, cutoff_rad / np.pi, np.sin(cutoff_rad * index) / (np.pi * index))
    window = np.hamming(length)
    coefficients = ideal * window
    return (coefficients / coefficients.sum()).astype(np.float64)


def second_order_state_space(
    numerator: ArrayLike, denominator: ArrayLike
) -> tuple[FLOAT, FLOAT, FLOAT, float]:
    b, a = _finite_float(numerator, "numerator"), _finite_float(denominator, "denominator")
    if a.ndim != 1 or b.ndim != 1 or not a.size or not b.size or a.size != 3 or b.size != 3:
        raise ValueError("second-order proper filters require three coefficients")
    a1, a2 = a[1] / a[0], a[2] / a[0]
    b0, b1, b2 = b / a[0]
    A = np.array([[0.0, 1.0], [-a2, -a1]])
    B = np.array([[0.0], [1.0]])
    D = float(b0)
    C = np.array([[b1 - a1 * b0, b2 - a2 * b0]])
    return A, B, C, D


def state_space_freq_response(
    A: ArrayLike, B: ArrayLike, C: ArrayLike, D: float, omega: ArrayLike
) -> COMPLEX:
    a, b, c = np.asarray(A, dtype=float), np.asarray(B, dtype=float), np.asarray(C, dtype=float)
    frequencies = _finite_float(omega, "omega")
    output = np.empty(frequencies.shape, dtype=np.complex128)
    identity = np.eye(a.shape[0])
    for index, w in enumerate(frequencies):
        z = np.exp(1j * w)
        output.flat[index] = (c @ np.linalg.solve(z * identity - a, b) + D).item()
    return output


def roc_regions_for_two_poles(poles: ArrayLike) -> tuple[ROCRegion, ...]:
    radii = np.sort(np.abs(_finite_complex(poles, "poles").reshape(-1)))
    if radii.size != 2 or np.any(radii <= 0):
        raise ValueError("exactly two nonzero poles are required")
    r1, r2 = float(radii[0]), float(radii[1])
    return (
        ROCRegion("causal", r2, np.inf, True, r2 < 1.0, r2 < 1.0),
        ROCRegion("anticausal", 0.0, r1, False, True, True),
        ROCRegion("bilateral", r1, r2, False, r1 < 1.0 < r2, r1 < 1.0 < r2),
    )


def first_order_causal_impulses(
    a_values: tuple[float, ...], n_samples: int = 64
) -> tuple[FLOAT, FLOAT]:
    if n_samples < 2:
        raise ValueError("n_samples must be at least two")
    n = np.arange(n_samples, dtype=float)
    responses = np.stack([value**n for value in a_values], axis=0)
    return n, responses


def moving_average_transfer_z(length: int, z: ArrayLike) -> COMPLEX | complex:
    if isinstance(length, bool) or not isinstance(length, int) or length < 1:
        raise ValueError("length must be a positive integer")
    points = _finite_complex(z, "z")
    if np.any(points == 0):
        raise ValueError("z must be nonzero")
    k = np.arange(length, dtype=float)
    response = np.sum(np.exp(-1j * np.angle(points[..., np.newaxis]) * k), axis=-1) / length
    response *= np.exp(-1j * np.angle(points) * (length - 1) / 2.0)
    return (
        complex(response) if np.ndim(response) == 0 else np.asarray(response, dtype=np.complex128)
    )


def _moving_average_response(
    lengths: tuple[int, ...], frequency_hz: FLOAT, sample_rate_hz: float
) -> FLOAT:
    omega = 2.0 * np.pi * frequency_hz / sample_rate_hz
    coefficients = moving_average_cascade_coefficients(lengths)
    response = frequency_response(coefficients, [1.0], omega)
    return 20.0 * np.log10(np.maximum(np.abs(response), 1e-8))


def run_scene09_experiment(frequency_points: int = 4_001) -> Scene09ExperimentResult:
    if (
        isinstance(frequency_points, bool)
        or not isinstance(frequency_points, int)
        or frequency_points < 101
    ):
        raise ValueError("frequency_points must be an integer >= 101")
    sample_rate = 1_000.0
    sample_period = 1.0 / sample_rate
    cutoff_hz = 100.0
    wc = 2.0 * np.pi * cutoff_hz
    analog_poles = np.roots([1.0, np.sqrt(2.0) * wc, wc**2]).astype(np.complex128)
    digital_b, digital_a = bilinear_transform_coefficients(
        [wc**2], [1.0, np.sqrt(2.0) * wc, wc**2], sample_rate
    )
    digital_zeros, digital_poles, digital_gain = _zpk_from_zinv_coefficients(digital_b, digital_a)
    omega = np.linspace(0.0, np.pi, frequency_points)
    iir_mag, iir_phase = pole_zero_freq_response(omega, digital_zeros, digital_poles, digital_gain)
    iir_direct = frequency_response(digital_b, digital_a, omega)
    if np.max(np.abs(iir_mag - np.abs(iir_direct))) > 1e-8:
        raise RuntimeError("pole-zero response inconsistent with direct polynomial evaluation")

    fir_b = _symmetric_fir_lowpass(31, 0.22 * np.pi)
    fir_zeros, fir_poles, fir_gain = _zpk_from_zinv_coefficients(fir_b, [1.0])
    fir_mag, fir_phase = pole_zero_freq_response(omega, fir_zeros, fir_poles, fir_gain)
    fir_direct = frequency_response(fir_b, [1.0], omega)
    if np.max(np.abs(fir_mag - np.abs(fir_direct))) > 1e-7:
        raise RuntimeError("FIR zero geometry inconsistent with direct response")

    roc_poles = np.array([0.65, 1.15], dtype=np.complex128)
    roc_regions = roc_regions_for_two_poles(roc_poles)
    impulse_n, impulse_responses = first_order_causal_impulses((0.85, 1.0, 1.12))

    maf_fs = 5_000.0
    maf_lengths = tuple(int(round(window * maf_fs)) for window in MAF_WINDOWS_SELECTED_S)
    alternative_lengths = tuple(int(round(window * maf_fs)) for window in MAF_WINDOWS_ALTERNATIVE_S)
    maf_frequency = np.linspace(0.0, 250.0, 5_001)
    single = _moving_average_response((maf_lengths[0],), maf_frequency, maf_fs)
    double = _moving_average_response(maf_lengths[:2], maf_frequency, maf_fs)
    cascade = _moving_average_response(maf_lengths, maf_frequency, maf_fs)
    tau = 0.020
    classical = -10.0 * np.log10(1.0 + (2.0 * np.pi * maf_frequency * tau) ** 2)

    harmonics = np.array([60.0, 120.0, 180.0])
    harmonic_db = np.interp(harmonics, maf_frequency, cascade)
    duration = 0.6
    drift_time = 0.3
    micro_fs = 2_000.0
    time = np.arange(int(duration * micro_fs)) / micro_fs
    inst_freq = np.where(
        time <= drift_time, 60.0, 60.0 + 4.0 * (time - drift_time) / (duration - drift_time)
    )
    phase = 2.0 * np.pi * np.cumsum(inst_freq) / micro_fs
    signal = np.sin(phase)
    nfft = 8_192
    spectrum = np.abs(np.fft.rfft(signal * np.hanning(signal.size), n=nfft))
    spectrum_freq = np.fft.rfftfreq(nfft, d=1.0 / micro_fs)
    band = (spectrum_freq >= 40.0) & (spectrum_freq <= 80.0)
    spectrum = spectrum[band]
    spectrum_freq = spectrum_freq[band]
    spectrum = spectrum / np.max(spectrum)
    return Scene09ExperimentResult(
        sample_rate,
        sample_period,
        analog_poles,
        digital_poles,
        digital_b,
        digital_a,
        cutoff_hz,
        digital_b,
        digital_a,
        digital_zeros,
        digital_poles,
        digital_gain,
        fir_b,
        np.array([1.0]),
        fir_zeros,
        fir_poles,
        fir_gain,
        omega,
        iir_mag,
        iir_phase,
        fir_mag,
        fir_phase,
        roc_poles,
        roc_regions,
        (0.65, 1.0, 1.15),
        impulse_n,
        impulse_responses,
        maf_fs,
        MAF_WINDOWS_SELECTED_S,
        maf_lengths,
        maf_frequency,
        single,
        double,
        cascade,
        classical,
        tau,
        1.0 / (2 * np.pi * tau),
        harmonic_db,
        alternative_lengths,
        MicrogridTransition(micro_fs, time, signal, inst_freq, spectrum_freq, spectrum, drift_time),
    )
