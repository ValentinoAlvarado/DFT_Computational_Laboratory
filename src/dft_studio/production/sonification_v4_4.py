from __future__ import annotations

import json
import math
import wave
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from dft_studio.production.picture_master_v4_4 import (
    load_provisional_picture_scene_durations,
)

FloatArray = NDArray[np.float64]
ComplexArray = NDArray[np.complex128]

SAMPLE_RATE_HZ = 48_000
BIT_DEPTH = 24
CHANNELS = 2
AUDIBLE_MIN_HZ = 20.0
AUDIBLE_MAX_HZ = 20_000.0
OUTPUT_GAIN = 0.34
QUADRATURE_SIDE_GAIN = 0.15
DEFAULT_CHUNK_SECONDS = 2.0


def logarithmic_frequency(
    progress: NDArray[np.floating] | float,
    *,
    f_min_hz: float = AUDIBLE_MIN_HZ,
    f_max_hz: float = AUDIBLE_MAX_HZ,
) -> FloatArray:
    """Map normalized progress monotonically onto an audible logarithmic Hz axis."""
    u = np.asarray(progress, dtype=np.float64)
    if not np.all(np.isfinite(u)):
        raise ValueError("progress must be finite.")
    if f_min_hz <= 0 or f_max_hz <= f_min_hz:
        raise ValueError("Frequency limits must satisfy 0 < f_min_hz < f_max_hz.")
    return f_min_hz * np.exp(np.clip(u, 0.0, 1.0) * math.log(f_max_hz / f_min_hz))


def exponential_phase(
    time_seconds: NDArray[np.floating],
    instantaneous_frequency_hz: NDArray[np.floating],
    *,
    phase0_rad: float = 0.0,
) -> FloatArray:
    """Integrate instantaneous frequency: phi(t)=phi0+2*pi*integral(f(t)dt)."""
    t = np.asarray(time_seconds, dtype=np.float64)
    f = np.asarray(instantaneous_frequency_hz, dtype=np.float64)
    if t.ndim != 1 or f.shape != t.shape or t.size == 0:
        raise ValueError("time and frequency must be non-empty equal-length vectors.")
    if not np.all(np.isfinite(t)) or not np.all(np.isfinite(f)) or np.any(f < 0):
        raise ValueError("time/frequency values must be finite and frequency non-negative.")
    if t.size == 1:
        return np.array([phase0_rad], dtype=np.float64)
    increments = 0.5 * (f[1:] + f[:-1]) * np.diff(t)
    return np.concatenate(
        (np.array([phase0_rad]), phase0_rad + 2.0 * np.pi * np.cumsum(increments))
    )


def log_sweep_phase(
    absolute_time_seconds: NDArray[np.floating],
    total_duration_seconds: float,
    *,
    f_min_hz: float = AUDIBLE_MIN_HZ,
    f_max_hz: float = AUDIBLE_MAX_HZ,
) -> tuple[FloatArray, FloatArray]:
    """Return f(t), phi(t) for one continuous exponential sweep over S01-S12."""
    t = np.asarray(absolute_time_seconds, dtype=np.float64)
    if total_duration_seconds <= 0:
        raise ValueError("total_duration_seconds must be positive.")
    if np.any(t < 0) or np.any(t > total_duration_seconds + 1e-9):
        raise ValueError("Absolute times must lie inside the global film timeline.")
    log_ratio = math.log(f_max_hz / f_min_hz)
    rate = log_ratio / total_duration_seconds
    frequency = f_min_hz * np.exp(rate * t)
    if abs(rate) < 1e-15:
        phase = 2.0 * np.pi * f_min_hz * t
    else:
        phase = 2.0 * np.pi * f_min_hz * np.expm1(rate * t) / rate
    return frequency, phase


def fold_alias_frequency(
    input_frequency_hz: NDArray[np.floating] | float,
    sampling_frequency_hz: float,
) -> FloatArray:
    """Fold input frequency into [0, fs/2], retaining physical Hz."""
    if not np.isfinite(sampling_frequency_hz) or sampling_frequency_hz <= 0:
        raise ValueError("sampling_frequency_hz must be positive and finite.")
    f = np.asarray(input_frequency_hz, dtype=np.float64)
    return np.abs((f + sampling_frequency_hz / 2.0) % sampling_frequency_hz
                  - sampling_frequency_hz / 2.0)


def _normalize_fixed_range(
    values: FloatArray,
    minimum: float,
    maximum: float,
) -> FloatArray:
    """Normalize against a declared scene-wide range, never a render chunk."""
    if not np.isfinite(minimum) or not np.isfinite(maximum) or maximum <= minimum:
        raise ValueError("Normalization bounds must be finite and increasing.")
    return np.clip((values - minimum) / (maximum - minimum), 0.0, 1.0)


