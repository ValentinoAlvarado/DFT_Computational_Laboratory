"""Reproducible numerical models for film scene 10 (30:51–34:21).

Published values are recorded as provenance, never manufactured by this module.
Synthetic demonstrations are explicitly S1 and are intended for the film's
visual argument, not as a reanalysis of proprietary source measurements.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
from numpy.typing import ArrayLike, NDArray

FloatArray = NDArray[np.float64]


@dataclass(frozen=True)
class MicrogridDriftResult:
    time_s: FloatArray
    voltage_pu: FloatArray
    instantaneous_frequency_hz: FloatArray
    frequency_axis_hz: FloatArray
    spectrogram_db: dict[str, FloatArray]
    leakage_db: dict[str, float]
    sample_rate_hz: float
    acquisition_sample_rate_hz: float
    drift_time_s: float
    evidence_class: str = "S1"


@dataclass(frozen=True)
class WindFarmResult:
    time_s: FloatArray
    power_pu: FloatArray
    slow_envelope_pu: FloatArray
    wavelet_detail_pu: FloatArray
    detail_scales: dict[str, FloatArray]
    omega_rad_s: FloatArray
    transfer_magnitude: FloatArray
    transfer_parameters: dict[str, float]
    evidence_class: str = "S1"


@dataclass(frozen=True)
class FBGAndPMSMResult:
    time_s: FloatArray
    fbg_features: FloatArray
    fbg_labels_synthetic: NDArray[np.int64]
    fbg_cluster_labels_synthetic: NDArray[np.int64]
    fbg_silhouette_synthetic: float
    fbg_psd_frequency_hz: FloatArray
    fbg_psd_by_regime: FloatArray
    chirp_time_s: FloatArray
    chirp_input: FloatArray
    chirp_output: FloatArray
    chirp_frequency_hz: FloatArray
    chirp_response_magnitude: FloatArray
    resonance_frequencies_hz: FloatArray
    fitted_resonance_frequencies_hz: FloatArray
    fitted_damping_ratios: FloatArray
    chirp_nls_rmse: float
    evidence_class: str = "S1"


@dataclass(frozen=True)
class SuspensionResult:
    time_s: FloatArray
    road_m: FloatArray
    sprung_displacement_m: dict[str, FloatArray]
    unsprung_displacement_m: dict[str, FloatArray]
    sprung_acceleration_m_s2: dict[str, FloatArray]
    damping_n_s_m: dict[str, FloatArray]
    rms_sprung_acceleration_m_s2: dict[str, float]
    rms_suspension_travel_m: dict[str, float]
    controller_update_hz: float
    evidence_class: str = "S1"


def _validate_positive(name: str, value: float) -> None:
    if not np.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be finite and positive")


def _smoothstep(x: FloatArray) -> FloatArray:
    clipped = np.clip(x, 0.0, 1.0)
    return clipped * clipped * (3.0 - 2.0 * clipped)


def _harmonic_signal(
    time_s: FloatArray,
    frequency_hz: FloatArray,
    *,
    include_interharmonic: bool = True,
) -> FloatArray:
    phase = 2.0 * np.pi * np.cumsum(frequency_hz) * (time_s[1] - time_s[0])
    signal = (
        np.sin(phase)
        + 0.055 * np.sin(3.0 * phase + 0.17)
        + 0.025 * np.sin(5.0 * phase - 0.31)
        + 0.012 * np.sin(7.0 * phase + 0.41)
    )
    if include_interharmonic:
        signal += 0.018 * np.sin(2.0 * np.pi * 173.5 * time_s + 0.23)
    return signal.astype(np.float64)


def _frame_spectrum(
    signal: FloatArray,
    sample_rate_hz: float,
    center_index: int,
    window_size: int,
    frequency_axis_hz: FloatArray,
) -> FloatArray:
    left = center_index - window_size // 2
    right = left + window_size
    segment = np.zeros(window_size, dtype=np.float64)
    src_left = max(0, left)
    src_right = min(signal.size, right)
    if src_right > src_left:
        segment[src_left - left : src_right - left] = signal[src_left:src_right]
    spectrum = np.abs(np.fft.rfft(segment)) / max(window_size / 2.0, 1.0)
    native_frequency = np.fft.rfftfreq(window_size, d=1.0 / sample_rate_hz)
    return np.interp(frequency_axis_hz, native_frequency, spectrum, left=0.0, right=0.0)


def _leakage_db(signal: FloatArray, sample_rate_hz: float, n_samples: int, tone_hz: float) -> float:
    """Energy outside the ±1-bin main lobe for a single coherent reference tone."""
    n_samples = min(max(8, int(n_samples)), signal.size)
    segment = signal[-n_samples:]
    spectrum = np.abs(np.fft.rfft(segment * np.ones(n_samples))) ** 2
    frequency = np.fft.rfftfreq(n_samples, d=1.0 / sample_rate_hz)
    main = np.abs(frequency - tone_hz) <= (sample_rate_hz / n_samples) * 1.01
    leakage = float(np.sum(spectrum[~main]))
    total = float(np.sum(spectrum))
    return 10.0 * np.log10(max(leakage, np.finfo(float).tiny) / max(total, np.finfo(float).tiny))


def simulate_microgrid_drift_stfft(
    fs: float = 100_000.0,
    t_drift: float = 0.18,
    *,
    duration_s: float = 0.42,
    display_fs: float = 10_000.0,
    seed: int = 42,
) -> MicrogridDriftResult:
    """S1 signal/spectrum demonstration of a 60→64 Hz naval-grid drift.

    The published 100 kHz sampling and 60→64 Hz event are source metadata.
    The model uses a known analytic frequency trajectory to isolate the effect
    of window adaptation. It is *not* a reproduction of the S-TPAS eigenvalue
    estimator or the paper's measured voltage waveform.
    """
    _validate_positive("fs", fs)
    _validate_positive("display_fs", display_fs)
    if display_fs > fs:
        raise ValueError("display_fs cannot exceed acquisition fs")
    if not 0 < t_drift < duration_s:
        raise ValueError("t_drift must lie inside the signal duration")
    if duration_s <= 0.25:
        raise ValueError("duration_s must exceed 0.25 s for the 12-cycle comparison")
    if seed < 0:
        raise ValueError("seed must be nonnegative")

    rng = np.random.default_rng(seed)
    n = int(round(fs * duration_s))
    time = np.arange(n, dtype=np.float64) / fs
    drift = _smoothstep((time - t_drift) / 0.025)
    frequency = 60.0 + 4.0 * drift
    voltage = _harmonic_signal(time, frequency)
    voltage += rng.normal(0.0, 2.0e-4, n)

    decimation = max(1, int(round(fs / display_fs)))
    shown_time = time[::decimation]
    shown_voltage = voltage[::decimation]
    shown_frequency = frequency[::decimation]
    f_axis = np.linspace(0.0, 2000.0, 501, dtype=np.float64)

    centers = np.linspace(0.205, min(duration_s - 0.105, 0.36), 16)
    surfaces: dict[str, FloatArray] = {
        "mpm_schematic": np.zeros((centers.size, f_axis.size), dtype=np.float64),
        "fixed_stfft": np.zeros((centers.size, f_axis.size), dtype=np.float64),
        "standard_dft_12_cycles": np.zeros((centers.size, f_axis.size), dtype=np.float64),
        "adaptive_stfft_oracle_s1": np.zeros((centers.size, f_axis.size), dtype=np.float64),
    }
    for row, center_s in enumerate(centers):
        idx = int(round(center_s * fs))
        f0 = float(frequency[min(max(idx, 0), n - 1)])
        n_fixed = int(round(0.025 * fs))
        n_standard = int(round(12.0 * fs / 60.0))
        n_adaptive = int(round(fs / f0))
        surfaces["fixed_stfft"][row] = _frame_spectrum(voltage, fs, idx, n_fixed, f_axis)
        surfaces["standard_dft_12_cycles"][row] = _frame_spectrum(
            voltage, fs, idx, n_standard, f_axis
        )
        surfaces["adaptive_stfft_oracle_s1"][row] = _frame_spectrum(
            voltage, fs, idx, n_adaptive, f_axis
        )

        # MPM panel is a deliberately schematic peak-resolution reference, not
        # a local implementation of Matrix Pencil or a reproduction of Fig. 14.
        peak = np.zeros_like(f_axis)
        for harmonic in (1, 3, 5, 7):
            f_h = harmonic * f0
            if f_h <= f_axis[-1]:
                width = 8.0 + 0.035 * f_h
                peak += (1.0 / harmonic) * np.exp(-0.5 * ((f_axis - f_h) / width) ** 2)
        surfaces["mpm_schematic"][row] = peak

    # A pure, single-tone reference isolates spectral leakage from true
    # interharmonics. The adaptive window contains one exact instantaneous cycle.
    t_probe = time[-int(round(0.05 * fs)) :]
    f_probe = float(frequency[-1])
    tone = np.sin(2.0 * np.pi * f_probe * t_probe)
    fixed_n = int(round(0.025 * fs))
    adaptive_n = int(round(fs / f_probe))
    leakage = {
        "fixed_25ms": _leakage_db(tone, fs, fixed_n, f_probe),
        "adaptive_one_cycle_oracle_s1": _leakage_db(tone, fs, adaptive_n, f_probe),
    }

    # Normalize each panel row to dBFS for meaningful 3D visualization.
    spectra_db = {
        key: 20.0 * np.log10(np.maximum(value, 1.0e-8)) for key, value in surfaces.items()
    }
    return MicrogridDriftResult(
        time_s=shown_time,
        voltage_pu=shown_voltage,
        instantaneous_frequency_hz=shown_frequency,
        frequency_axis_hz=f_axis,
        spectrogram_db=spectra_db,
        leakage_db=leakage,
        sample_rate_hz=float(display_fs),
        acquisition_sample_rate_hz=float(fs),
        drift_time_s=float(t_drift),
    )


def _haar_decompose(signal: FloatArray, levels: int = 4) -> dict[str, FloatArray]:
    """Compactly-supported Haar multiresolution decomposition (Mallat tree)."""
    current = np.asarray(signal, dtype=np.float64)
    details: dict[str, FloatArray] = {}
    scale = 0
    for level in range(1, levels + 1):
        if current.size < 2:
            break
        usable = current.size - current.size % 2
        paired = current[:usable].reshape(-1, 2)
        approximation = np.sum(paired, axis=1) / np.sqrt(2.0)
        detail = (paired[:, 0] - paired[:, 1]) / np.sqrt(2.0)
        details[f"D{level}"] = detail
        current = approximation
        scale = level
    details[f"A{scale}"] = current
    return details


def _lowpass_exponential(signal: FloatArray, alpha: float) -> FloatArray:
    output = np.empty_like(signal)
    output[0] = signal[0]
    for index in range(1, signal.size):
        output[index] = alpha * signal[index] + (1.0 - alpha) * output[index - 1]
    return output


def simulate_wind_farm_mallat(
    *,
    fs: float = 64.0,
    duration_s: float = 64.0,
    mean_power_pu: float = 0.58,
    seed: int = 2026,
    vf: float = 1.0,
    tau_f_s: float = 0.45,
) -> WindFarmResult:
    """S1 wind-power AM/FM-like trace plus Mallat/Haar detail hierarchy."""
    _validate_positive("fs", fs)
    _validate_positive("duration_s", duration_s)
    _validate_positive("tau_f_s", tau_f_s)
    if not 0.05 <= mean_power_pu <= 1.0:
        raise ValueError("mean_power_pu must be between 0.05 and 1.0")
    n = int(round(fs * duration_s))
    time = np.arange(n, dtype=np.float64) / fs
    rng = np.random.default_rng(seed)
    white = rng.normal(0.0, 1.0, n)
    turbulence = _lowpass_exponential(white, alpha=min(1.0, 1.0 / (fs * 0.18)))
    turbulence /= max(float(np.std(turbulence)), 1.0e-12)
    slow_am = 1.0 + 0.18 * np.sin(2.0 * np.pi * 0.025 * time)
    power = mean_power_pu * slow_am + 0.055 * turbulence
    power = np.clip(power, 0.03, 0.98)
    envelope = _lowpass_exponential(power, alpha=min(1.0, 1.0 / (fs * 2.0)))
    detail = power - envelope
    coeffs = _haar_decompose(detail, levels=5)

    omega = np.logspace(-2, 3, 256, dtype=np.float64)
    magnitude = float(vf) / np.power(1.0 + (omega * float(tau_f_s)) ** 2, 5.0 / 12.0)
    return WindFarmResult(
        time_s=time,
        power_pu=power,
        slow_envelope_pu=envelope,
        wavelet_detail_pu=detail,
        detail_scales=coeffs,
        omega_rad_s=omega,
        transfer_magnitude=magnitude,
        transfer_parameters={"V_F": float(vf), "T_F_s": float(tau_f_s), "exponent": 5.0 / 6.0},
    )


def _resonant_response(
    frequency_hz: FloatArray,
    resonances_hz: FloatArray,
) -> FloatArray:
    response = np.ones_like(frequency_hz, dtype=np.complex128)
    for resonance in resonances_hz:
        damping_ratio = 0.035 + 0.00002 * resonance
        ratio = frequency_hz / resonance
        response *= 1.0 / (1.0 - ratio**2 + 1j * 2.0 * damping_ratio * ratio)
    return response



def _kmeans_with_silhouette(
    features: FloatArray, clusters: int = 2, seed: int = 42
) -> tuple[NDArray[np.int64], float]:
    """Small deterministic K-means implementation for the 12-channel S1 demo."""
    values = np.asarray(features, dtype=np.float64)
    if values.ndim != 2 or values.shape[0] <= clusters or clusters < 2:
        raise ValueError("features must be a 2D matrix with more rows than clusters >= 2")
    if not np.all(np.isfinite(values)):
        raise ValueError("features must be finite")
    scale = np.std(values, axis=0)
    scale[scale < 1.0e-12] = 1.0
    standardized = (values - np.mean(values, axis=0)) / scale
    rng = np.random.default_rng(seed)
    best_labels: NDArray[np.int64] | None = None
    best_inertia = np.inf
    for _ in range(8):
        centers = [standardized[int(rng.integers(0, standardized.shape[0]))]]
        while len(centers) < clusters:
            distances = np.min(
                np.stack([np.sum((standardized - center) ** 2, axis=1) for center in centers]),
                axis=0,
            )
            probabilities = distances / max(float(np.sum(distances)), 1.0e-18)
            centers.append(standardized[int(rng.choice(standardized.shape[0], p=probabilities))])
        centroid = np.asarray(centers, dtype=np.float64)
        for _iteration in range(100):
            distance_matrix = np.sum((standardized[:, None, :] - centroid[None, :, :]) ** 2, axis=2)
            labels = np.argmin(distance_matrix, axis=1).astype(np.int64)
            updated = centroid.copy()
            for cluster in range(clusters):
                members = standardized[labels == cluster]
                if members.size:
                    updated[cluster] = np.mean(members, axis=0)
                else:
                    updated[cluster] = standardized[int(np.argmax(np.min(distance_matrix, axis=1)))]
            if np.allclose(updated, centroid, atol=1.0e-10):
                centroid = updated
                break
            centroid = updated
        inertia = float(np.sum((standardized - centroid[labels]) ** 2))
        if inertia < best_inertia:
            best_inertia = inertia
            best_labels = labels.copy()
    assert best_labels is not None

    # Silhouette score, O(n^2), is inexpensive for twelve sensors.
    pairwise = np.sqrt(
        np.maximum(
            np.sum((standardized[:, None, :] - standardized[None, :, :]) ** 2, axis=2), 0.0
        )
    )
    silhouettes = np.zeros(values.shape[0], dtype=np.float64)
    for index, label in enumerate(best_labels):
        own = best_labels == label
        own[index] = False
        a = float(np.mean(pairwise[index, own])) if np.any(own) else 0.0
        other_means = [
            float(np.mean(pairwise[index, best_labels == other]))
            for other in range(clusters)
            if other != label and np.any(best_labels == other)
        ]
        b = min(other_means) if other_means else 0.0
        silhouettes[index] = (b - a) / max(a, b, 1.0e-12)
    return best_labels, float(np.mean(silhouettes))


def constrained_nls_resonance_fit(
    frequency_hz: ArrayLike, magnitude: ArrayLike, *, max_iterations: int = 120
) -> tuple[FloatArray, FloatArray, float]:
    """Fit a three-mode log-magnitude model with explicit 20–500 Hz bounds.

    This is a compact Levenberg–Marquardt S1 implementation. It demonstrates
    why the fit must be limited to the chirp excitation band; it is not the
    article's laboratory dataset or exact fitted plant.
    """
    frequency = np.asarray(frequency_hz, dtype=np.float64)
    amplitude = np.asarray(magnitude, dtype=np.float64)
    if frequency.ndim != 1 or amplitude.shape != frequency.shape:
        raise ValueError("frequency_hz and magnitude must be same-length 1D arrays")
    if not np.all(np.isfinite(frequency)) or not np.all(np.isfinite(amplitude)):
        raise ValueError("frequency response must be finite")
    mask = (frequency >= 20.0) & (frequency <= 500.0) & (amplitude > 1.0e-12)
    f = frequency[mask]
    y = np.log(amplitude[mask])
    if f.size < 30:
        raise ValueError("at least 30 in-band response samples are required")

    def project(theta: FloatArray) -> FloatArray:
        params = theta.copy()
        params[0] = np.clip(params[0], 20.0, 485.0)
        params[1] = np.clip(params[1], params[0] + 5.0, 492.0)
        params[2] = np.clip(params[2], params[1] + 5.0, 500.0)
        params[3:6] = np.clip(params[3:6], 0.015, 0.15)
        params[6] = np.clip(params[6], -10.0, 10.0)
        return params

    def model(theta: FloatArray) -> FloatArray:
        resonances = theta[:3]
        damping = theta[3:6]
        ratio = f[:, None] / resonances[None, :]
        denominator = (1.0 - ratio**2) ** 2 + (2.0 * damping[None, :] * ratio) ** 2
        return theta[6] - 0.5 * np.sum(np.log(np.maximum(denominator, 1.0e-18)), axis=1)

    theta = project(np.array([70.0, 190.0, 435.0, 0.04, 0.04, 0.045, 0.0]))
    damping_factor = 1.0e-3
    residual = model(theta) - y
    objective = float(residual @ residual)
    for _ in range(max_iterations):
        jacobian = np.empty((f.size, theta.size), dtype=np.float64)
        for column in range(theta.size):
            step = 1.0e-4 if column < 3 else 1.0e-6
            shifted = theta.copy()
            shifted[column] += step
            jacobian[:, column] = (model(project(shifted)) - model(theta)) / step
        normal = jacobian.T @ jacobian
        gradient = jacobian.T @ residual
        try:
            delta = np.linalg.solve(
                normal + damping_factor * np.diag(np.maximum(np.diag(normal), 1.0)), -gradient
            )
        except np.linalg.LinAlgError:
            delta = np.linalg.lstsq(
                normal + damping_factor * np.eye(theta.size), -gradient, rcond=None
            )[0]
        candidate = project(theta + delta)
        candidate_residual = model(candidate) - y
        candidate_objective = float(candidate_residual @ candidate_residual)
        if candidate_objective < objective:
            theta = candidate
            residual = candidate_residual
            if abs(objective - candidate_objective) < 1.0e-12:
                objective = candidate_objective
                break
            objective = candidate_objective
            damping_factor = max(damping_factor / 3.0, 1.0e-9)
        else:
            damping_factor = min(damping_factor * 8.0, 1.0e9)
    fitted_frequencies = np.sort(theta[:3]).astype(np.float64)
    fitted_damping = theta[3:6].astype(np.float64)
    return fitted_frequencies, fitted_damping, float(np.sqrt(objective / f.size))

def simulate_fbg_and_pmsm(
    *,
    fs_fbg_hz: float = 2000.0,
    fs_chirp_hz: float = 2000.0,
    duration_s: float = 4.0,
    seed: int = 370,
) -> FBGAndPMSMResult:
    """Synthetic FBG operating-state features and four-mass PMSM chirp response.

    The 370 MVA / 310 MW / -5.6 MW / 0.597 values belong to the storyboard's
    literature claim and are not produced by this synthetic signal generator.
    """
    _validate_positive("fs_fbg_hz", fs_fbg_hz)
    _validate_positive("fs_chirp_hz", fs_chirp_hz)
    _validate_positive("duration_s", duration_s)
    if fs_chirp_hz < 1200.0:
        raise ValueError("fs_chirp_hz must exceed 1.2 kHz to display resonances through 500 Hz")

    rng = np.random.default_rng(seed)
    count = 12
    samples = int(round(fs_fbg_hz * duration_s))
    time = np.arange(samples, dtype=np.float64) / fs_fbg_hz
    labels = np.repeat(np.array([0, 1], dtype=np.int64), count // 2)
    features = np.empty((count, 4), dtype=np.float64)
    f_psd = np.linspace(0.0, fs_fbg_hz / 2.0, 512)
    psd_rows = np.empty((count, f_psd.size), dtype=np.float64)
    for sensor, label in enumerate(labels):
        shift = rng.normal(0.0, 0.025, 4)
        features[sensor] = np.array([0.35, 0.42, 0.18, 0.24]) + shift
        if label == 1:
            features[sensor] += np.array([0.55, 0.33, 0.22, 0.40])
        p1 = 1.0 / (1.0 + ((f_psd - (125.0 + 6.0 * label)) / 22.0) ** 2)
        center_2 = 242.0 + 16.0 * label
        width_2 = 17.0 + 9.0 * label
        p2 = (0.35 + 0.45 * label) / (1.0 + ((f_psd - center_2) / width_2) ** 2)
        psd_rows[sensor] = p1 + p2 + 0.01 * rng.random(f_psd.size)

    chirp_count = int(round(fs_chirp_hz * duration_s))
    chirp_time = np.arange(chirp_count, dtype=np.float64) / fs_chirp_hz
    f_start, f_end = 8.0, min(600.0, 0.45 * fs_chirp_hz)
    slope = (f_end - f_start) / duration_s
    phase = 2.0 * np.pi * (f_start * chirp_time + 0.5 * slope * chirp_time**2)
    chirp_input = np.sin(phase)
    chirp_frequency = np.fft.rfftfreq(chirp_count, d=1.0 / fs_chirp_hz)
    resonances = np.array([72.0, 186.0, 438.0], dtype=np.float64)
    transfer = _resonant_response(chirp_frequency, resonances)
    chirp_output = np.fft.irfft(np.fft.rfft(chirp_input) * transfer, n=chirp_count)
    chirp_output += rng.normal(0.0, 0.002, chirp_count)
    cluster_labels, silhouette = _kmeans_with_silhouette(features, clusters=2, seed=seed)
    fitted_frequencies, fitted_damping, fit_rmse = constrained_nls_resonance_fit(
        chirp_frequency, np.abs(transfer)
    )
    return FBGAndPMSMResult(
        time_s=time,
        fbg_features=features,
        fbg_labels_synthetic=labels,
        fbg_cluster_labels_synthetic=cluster_labels,
        fbg_silhouette_synthetic=silhouette,
        fbg_psd_frequency_hz=f_psd,
        fbg_psd_by_regime=np.vstack(
            [np.mean(psd_rows[labels == label], axis=0) for label in (0, 1)]
        ),
        chirp_time_s=chirp_time,
        chirp_input=chirp_input,
        chirp_output=chirp_output,
        chirp_frequency_hz=chirp_frequency,
        chirp_response_magnitude=np.abs(transfer),
        resonance_frequencies_hz=resonances,
        fitted_resonance_frequencies_hz=fitted_frequencies,
        fitted_damping_ratios=fitted_damping,
        chirp_nls_rmse=fit_rmse,
    )


def _semi_active_force(
    damping: float,
    relative_velocity: float,
) -> float:
    """Dissipative damper force; it never injects mechanical energy."""
    return -float(damping) * float(relative_velocity)


def _simulate_quarter_car(
    road: FloatArray,
    fs: float,
    damping_schedule: FloatArray,
    sprung_mass_kg: float,
    unsprung_mass_kg: float,
    suspension_stiffness_n_m: float,
    tire_stiffness_n_m: float,
) -> tuple[FloatArray, FloatArray, FloatArray]:
    dt = 1.0 / fs
    n = road.size
    xs = np.zeros(n, dtype=np.float64)
    xu = np.zeros(n, dtype=np.float64)
    vs = np.zeros(n, dtype=np.float64)
    vu = np.zeros(n, dtype=np.float64)
    acceleration = np.zeros(n, dtype=np.float64)
    for index in range(1, n):
        relative_v = vs[index - 1] - vu[index - 1]
        damper_force = _semi_active_force(damping_schedule[index - 1], relative_v)
        suspension_force = -suspension_stiffness_n_m * (xs[index - 1] - xu[index - 1])
        tire_force = -tire_stiffness_n_m * (xu[index - 1] - road[index - 1])
        a_s = (suspension_force + damper_force) / sprung_mass_kg
        a_u = (-suspension_force - damper_force + tire_force) / unsprung_mass_kg
        vs[index] = vs[index - 1] + dt * a_s
        vu[index] = vu[index - 1] + dt * a_u
        xs[index] = xs[index - 1] + dt * vs[index]
        xu[index] = xu[index - 1] + dt * vu[index]
        acceleration[index] = a_s
    return xs, xu, acceleration


def _band_energy(values: FloatArray, fs: float, band_hz: tuple[float, float]) -> float:
    if values.size < 8:
        return 0.0
    centered = values - np.mean(values)
    window = np.hanning(values.size)
    spectrum = np.abs(np.fft.rfft(centered * window)) ** 2
    freqs = np.fft.rfftfreq(values.size, d=1.0 / fs)
    selected = (freqs >= band_hz[0]) & (freqs <= band_hz[1])
    return float(np.sum(spectrum[selected]))



def _simulate_closed_loop_quarter_car(
    road: FloatArray,
    fs: float,
    ctrl_hz: float,
    mode: str,
    sprung_mass_kg: float,
    unsprung_mass_kg: float,
    suspension_stiffness_n_m: float,
    tire_stiffness_n_m: float,
    c_min: float,
    c_max: float,
) -> tuple[FloatArray, FloatArray, FloatArray, FloatArray]:
    """Integrate one feedback controller with causal block-rate updates."""
    dt = 1.0 / fs
    n = road.size
    block = int(round(fs / ctrl_hz))
    xs = np.zeros(n, dtype=np.float64)
    xu = np.zeros(n, dtype=np.float64)
    vs = np.zeros(n, dtype=np.float64)
    vu = np.zeros(n, dtype=np.float64)
    acceleration = np.zeros(n, dtype=np.float64)
    damping = np.full(n, c_min, dtype=np.float64)
    active_damping = c_min

    for index in range(1, n):
        if index % block == 0:
            if mode == "skyhook":
                # Classical skyhook switching, evaluated only at the actuator's
                # permitted update instants (not at every sensor sample).
                active_damping = (
                    c_max if vs[index - 1] * (vs[index - 1] - vu[index - 1]) > 0.0 else c_min
                )
            elif mode == "fdc":
                start = max(0, index - block * 3)
                recent_accel = acceleration[start:index]
                low = _band_energy(recent_accel, fs, (1.0, 2.0))
                wheel = _band_energy(recent_accel, fs, (10.0, 14.0))
                ratio = wheel / max(low + wheel, 1.0e-18)
                active_damping = c_min + (c_max - c_min) * float(
                    np.clip((0.70 - ratio) / 0.25, 0.0, 1.0)
                )
            else:
                raise ValueError("mode must be 'skyhook' or 'fdc'")
        damping[index] = active_damping
        relative_v = vs[index - 1] - vu[index - 1]
        damper_force = _semi_active_force(active_damping, relative_v)
        suspension_force = -suspension_stiffness_n_m * (xs[index - 1] - xu[index - 1])
        tire_force = -tire_stiffness_n_m * (xu[index - 1] - road[index - 1])
        a_s = (suspension_force + damper_force) / sprung_mass_kg
        a_u = (-suspension_force - damper_force + tire_force) / unsprung_mass_kg
        vs[index] = vs[index - 1] + dt * a_s
        vu[index] = vu[index - 1] + dt * a_u
        xs[index] = xs[index - 1] + dt * vs[index]
        xu[index] = xu[index - 1] + dt * vu[index]
        acceleration[index] = a_s
    return xs, xu, acceleration, damping

def simulate_2dof_suspension_fdc(
    road_profile: ArrayLike | None = None,
    fs: float = 100.0,
    ctrl_hz: float = 1.0,
    *,
    duration_s: float = 30.0,
    seed: int = 2026,
) -> SuspensionResult:
    """S1 quarter-car simulation with a slow STFT-feature-based damper update.

    This transparent teaching model is not a numerical reproduction of the
    2026 article. The article's reported percentages are separate literature
    values and are stored in the evidence manifest, not copied into outputs.
    """
    _validate_positive("fs", fs)
    _validate_positive("ctrl_hz", ctrl_hz)
    _validate_positive("duration_s", duration_s)
    if ctrl_hz > fs or not np.isclose(fs % ctrl_hz, 0.0, atol=1e-9):
        raise ValueError("fs must be an integer multiple of ctrl_hz")
    n = int(round(fs * duration_s))
    if road_profile is None:
        rng = np.random.default_rng(seed)
        raw = rng.normal(0.0, 1.0, n)
        road = _lowpass_exponential(raw, alpha=min(1.0, 1.0 / (fs * 0.08)))
        road /= max(float(np.std(road)), 1e-12)
        t = np.arange(n, dtype=np.float64) / fs
        road = 0.0065 * road + 0.0030 * np.sin(2.0 * np.pi * 1.35 * t)
    else:
        road = np.asarray(road_profile, dtype=np.float64)
        if road.ndim != 1 or road.size < n or not np.all(np.isfinite(road[:n])):
            raise ValueError("road_profile must be finite, 1D, and contain fs*duration_s samples")
        road = road[:n].copy()
    time = np.arange(n, dtype=np.float64) / fs

    m_s, m_u = 290.0, 42.0
    k_s, k_t = 16_800.0, 190_000.0
    c_min, c_max = 450.0, 2_500.0
    damping = {
        "passive_c_min": np.full(n, c_min, dtype=np.float64),
        "passive_c_max": np.full(n, c_max, dtype=np.float64),
    }
    states: dict[str, tuple[FloatArray, FloatArray, FloatArray]] = {}
    for name, schedule in damping.items():
        states[name] = _simulate_quarter_car(road, fs, schedule, m_s, m_u, k_s, k_t)

    skyhook_state = _simulate_closed_loop_quarter_car(
        road, fs, ctrl_hz, "skyhook", m_s, m_u, k_s, k_t, c_min, c_max
    )
    fdc_state = _simulate_closed_loop_quarter_car(
        road, fs, ctrl_hz, "fdc", m_s, m_u, k_s, k_t, c_min, c_max
    )
    states["skyhook_1hz"] = skyhook_state[:3]
    states["fdc_stft_1hz"] = fdc_state[:3]
    damping["skyhook_1hz"] = skyhook_state[3]
    damping["fdc_stft_1hz"] = fdc_state[3]
    xs_map = {name: result[0] for name, result in states.items()}
    xu_map = {name: result[1] for name, result in states.items()}
    acc_map = {name: result[2] for name, result in states.items()}
    rms_acc = {
        name: float(np.sqrt(np.mean(value[int(fs) :] ** 2)))
        for name, value in acc_map.items()
    }
    rms_sws = {
        name: float(np.sqrt(np.mean((xs_map[name][int(fs) :] - xu_map[name][int(fs) :]) ** 2)))
        for name in states
    }
    return SuspensionResult(
        time_s=time,
        road_m=road,
        sprung_displacement_m=xs_map,
        unsprung_displacement_m=xu_map,
        sprung_acceleration_m_s2=acc_map,
        damping_n_s_m=damping,
        rms_sprung_acceleration_m_s2=rms_acc,
        rms_suspension_travel_m=rms_sws,
        controller_update_hz=float(ctrl_hz),
    )


def scene10_evidence_register() -> dict[str, Any]:
    """Citable literature claims kept distinct from S1 outputs."""
    return {
        "classification": "Published values are source claims; all local signal generators are S1.",
        "naval_microgrid": {
            "source": "Terriche et al., Applied Energy 307 (2022), 118151",
            "doi": "10.1016/j.apenergy.2021.118151",
            "reported": {
                "sampling_hz": 100000,
                "drift_hz": [60, 64],
                "drift_time_s": 0.18,
                "proposed_response_s": 0.025,
                "standard_dft_response_cycles": 12,
            },
            "important_correction": (
                "The proposed shipboard strategy is open-loop; it does not use PLL/FLL."
            ),
        },
        "wind_farm": {
            "source": "Wan et al., EURASIP J Wireless Commun Netw (2020), 5",
            "doi": "10.1186/s13638-019-1573-3",
            "transfer_function": "G_F(iω)=V_F/[1+iω T_F]^(5/6)",
            "reported_behavior": (
                "The central frequency falls with mean wind power over a range and stabilizes "
                "at high values; turbulence is linked to a Kolmogorov cascade."
            ),
        },
        "fbg_generator": {
            "source_status": "Unresolved source attribution in the supplied screenplay.",
            "reported_in_screenplay": {
                "rating_mva": 370,
                "sensors": 12,
                "sampling_hz": 2000,
                "window": "Blackman-Harris",
                "generator_mw": 310,
                "generator_temperature_c": 80,
                "compensator_mw": -5.6,
                "compensator_temperature_c": 55,
                "kmeans_silhouette": 0.597,
                "psd_bands_hz": [[100, 150], [250, 300]],
            },
            "use_policy": (
                "Do not label these values as independently source-verified; the FBG "
                "visual demonstration remains S1."
            ),
        },
        "direct_drive": {
            "source": "Łuczak, Energies 14(21) (2021), 7190",
            "doi": "10.3390/en14217190",
            "reported": {"resonances": 3, "mass_count": 4, "upper_frequency_hz": 500},
        },
        "suspension": {
            "source": (
                "Wang, Guo & Pan, Mechanical Systems and Signal Processing 242 (2026), 113600"
            ),
            "doi": "10.1016/j.ymssp.2025.113600",
            "reported_simulation_improvements_percent": {"SMA": 31.6, "SWS": 46.3, "DTD": 20.7},
            "reported_experiment_improvement_percent": {"SMA": 18.3},
            "actuator_update_hz": [100, 10, 1],
        },
    }