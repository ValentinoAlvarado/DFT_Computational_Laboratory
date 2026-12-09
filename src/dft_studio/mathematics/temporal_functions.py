"""Deterministic families of smooth time laws for scientific animations.

Each family defines a positive temporal speed v(t). Its normalized integral
tau(t)=int_0^t v(s)ds / int_0^1 v(s)ds is a monotone CDF-like clock. This
lets harmonic, chirp, exponential, logistic, Gaussian, quasi-periodic and
Weierstrass-type motion progress at different rates without reversing time.
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np
from numpy.typing import NDArray
from scipy.integrate import cumulative_trapezoid
from scipy.special import expit

LAW_NAMES = (
    "harmonic",
    "chirp",
    "exponential",
    "logistic",
    "gaussian",
    "quasiperiodic",
    "weierstrass",
)

_FAMILY_LAWS = {
    "thermal_diffusion": "exponential",
    "eigenmodes": "exponential",
    "fourier_series": "logistic",
    "gibbs_convergence": "chirp",
    "functional_spaces": "gaussian",
    "continuous_fourier_limit": "gaussian",
    "plancherel_distributions": "logistic",
    "orthogonal_projection": "quasiperiodic",
    "bessel_parseval": "harmonic",
    "complex_phasors": "harmonic",
    "complex_residues": "chirp",
    "epicycle_reconstruction": "weierstrass",
    "nautilus_source_boundary": "weierstrass",
    "nautilus_contour": "weierstrass",
    "nautilus_arclength_sampling": "weierstrass",
    "nautilus_dft": "weierstrass",
    "nautilus_epicycles": "weierstrass",
    "nautilus_full_cycle": "weierstrass",
    "dtft_dft_roots": "chirp",
    "fourier_matrix": "harmonic",
    "fft_butterflies": "chirp",
    "spectral_leakage_windows": "gaussian",
    "convolution_dpss": "gaussian",
    "dirac_sampling_comb": "logistic",
    "nyquist_aliasing": "quasiperiodic",
    "laplace_z_mapping": "exponential",
    "roc_bibo": "logistic",
    "bode_fir_iir": "harmonic",
    "moving_average_notches": "chirp",
    "nlse_tdse": "gaussian",
    "gabor_heisenberg_uncertainty": "gaussian",
    "drude_von_neumann": "exponential",
    "directed_graph_fourier_hilbert": "quasiperiodic",
    "quaternion_bearings": "quasiperiodic",
    "naval_microgrid": "harmonic",
    "tokamak_mse": "chirp",
    "pmsm_identification": "harmonic",
    "fbg_generator": "gaussian",
    "ssvep_bci": "quasiperiodic",
    "one_bit_psd": "harmonic",
    "vehicle_mr_suspension": "quasiperiodic",
    "medical_industrial_imaging": "chirp",
    "cdi_rasm": "weierstrass",
    "epistemic_gap_inventory": "weierstrass",
    "orbital_synthesis": "quasiperiodic",
}


def temporal_law_for_family(family: str) -> str:
    """Return the explicitly assigned time law for a screenplay family."""
    try:
        return _FAMILY_LAWS[family.lower()]
    except KeyError as exc:
        raise ValueError(f"No temporal law is registered for family {family!r}.") from exc


def _positive_speed(law: str, t: NDArray[np.float64]) -> NDArray[np.float64]:
    """Positive time-velocity profiles whose integral defines the time warp."""
    if law == "harmonic":
        return 1.0 + 0.32 * (1.0 + np.cos(2.0 * np.pi * t + 0.35))
    if law == "chirp":
        phase = 2.0 * np.pi * (1.5 * t + 1.35 * t**2)
        return 1.0 + 0.25 * (1.0 + np.cos(phase))
    if law == "exponential":
        return np.exp(1.8 * (t - 0.5))
    if law == "logistic":
        return 0.18 + 1.65 * expit(13.0 * (t - 0.52))
    if law == "gaussian":
        return 0.12 + np.exp(-0.5 * ((t - 0.52) / 0.19) ** 2)
    if law == "quasiperiodic":
        return (
            1.0
            + 0.18 * np.cos(2.0 * np.pi * np.sqrt(2.0) * t)
            + 0.13 * np.cos(2.0 * np.pi * np.sqrt(3.0) * t + 0.7)
        )
    if law == "weierstrass":
        texture = np.zeros_like(t)
        for scale in range(5):
            texture += 0.55**scale * np.cos(np.pi * 3**scale * t + 0.21 * scale)
        return 1.0 + 0.075 * texture
    raise ValueError(f"Unsupported temporal law: {law!r}.")


@lru_cache(maxsize=len(LAW_NAMES))
def _clock_table(law: str) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    if law not in LAW_NAMES:
        raise ValueError(f"Unsupported temporal law: {law!r}.")
    samples = np.linspace(0.0, 1.0, 8193, dtype=np.float64)
    speed = _positive_speed(law, samples)
    if np.any(speed <= 0.0) or not np.isfinite(speed).all():
        raise ArithmeticError(f"Temporal velocity for {law!r} is not finite and positive.")
    cumulative = cumulative_trapezoid(speed, samples, initial=0.0)
    clock = cumulative / cumulative[-1]
    clock[0] = 0.0
    clock[-1] = 1.0
    return samples, clock


def temporal_coordinate(progress: float, law: str) -> float:
    """Map normalized wall-clock progress to a smooth monotone law coordinate."""
    value = float(progress)
    if not np.isfinite(value) or not 0.0 <= value <= 1.0:
        raise ValueError("progress must be finite and in [0, 1].")
    samples, clock = _clock_table(law)
    return float(np.interp(value, samples, clock))


def temporal_velocity(progress: float, law: str) -> float:
    """Return normalized instantaneous velocity d(tau)/dt for a temporal law."""
    value = float(progress)
    if not np.isfinite(value) or not 0.0 <= value <= 1.0:
        raise ValueError("progress must be finite and in [0, 1].")
    samples, clock = _clock_table(law)
    index = int(np.clip(round(value * (len(samples) - 1)), 1, len(samples) - 2))
    derivative = (clock[index + 1] - clock[index - 1]) / (samples[index + 1] - samples[index - 1])
    return float(derivative)


def temporal_state(progress: float, family: str) -> dict[str, float | str]:
    """Return wall-clock and model-clock state for one animation family."""
    law = temporal_law_for_family(family)
    coordinate = temporal_coordinate(progress, law)
    return {
        "law": law,
        "progress": float(progress),
        "coordinate": coordinate,
        "velocity": temporal_velocity(progress, law),
    }