def folded_log_sweep_phase(
    absolute_time_seconds: NDArray[np.floating],
    total_duration_seconds: float,
    sampling_frequency_hz: float,
    *,
    f_min_hz: float = AUDIBLE_MIN_HZ,
    f_max_hz: float = AUDIBLE_MAX_HZ,
) -> FloatArray:
    """Integrate the Nyquist-folded log sweep from programme time zero.

    The triangular alias-frequency trajectory is integrated analytically per
    Nyquist zone, so the phase does not restart when an audio render is chunked.
    """
    times = np.asarray(absolute_time_seconds, dtype=np.float64)
    if times.ndim != 1 or not np.all(np.isfinite(times)):
        raise ValueError("absolute_time_seconds must be a finite vector.")
    if total_duration_seconds <= 0.0:
        raise ValueError("total_duration_seconds must be positive.")
    if not np.isfinite(sampling_frequency_hz) or sampling_frequency_hz <= 0.0:
        raise ValueError("sampling_frequency_hz must be positive and finite.")
    if np.any(times < 0.0) or np.any(times > total_duration_seconds + 1e-9):
        raise ValueError("Times must lie within the global programme duration.")

    rate = math.log(f_max_hz / f_min_hz) / total_duration_seconds
    nyquist_hz = sampling_frequency_hz / 2.0
    zone_count = int(math.ceil(f_max_hz / nyquist_hz))
    integrated_alias = np.zeros_like(times)

    for zone in range(zone_count):
        zone_lower_hz = zone * nyquist_hz
        upper_hz = min((zone + 1) * nyquist_hz, f_max_hz)
        if upper_hz <= f_min_hz:
            continue

        lower_hz = max(zone_lower_hz, f_min_hz)
        start_time = math.log(lower_hz / f_min_hz) / rate
        end_time = min(
            total_duration_seconds,
            math.log(upper_hz / f_min_hz) / rate,
        )
        elapsed = np.clip(times - start_time, 0.0, end_time - start_time)
        frequency_at_start = f_min_hz * math.exp(rate * start_time)
        integrated_input = frequency_at_start * np.expm1(rate * elapsed) / rate

        if zone % 2 == 0:
            integrated_alias += integrated_input - zone_lower_hz * elapsed
        else:
            integrated_alias += upper_hz * elapsed - integrated_input

    return 2.0 * np.pi * integrated_alias


def _scene_complex_signal(
    scene_id: str,
    local_u: FloatArray,
    local_time_seconds: FloatArray,
    absolute_t: FloatArray,
    base_f_hz: FloatArray,
    base_phase_rad: FloatArray,
    total_duration_seconds: float,
    sample_rate_hz: int,
) -> ComplexArray:
    """Scene-specific complex envelope driven by the PDF's mathematical variables."""
    u = np.clip(local_u, 0.0, 1.0)
    local_t = local_time_seconds
    t = absolute_t
    omega_rad_s = 2.0 * np.pi * base_f_hz
    z = np.exp(1j * base_phase_rad).astype(np.complex128)

    if scene_id == "S01":
        # Heat equation: rectangular initial profile Fourier-sine coefficients,
        # with each mode decaying as exp(-alpha*n^2*tau).
        modal = np.zeros_like(u)
        modal_reference = 0.0
        for n in range(1, 10):
            coefficient = 2.0 / (n * np.pi) * (
                np.cos(n * np.pi / 3.0) - np.cos(2.0 * n * np.pi / 3.0)
            )
            modal_reference += abs(coefficient)
            modal += abs(coefficient) * np.exp(-(n * n) * u)
        modal /= max(modal_reference, 1e-12)
        z *= 0.24 + 0.76 * modal
        for n in range(1, 7):
            coefficient = 2.0 / (n * np.pi) * (
                np.cos(n * np.pi / 3.0) - np.cos(2.0 * n * np.pi / 3.0)
            )
            f_n = float(logarithmic_frequency((n - 1) / 5.0))
            decay = np.exp(-(n * n) * u)
            z += 0.055 * coefficient * decay * np.exp(1j * 2.0 * np.pi * f_n * t)

    elif scene_id == "S02":
        # PDF M2.4-M2.5: bilateral +k/-k phasors; unequal magnitudes
        # continuously open a degenerate segment into a proper ellipse.
        projection_residual = 0.12 + 0.16 * np.abs(np.sin(2.0 * np.pi * 3.0 * u))
        z *= 0.62 + 0.38 * np.cos(2.0 * np.pi * u) ** 2
        ellipse_imbalance = 0.40 * u
        for k in range(1, 10):
            f_k = float(logarithmic_frequency((k - 1) / 8.0))
            phase_positive = 2.0 * np.pi * f_k * t + k * 0.37
            phase_negative = -2.0 * np.pi * f_k * t - k * 0.21
            coefficient_positive = (0.07 / k) * (1.0 + ellipse_imbalance)
            coefficient_negative = (0.07 / k) * (1.0 - ellipse_imbalance)
            z += coefficient_positive * np.exp(1j * phase_positive)
            z += coefficient_negative * np.exp(1j * phase_negative)
        z += projection_residual * np.exp(1j * (base_phase_rad + np.pi / 2.0))

    elif scene_id == "S03":
        # Gaussian time/frequency duality and first-order LTI eigenvalue response.
        sigma_u = 0.22 + 0.06 * np.sin(np.pi * u) ** 2
        gaussian = np.exp(-0.5 * ((u - 0.5) / sigma_u) ** 2)
        a_per_s = 3.0
        H = 1.0 / (a_per_s + 1j * omega_rad_s)
        H_reference = 1.0 / np.sqrt(
            a_per_s**2 + (2.0 * np.pi * AUDIBLE_MIN_HZ) ** 2
        )
        z *= 0.12 + 0.88 * gaussian * np.abs(H) / H_reference
        z *= np.exp(1j * np.angle(H))
        z += 0.10 * np.exp(-0.5 * ((u - 0.5) / 0.12) ** 2) * np.exp(
            1j * (base_phase_rad + np.pi / 2.0)
        )

    elif scene_id == "S04":
        # PDF M4.3: L=5 m, M=1 kg, mu=1 kg/m, T=1 N; 18 SEM poles.
        # The PDF reports the pole count and index interval (-9 <= j <= 8),
        # not their numerical complex coordinates. Mode index is therefore
        # mapped monotonically to audio partial position, not labeled pole Hz.
        sem_indices = np.arange(-9, 9, dtype=np.float64)
        mode_positions = np.linspace(0.0, 1.0, sem_indices.size)
        mode_frequencies_hz = logarithmic_frequency(mode_positions)
        response = np.zeros_like(base_f_hz, dtype=np.complex128)
        packet_center = 0.50 + 0.12 * np.sin(2.0 * np.pi * u)
        packet_width = 0.18
        for index, frequency_hz in enumerate(mode_frequencies_hz):
            mode_weight = np.exp(
                -0.5 * ((mode_positions[index] - packet_center) / packet_width) ** 2
            )
            mode_phase = 2.0 * np.pi * frequency_hz * t + sem_indices[index] * 0.17
            response += mode_weight * np.exp(1j * mode_phase)
        response /= 18.0
        z *= 0.18 + 0.82 * response

    elif scene_id == "S05":
        # Sampling: exact 7 kHz -> 3 kHz alias under fs=10 kHz plus a folded sweep.
        sampling_hz = 10_000.0
        alias_hz = fold_alias_frequency(base_f_hz, sampling_hz)
        alias_energy = np.clip(alias_hz / (sampling_hz / 2.0), 0.0, 1.0)
        alias_phase = folded_log_sweep_phase(
            absolute_t,
            total_duration_seconds,
            sampling_hz,
        )
        z = (
            0.48 * np.exp(1j * base_phase_rad)
            + 0.28 * alias_energy * np.exp(1j * alias_phase)
        )
        # Complex alias sign: 7 kHz at fs=10 kHz maps to -3 kHz.
        # Its real cosine is indistinguishable from +3 kHz at sample instants.
        phase_7k = 2.0 * np.pi * 7000.0 * local_t
        phase_alias_minus_3k = -2.0 * np.pi * 3000.0 * local_t
        z += 0.10 * np.exp(1j * phase_7k) + 0.10 * np.exp(
            1j * phase_alias_minus_3k
        )
        # M5.3 quantization: the PDF gives Pe=Delta^2/12 and SQNR≈6.02B+1.76 dB.
        # B and V_FSR are unspecified, so no fictitious numeric noise tone is synthesized.

    elif scene_id == "S06":
        # PDF M6.3: N=2^20, direct DFT 1.10e12 vs FFT 1.05e7 products.
        fft_length = 2**20
        direct_products = 1.10e12
        fft_products = 1.05e7
        complexity_decades = np.log10(direct_products / fft_products)
        operation_progress = np.clip(u, 0.0, 1.0)
        z *= 0.34 + 0.66 * operation_progress

        # Twenty Cooley-Tukey butterfly stages enter over the scene.
        fft_stages = int(np.log2(fft_length))
        for stage in range(1, fft_stages + 1):
            stage_fraction = (stage - 1) / (fft_stages - 1)
            stage_progress = np.clip(fft_stages * u - (stage - 1), 0.0, 1.0)
            frequency_hz = float(logarithmic_frequency(stage_fraction))
            stage_phase = (
                2.0 * np.pi * frequency_hz * t
                - 2.0 * np.pi * stage * u
                + 2.0 * np.pi * complexity_decades * u
            )
            z += (
                0.018
                * stage_progress
                / np.sqrt(stage)
                * np.exp(1j * stage_phase)
            )

        # PDF M6.4 exact first sidelobe levels: Rectangular/Hann/Hamming/Blackman.
        sidelobe_db = np.array([-13.3, -31.5, -42.7, -58.1], dtype=np.float64)
        window_gains = 10.0 ** (sidelobe_db / 20.0)
        for index, gain in enumerate(window_gains):
            frequency_hz = float(logarithmic_frequency(index / 3.0))
            window_phase = 2.0 * np.pi * frequency_hz * t + index * np.pi / 4.0
            z += 0.12 * gain * np.exp(1j * window_phase)

    elif scene_id == "S07":
        # PDF M7.1-M7.4: measured contour curvature P95 and reconstruction RMS.
        curvature_p95_px_inv = np.interp(
            u,
            np.linspace(0.0, 1.0, 4),
            np.array([0.3694, 0.2175, 0.2083, 0.1949]),
        )
        rms_error_px = np.interp(
            u,
            np.linspace(0.0, 1.0, 6),
            np.array([161.28, 37.80, 10.28, 4.08, 1.75, 0.78]),
        )
        curvature_u = _normalize_fixed_range(
            np.log(curvature_p95_px_inv),
            np.log(0.1949),
            np.log(0.3694),
        )
        rms_gain = np.clip(rms_error_px / 161.28, 0.0, 1.0)
        contour_progress = 2.0 * np.pi * u
        z *= 0.25 + 0.75 * rms_gain
        z += 0.22 * np.exp(
            1j * (
                base_phase_rad
                + contour_progress
                + 0.35 * (curvature_u - 0.5)
            )
        )

    elif scene_id == "S08":
        # PDF M8.3-M8.4: unit-circle Bode response and three cascaded MAFs.
        # N=16 is an explicitly declared sonification-only window; the PDF does
        # not provide the hardware MAF length for this general demonstration.
        omega_digital = 2.0 * np.pi * base_f_hz / sample_rate_hz
        maf_length_audio_samples = 16
        denominator = 1.0 - np.exp(-1j * omega_digital)
        numerator = (
            1.0 - np.exp(-1j * maf_length_audio_samples * omega_digital)
        ) / maf_length_audio_samples
        H_maf = np.ones_like(omega_digital, dtype=np.complex128)
        nonzero = np.abs(denominator) > 1e-10
        H_maf[nonzero] = numerator[nonzero] / denominator[nonzero]
        H_maf[~nonzero] = 1.0
        H_cascade = H_maf**3
        z = np.abs(H_cascade) * np.exp(
            1j * (base_phase_rad + 3.0 * np.angle(H_maf))
        )

    elif scene_id == "S09":
        # PDF M9.1, M9.3-M9.5: 60->64 Hz drift, 50 Hz fundamental,
        # 3.45 Hz sidebands, plus the 50-500 Hz PMSM identification chirp.
        stokes_s0 = 1.0 + 0.18 * np.sin(2.0 * np.pi * u)
        stokes_s1 = 0.65 * np.cos(2.0 * np.pi * u)
        stokes_s2 = 0.45 * np.sin(4.0 * np.pi * u)
        stokes_s3 = 0.35 * np.cos(6.0 * np.pi * u)
        z *= stokes_s0 * (0.70 + 0.30 * np.abs(np.cos(2.0 * np.pi * u)))
        grid_frequency_hz = 60.0 + 4.0 * u
        pmsm_chirp_hz = 50.0 + 450.0 * u
        source_components = (
            (grid_frequency_hz, 0.08),
            (50.0, 0.07),
            (50.0 - 3.45, 0.05),
            (50.0 + 3.45, 0.05),
            (60.0, 0.04),
            (pmsm_chirp_hz, 0.08),
        )
        for component_frequency_hz, gain in source_components:
            z += gain * np.exp(
                1j * (2.0 * np.pi * component_frequency_hz * t)
            )

        # M9.2/M9.4 source bandwidths shape transfer envelopes; they are not tones.
        response_5khz = 1.0 / np.sqrt(1.0 + (base_f_hz / 5000.0) ** 2)
        lockin_500hz = 1.0 / np.sqrt(1.0 + (base_f_hz / 500.0) ** 2)
        subband_500hz = np.clip((500.0 - base_f_hz) / 500.0, 0.0, 1.0)
        subband_21hz = np.clip((21.0 - base_f_hz) / 21.0, 0.0, 1.0)
        z *= (
            0.65
            + 0.12 * response_5khz
            + 0.10 * lockin_500hz
            + 0.08 * subband_500hz
            + 0.05 * subband_21hz
        )

        # M9.6 RF cavity: source Q=500, fr=500 MHz, Rs=50 kOhm.
        # The dimensionless resonator coordinate u=omega/omega_r traverses 0..2
        # perceptually through the scene; fr=500 MHz remains source metadata.
        quality_factor = 500.0
        r_plus = 0.5 * (
            1j / quality_factor
            + np.sqrt(4.0 - 1.0 / quality_factor**2)
        )
        r_minus = 0.5 * (
            1j / quality_factor
            - np.sqrt(4.0 - 1.0 / quality_factor**2)
        )
        rf_u = np.clip(2.0 * u, 1e-6, 2.0)
        rf_impedance = (
            50_000.0
            * rf_u
            / (1j * quality_factor * (rf_u - r_plus) * (rf_u - r_minus))
        )
        rf_gain = np.clip(np.abs(rf_impedance) / 50_000.0, 0.0, 1.0)
        z += 0.06 * rf_gain * np.exp(
            1j * (base_phase_rad + np.angle(rf_impedance))
        )
        z += 0.08 * (stokes_s1 + 1j * stokes_s2) * np.exp(
            1j * (base_phase_rad + stokes_s3)
        )

    elif scene_id == "S10":
        # PDF M10.1/M10.3: sub-audio physical rates modulate an audible carrier.
        # 12 Hz SSVEP, 1.64 Hz body resonance and 10-15 Hz wheel band are AM rates,
        # not misrepresented as audible pure-tone pitches.
        eeg_ssvep_hz = 12.0
        body_resonance_hz = 1.64
        wheel_band_hz = 10.0 + 5.0 * u
        ssvep_modulation = 0.5 + 0.5 * np.sin(
            2.0 * np.pi * eeg_ssvep_hz * t
        )
        body_modulation = 0.5 + 0.5 * np.sin(
            2.0 * np.pi * body_resonance_hz * t
        )
        wheel_modulation = 0.5 + 0.5 * np.sin(
            2.0 * np.pi * wheel_band_hz * t
        )
        # M10.4 MRI repetition time TR=1 s drives a pulse envelope, not a tone.
        repetition_time_s = 1.0
        tr_phase_s = np.mod(t, repetition_time_s)
        acquisition_pulse = np.exp(-0.5 * (tr_phase_s / 0.06) ** 2)
        modulation_envelope = (
            0.58
            + 0.17 * ssvep_modulation
            + 0.13 * body_modulation
            + 0.12 * wheel_modulation
        )
        z = np.exp(1j * base_phase_rad) * modulation_envelope
        z *= 0.88 + 0.12 * acquisition_pulse
        # The PDF's 100 Hz bovine EEG sampling rate is metadata, not a 100 Hz tone.

    elif scene_id == "S11":
        # PDF M11.3 water-wave dispersion: omega^2 = g*k*tanh(k*h).
        # kh is dimensionless here; no physical water depth is asserted.
        kh_dimensionless = 0.08 + 18.0 * u
        dispersion_shape = np.sqrt(
            kh_dimensionless * np.tanh(kh_dimensionless)
        )
        dispersion_min = np.sqrt(0.08 * np.tanh(0.08))
        dispersion_max = np.sqrt(18.0 * np.tanh(18.0))
        dispersion_deviation = _normalize_fixed_range(
            dispersion_shape,
            dispersion_min,
            dispersion_max,
        )
        dispersion_phase = (
            base_phase_rad + 0.75 * kh_dimensionless + 0.25 * np.pi * dispersion_deviation
        )
        soliton_envelope = 1.0 / np.cosh(3.5 * (u - 0.5))
        # M11.4 directed graph: 1,970 existing + 252 added edges.
        graph_edge_count = 1970.0 + 252.0 * u
        graph_edge_density = graph_edge_count / 2222.0
        z = (
            0.28 * np.exp(1j * base_phase_rad)
            + 0.62 * soliton_envelope * np.exp(1j * dispersion_phase)
        )
        z += 0.08 * np.exp(1j * (dispersion_phase + np.pi / 2.0))
        z *= 0.94 + 0.06 * graph_edge_density

    elif scene_id == "S12":
        # PDF M12.1: sigma_t * sigma_omega >= 1/2.
        # sigma_t_norm is a dimensionless visual parameter, not recording seconds.
        sigma_t_norm = 0.08 + 0.18 * (0.5 + 0.5 * np.sin(2.0 * np.pi * u))
        sigma_omega_norm = 1.0 / (2.0 * sigma_t_norm)
        normalized_spread = _normalize_fixed_range(
            sigma_omega_norm,
            1.0 / (2.0 * 0.26),
            1.0 / (2.0 * 0.08),
        )
        gabor_envelope = 0.40 + 0.60 * np.exp(
            -0.5 * ((u - 0.5) / (0.20 + 0.12 * normalized_spread)) ** 2
        )
        z *= gabor_envelope
        z += 0.18 * np.exp(
            1j * (base_phase_rad + np.pi * np.sin(2.0 * np.pi * u))
        )

    else:
        raise KeyError(f"Unknown V4.4 scene profile: {scene_id}")

    return z


def synthesize_scene_chunk(
    scene_id: str,
    *,
    global_start_seconds: float,
    chunk_start_seconds: float,
    chunk_frames: int,
    scene_duration_seconds: float,
    total_duration_seconds: float,
    sample_rate_hz: int = SAMPLE_RATE_HZ,
) -> FloatArray:
    """Render one stereo chunk; global progress controls the continuous 20 Hz-20 kHz sweep."""
    if chunk_frames <= 0 or scene_duration_seconds <= 0 or total_duration_seconds <= 0:
        raise ValueError("Frame count and durations must be positive.")
    local_time = (
        chunk_start_seconds
        + np.arange(chunk_frames, dtype=np.float64) / sample_rate_hz
    )
    absolute_time = global_start_seconds + local_time
    u_local = np.clip(local_time / scene_duration_seconds, 0.0, 1.0)
    u_global = np.clip(absolute_time / total_duration_seconds, 0.0, 1.0)
    base_frequency = logarithmic_frequency(u_global)
    _, base_phase = log_sweep_phase(absolute_time, total_duration_seconds)
    scene_signal = _scene_complex_signal(
        scene_id,
        u_local,
        local_time,
        absolute_time,
        base_frequency,
        base_phase,
        total_duration_seconds,
        sample_rate_hz,
    )
    # Return to the same continuous complex-exponential carrier at each scene
    # boundary. This prevents 12 independent fade-outs/fade-ins and keeps the
    # S01-S12 sweep audible without a repeated silence notch.
    base_carrier = np.exp(1j * base_phase)
    boundary_window_seconds = 0.050
    start_blend = np.clip(local_time / boundary_window_seconds, 0.0, 1.0)
    end_blend = np.clip(
        (scene_duration_seconds - local_time) / boundary_window_seconds,
        0.0,
        1.0,
    )
    blend = np.minimum(start_blend, end_blend)
    blend = blend * blend * (3.0 - 2.0 * blend)
    z = base_carrier + blend * (scene_signal - base_carrier)
    # Apply only a programme-level fade at the actual film endpoints. The
    # complex carrier remains present at every S01-S12 scene boundary.
    programme_fade_seconds = 0.050
    programme_in = np.clip(absolute_time / programme_fade_seconds, 0.0, 1.0)
    programme_out = np.clip(
        (total_duration_seconds - absolute_time) / programme_fade_seconds,
        0.0,
        1.0,
    )
    programme_fade = np.minimum(programme_in, programme_out)
    z *= programme_fade
    # Real component is the mono-compatible mid signal; imaginary component
    # contributes a quieter side signal so phase is audible spatially.
    mid = z.real
    side = QUADRATURE_SIDE_GAIN * z.imag
    stereo = np.column_stack((mid + side, mid - side))
    # Fixed gain across all scenes; soft limiting controls peaks without
    # normalizing each track independently and destroying cross-scene dynamics.
    return OUTPUT_GAIN * np.tanh(1.35 * stereo) / math.tanh(1.35)


def _pcm24_bytes(stereo: FloatArray) -> bytes:
    clipped = np.clip(stereo, -0.999999, 0.999999)
    integers = np.rint(clipped * 8_388_607.0).astype("<i4")
    byte_view = integers.view(np.uint8).reshape(-1, 4)
    return byte_view[:, :3].copy().tobytes()


def _write_scene(
    path: Path,
    scene_id: str,
    *,
    offset_seconds: float,
    scene_duration_seconds: float,
    total_duration_seconds: float,
    sample_rate_hz: int,
    chunk_seconds: float,
) -> dict[str, Any]:
    chunk_frames = max(1024, int(chunk_seconds * sample_rate_hz))
    total_frames = int(round(scene_duration_seconds * sample_rate_hz))
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(CHANNELS)
        wav.setsampwidth(BIT_DEPTH // 8)
        wav.setframerate(sample_rate_hz)
        for start_frame in range(0, total_frames, chunk_frames):
            frames = min(chunk_frames, total_frames - start_frame)
            chunk_start = start_frame / sample_rate_hz
            audio = synthesize_scene_chunk(
                scene_id,
                global_start_seconds=offset_seconds,
                chunk_start_seconds=chunk_start,
                chunk_frames=frames,
                scene_duration_seconds=scene_duration_seconds,
                total_duration_seconds=total_duration_seconds,
                sample_rate_hz=sample_rate_hz,
            )
            wav.writeframes(_pcm24_bytes(audio))
    return {
        "scene_id": scene_id,
        "file": path.name,
        "duration_seconds": round(total_frames / sample_rate_hz, 6),
        "sample_rate_hz": sample_rate_hz,
        "bit_depth": BIT_DEPTH,
        "channels": CHANNELS,
        "global_start_seconds": round(offset_seconds, 6),
        "global_end_seconds": round(offset_seconds + total_frames / sample_rate_hz, 6),
        "frequency_start_hz": round(
            float(logarithmic_frequency(offset_seconds / total_duration_seconds)), 6
        ),
        "frequency_end_hz": round(
            float(
                logarithmic_frequency(
                    (offset_seconds + total_frames / sample_rate_hz)
                    / total_duration_seconds
                )
            ),
            6,
        ),
    }



def load_approved_scene_durations(
    edl_path: Path,
    *,
    timeline_path: Path = Path("production/manifests/timeline_v4_4_draft.json"),
) -> dict[str, float]:
    """Load all scene time, including shot, demonstration and transition segments."""
    edl = json.loads(edl_path.read_text(encoding="utf-8"))
    if edl.get("approved") is not True:
        raise ValueError("The EDL must be approved before full-programme rendering.")
    target_seconds = edl.get("programme_target_seconds")
    if target_seconds != 3096:
        raise ValueError("The approved feature EDL must target exactly 3096 seconds (51:36).")
    segments = edl.get("programme_segments")
    if not isinstance(segments, list) or not segments:
        raise ValueError("The approved EDL must contain programme_segments.")
    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))
    expected_shots = [(shot["shot_id"], shot["scene_id"]) for shot in timeline["shots"]]
    shot_segments = [segment for segment in segments if segment.get("kind") == "shot"]
    actual_shots = [(segment.get("shot_id"), segment.get("scene_id")) for segment in shot_segments]
    if len(expected_shots) != 52 or actual_shots != expected_shots:
        raise ValueError("EDL must contain the canonical 52 shot IDs in source order.")
    transitions = [segment for segment in segments if segment.get("kind") == "transition"]
    if len(transitions) != 12:
        raise ValueError("The approved EDL must contain exactly 12 scene transitions.")
    if any(
        not isinstance(item.get("duration_seconds"), (int, float))
        or not math.isclose(float(item["duration_seconds"]), 10.0, abs_tol=1.0 / 60.0)
        for item in transitions
    ):
        raise ValueError("Each approved scene transition must be 10 seconds.")
    result = {f"SC{index:02d}": 0.0 for index in range(1, 13)}
    cursor = 0.0
    last_scene_order = 0
    last_kind_rank = -1
    transition_scenes: set[str] = set()
    totals = {"shot": 0.0, "demonstration": 0.0, "transition": 0.0}
    seen_segment_ids: set[str] = set()
    for segment in segments:
        segment_id = segment.get("segment_id")
        kind = segment.get("kind")
        scene_id = segment.get("scene_id")
        start = segment.get("start_seconds")
        duration = segment.get("duration_seconds")
        if not isinstance(segment_id, str) or not segment_id or segment_id in seen_segment_ids:
            raise ValueError("EDL segment IDs must be non-empty and unique.")
        seen_segment_ids.add(segment_id)
        if kind not in totals:
            raise ValueError(f"Unsupported EDL segment kind: {kind!r}.")
        if scene_id not in result:
            raise ValueError(f"EDL segment {segment_id} must map to SC01-SC12.")
        scene_order = int(scene_id[2:])
        if scene_order < last_scene_order or scene_order > last_scene_order + 1:
            raise ValueError(
                "Programme segments must follow contiguous SC01-SC12 scene order."
            )
        if scene_order != last_scene_order:
            last_kind_rank = -1
            last_scene_order = scene_order
        kind_rank = {"shot": 0, "demonstration": 1, "transition": 2}[kind]
        if kind_rank < last_kind_rank:
            raise ValueError(
                f"EDL segment {segment_id} is out of order within {scene_id}; "
                "shots must precede demonstrations, and transitions must close a scene."
            )
        last_kind_rank = kind_rank
        if kind == "transition":
            if scene_id in transition_scenes:
                raise ValueError(f"{scene_id} has more than one transition.")
            transition_scenes.add(scene_id)
        if (
            not isinstance(start, (int, float))
            or isinstance(start, bool)
            or not math.isfinite(start)
            or not isinstance(duration, (int, float))
            or isinstance(duration, bool)
            or not math.isfinite(duration)
            or duration <= 0
        ):
            raise ValueError(f"EDL segment {segment_id} has invalid measured start/duration.")
        if not math.isclose(float(start), cursor, abs_tol=1.0 / 60.0):
            raise ValueError(f"EDL segment {segment_id} introduces a gap or overlap at {start}.")
        if segment.get("timing_source") != "APPROVED_EDL":
            raise ValueError(f"EDL segment {segment_id} timing is not approved.")
        frame_duration = float(duration) * 60.0
        if not math.isclose(frame_duration, round(frame_duration), abs_tol=1e-6):
            raise ValueError(f"EDL segment {segment_id} duration is not aligned to 60 fps.")
        result[scene_id] += float(duration)
        totals[kind] += float(duration)
        cursor += float(duration)
    if transition_scenes != set(result):
        raise ValueError("Each scene SC01-SC12 must end with exactly one transition.")
    tolerance = 1.0 / 60.0
    if not math.isclose(totals["shot"], 2736.0, abs_tol=tolerance):
        raise ValueError("Shot segments must total 2736 seconds (45:36).")
    if not math.isclose(totals["demonstration"], 240.0, abs_tol=tolerance):
        raise ValueError("Demonstration segments must total 240 seconds (04:00).")
    if not math.isclose(totals["transition"], 120.0, abs_tol=tolerance):
        raise ValueError("Transition segments must total 120 seconds (02:00).")
    if not math.isclose(cursor, float(target_seconds), abs_tol=tolerance):
        raise ValueError("Programme segments do not total the official 51:36 runtime.")
    return result

def render_sonification(
    output_dir: Path,
    *,
    mode: str = "preview",
    timeline_path: Path = Path("production/manifests/timeline_v4_4_draft.json"),
    profiles_path: Path = Path("production/audio/sonification_profiles_v4_4.json"),
    source_shot_manifest_path: Path = Path(
        "outputs/v4_4_audio_assets/v4_4_narration_manifest.json"
    ),
    preview_seconds_per_scene: float = 10.0,
    demo_seconds_per_scene: float = 20.0,
    transition_seconds_per_scene: float = 10.0,
    edl_path: Path | None = None,
    provisional_edl_path: Path | None = None,
    keep_scene_tracks: bool = False,
    sample_rate_hz: int = SAMPLE_RATE_HZ,
    chunk_seconds: float = DEFAULT_CHUNK_SECONDS,
) -> dict[str, Any]:
    if sample_rate_hz < 44_100:
        raise ValueError("Use at least 44.1 kHz to preserve the upper audible sweep.")
    profiles = json.loads(profiles_path.read_text(encoding="utf-8"))
    profile_ids = [item["scene_id"] for item in profiles["scene_profiles"]]
    if profile_ids != [f"S{i:02d}" for i in range(1, 13)]:
        raise ValueError("The sound profile manifest must contain S01-S12 in order.")

    timeline_data = json.loads(timeline_path.read_text(encoding="utf-8"))
    shots = timeline_data["shots"]
    source_data = json.loads(source_shot_manifest_path.read_text(encoding="utf-8"))
    source_shots = source_data["shots"]
    if [shot["shot_id"] for shot in shots] != [
        shot["shot_id"] for shot in source_shots
    ]:
        raise ValueError(
            "The V4.4 timeline and source-PDF extraction must contain the same 52 shots in order."
        )
    source_by_id = {shot["shot_id"]: shot for shot in source_shots}
    shot_mapping = []
    for shot in shots:
        source_shot = source_by_id[shot["shot_id"]]
        scene_id = shot["scene_id"].replace("SC", "S")
        if source_shot.get("scene_id") != scene_id:
            raise ValueError(
                f"PDF scene {source_shot.get('scene_id')} does not match "
                f"timeline scene {shot['scene_id']} for {shot['shot_id']}."
            )
        if scene_id not in profile_ids:
            raise ValueError(
                f"No mathematical sonification profile exists for {shot['shot_id']}."
            )
        shot_mapping.append(
            {
                "shot_id": shot["shot_id"],
                "scene_id": shot["scene_id"],
                "source_scene_id": source_shot["scene_id"],
                "manim_class": shot["manim_class"],
                "visual_title": shot["title"],
                "source_pdf_page": source_shot["source_page"],
                "source_visual_direction": source_shot["visual_direction"],
                "source_equations_and_verified_data": (
                    source_shot["equations_and_verified_data"]
                ),
                "sonification_profile": scene_id,
                "audio_mapping_status": "SOURCE_LINKED__SCENE_PROFILE_PARAMETERIZED",
            }
        )

    if mode == "preview":
        durations = {f"SC{i:02d}": preview_seconds_per_scene for i in range(1, 13)}
        allocation_status = "12 x preview duration; not film runtime"
    elif mode == "full":
        if edl_path is None:
            raise ValueError(
                "Full programme render requires --edl with approved, measured shot durations. "
                "Use --mode preview for design previews."
            )
        durations = load_approved_scene_durations(edl_path, timeline_path=timeline_path)
        allocation_status = "approved EDL with measured media durations"
    elif mode == "provisional":
        if provisional_edl_path is None:
            raise ValueError(
                "Provisional mode requires --picture-edl generated by the 51:36 picture assembler."
            )
        durations = load_provisional_picture_scene_durations(
            provisional_edl_path,
            timeline_path=timeline_path,
        )
        allocation_status = (
            "PROVISIONAL_PICTURE_EDL__NO_RECORDED_VOICEOVER_OR_AUDIO_LOCK"
        )
    else:
        raise ValueError("mode must be 'preview', 'provisional', or 'full'.")

    total_duration = sum(durations.values())
    output_dir.mkdir(parents=True, exist_ok=True)
    scene_files = []
    offset = 0.0
    for index, duration in enumerate(durations.values(), start=1):
        scene_id = f"S{index:02d}"
        row = _write_scene(
            output_dir / f"{scene_id}_parametric.wav",
            scene_id,
            offset_seconds=offset,
            scene_duration_seconds=duration,
            total_duration_seconds=total_duration,
            sample_rate_hz=sample_rate_hz,
            chunk_seconds=chunk_seconds,
        )
        scene_files.append(row)
        offset += duration

    # Concatenate PCM frames without re-encoding; the global exponential carrier
    # has continuous integrated phase at each scene boundary.
    master_path = output_dir / "V4_4_PARAMETRIC_SONIFICATION_MASTER.wav"
    with wave.open(str(master_path), "wb") as master:
        master.setnchannels(CHANNELS)
        master.setsampwidth(BIT_DEPTH // 8)
        master.setframerate(sample_rate_hz)
        for row in scene_files:
            scene_path = output_dir / row["file"]
            with wave.open(str(scene_path), "rb") as source:
                while True:
                    frames = source.readframes(65_536)
                    if not frames:
                        break
                    master.writeframes(frames)
            if mode == "provisional" and not keep_scene_tracks:
                scene_path.unlink(missing_ok=True)

    scene_manifest = []
    for row in scene_files:
        item = dict(row)
        if mode == "provisional" and not keep_scene_tracks:
            item["generated_file_name"] = item.pop("file")
            item["file_retained"] = False
        else:
            item["file_retained"] = True
        scene_manifest.append(item)

    manifest = {
        "schema_version": "1.0.0",
        "project": "DFT-STUDIO V4.4",
        "mode": mode,
        "master_file": master_path.name,
        "total_duration_seconds": round(total_duration, 6),
        "total_duration_timecode": (
            f"{int(total_duration // 3600):02d}:"
            f"{int((total_duration % 3600) // 60):02d}:"
            f"{total_duration % 60:06.3f}"
        ),
        "sample_rate_hz": sample_rate_hz,
        "bit_depth": BIT_DEPTH,
        "channels": CHANNELS,
        "audible_sweep_hz": [AUDIBLE_MIN_HZ, AUDIBLE_MAX_HZ],
        "angular_frequency_definition": "omega_rad_s = 2*pi*f_hz",
        "complex_exponential_definition": "z(t)=A(t)*exp(j*phi(t)); dphi/dt=omega_rad_s(t)",
        "global_sweep_definition": (
            "f_hz(t)=20*(20000/20)^(t/total_duration); "
            "phi(t)=2*pi*integral_0^t f_hz(tau) d tau"
        ),
        "stereo_definition": (
            "mid=Re(z); side=0.15*Im(z); L=mid+side; R=mid-side"
        ),
        "allocation_status": allocation_status,
        "scene_durations": scene_manifest,
        "lossless_scene_tracks_retained": keep_scene_tracks or mode != "provisional",
        "scene_parameter_profiles": profiles["scene_profiles"],
        "shot_mapping": shot_mapping,
        "voiceover_included": False,
        "music_included": False,
        "final_mix": False,
        "notes": [
            "This is a mathematical sonification bed, not decorative generic SFX.",
            "The main complex exponential sweeps continuously from 20 Hz to 20 kHz over S01-S12.",
            (
                "Each scene modulates amplitude, instantaneous frequency, phase, harmonics "
                "or transfer response from its mathematical subject."
            ),
            (
                "For non-acoustic source variables, the audible frequency is an explicitly "
                "declared monotone transposition, not a claim that the physical variable "
                "is already in Hz."
            ),
            (
                "Full programme mode requires an approved EDL with measured shot durations; "
                "text-derived timing estimates are not accepted."
            ),
            (
                "The master is a sound-design stem without recorded narration and is not "
                "the final film mix."
            ),
        ],
    }
    (output_dir / "sonification_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return manifest


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description="Generate data-driven complex-exponential sonification for V4.4 S01-S12."
    )
    parser.add_argument(
        "--mode",
        choices=("preview", "provisional", "full"),
        default="preview",
    )
    parser.add_argument("--out-dir", type=Path, default=Path("outputs/v4_4_sonification"))
    parser.add_argument(
        "--timeline",
        type=Path,
        default=Path("production/manifests/timeline_v4_4_draft.json"),
    )
    parser.add_argument(
        "--profiles",
        type=Path,
        default=Path("production/audio/sonification_profiles_v4_4.json"),
    )
    parser.add_argument(
        "--edl",
        type=Path,
        default=None,
        help="Approved EDL JSON with measured media durations; required for --mode full.",
    )
    parser.add_argument(
        "--picture-edl",
        type=Path,
        default=None,
        help="Explicitly provisional 51:36 picture schedule; never treated as audio approval.",
    )
    parser.add_argument(
        "--source-shot-manifest",
        type=Path,
        default=Path("outputs/v4_4_audio_assets/v4_4_narration_manifest.json"),
    )
    parser.add_argument("--preview-seconds-per-scene", type=float, default=10.0)
    parser.add_argument("--demo-seconds-per-scene", type=float, default=20.0)
    parser.add_argument("--transition-seconds-per-scene", type=float, default=10.0)
    parser.add_argument("--sample-rate-hz", type=int, default=SAMPLE_RATE_HZ)
    parser.add_argument("--chunk-seconds", type=float, default=DEFAULT_CHUNK_SECONDS)
    args = parser.parse_args()

    if args.preview_seconds_per_scene <= 0 or args.chunk_seconds <= 0:
        parser.error("Scene and chunk durations must be positive.")
    manifest = render_sonification(
        args.out_dir,
        mode=args.mode,
        timeline_path=args.timeline,
        profiles_path=args.profiles,
        source_shot_manifest_path=args.source_shot_manifest,
        preview_seconds_per_scene=args.preview_seconds_per_scene,
        demo_seconds_per_scene=args.demo_seconds_per_scene,
        transition_seconds_per_scene=args.transition_seconds_per_scene,
        edl_path=args.edl,
        provisional_edl_path=args.picture_edl,
        sample_rate_hz=args.sample_rate_hz,
        chunk_seconds=args.chunk_seconds,
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
