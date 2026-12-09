"""CUDA-backed smooth time laws for scientific animations.

Clock tables, velocity profiles, numerical integration, interpolation and
velocity estimates execute on the configured PyTorch device. Public functions
retain scalar return values because Manim uses them as animation rate functions.
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np

from dft_studio.accelerators.gpu import get_device, get_torch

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


def _positive_speed(law: str, t):
    """Positive time-velocity profiles; all elementwise math runs on CUDA."""
    torch = get_torch()
    if law == "harmonic":
        return 1.0 + 0.32 * (1.0 + torch.cos(2.0 * torch.pi * t + 0.35))
    if law == "chirp":
        phase = 2.0 * torch.pi * (1.5 * t + 1.35 * t.square())
        return 1.0 + 0.25 * (1.0 + torch.cos(phase))
    if law == "exponential":
        return torch.exp(1.8 * (t - 0.5))
    if law == "logistic":
        return 0.18 + 1.65 * torch.sigmoid(13.0 * (t - 0.52))
    if law == "gaussian":
        return 0.12 + torch.exp(-0.5 * ((t - 0.52) / 0.19).square())
    if law == "quasiperiodic":
        return (
            1.0
            + 0.18 * torch.cos(2.0 * torch.pi * np.sqrt(2.0) * t)
            + 0.13 * torch.cos(2.0 * torch.pi * np.sqrt(3.0) * t + 0.7)
        )
    if law == "weierstrass":
        texture = torch.zeros_like(t)
        for scale in range(5):
            texture = texture + 0.55**scale * torch.cos(
                torch.pi * 3**scale * t + 0.21 * scale
            )
        return 1.0 + 0.075 * texture
    raise ValueError(f"Unsupported temporal law: {law!r}.")


@lru_cache(maxsize=len(LAW_NAMES))
def _clock_table(law: str):
    """Cache a monotone normalized clock table on the configured device."""
    if law not in LAW_NAMES:
        raise ValueError(f"Unsupported temporal law: {law!r}.")
    torch = get_torch()
    device = get_device()
    samples = torch.linspace(0.0, 1.0, 8193, dtype=torch.float64, device=device)
    speed = _positive_speed(law, samples)
    if bool(torch.any(speed <= 0.0)) or not bool(torch.isfinite(speed).all()):
        raise ArithmeticError(f"Temporal velocity for {law!r} is not finite and positive.")
    increments = 0.5 * (speed[1:] + speed[:-1]) * (samples[1:] - samples[:-1])
    cumulative = torch.cat(
        (torch.zeros(1, dtype=torch.float64, device=device), torch.cumsum(increments, dim=0))
    )
    clock = cumulative / cumulative[-1]
    clock[0] = 0.0
    clock[-1] = 1.0
    return samples, clock


def temporal_coordinate(progress: float, law: str) -> float:
    """Map normalized progress to a smooth monotone clock coordinate on CUDA."""
    value = float(progress)
    if not np.isfinite(value) or not 0.0 <= value <= 1.0:
        raise ValueError("progress must be finite and in [0, 1].")
    torch = get_torch()
    samples, clock = _clock_table(law)
    query = torch.tensor(value, dtype=torch.float64, device=samples.device)
    upper = torch.searchsorted(samples, query).clamp(1, samples.numel() - 1)
    lower = upper - 1
    fraction = (query - samples[lower]) / (samples[upper] - samples[lower])
    coordinate = clock[lower] + fraction * (clock[upper] - clock[lower])
    return float(coordinate.item())


def inverse_temporal_coordinate(coordinate: float, law: str) -> float:
    """Invert the normalized monotone time law using CUDA interpolation."""
    value = float(coordinate)
    if not np.isfinite(value) or not 0.0 <= value <= 1.0:
        raise ValueError("coordinate must be finite and in [0, 1].")
    torch = get_torch()
    samples, clock = _clock_table(law)
    query = torch.tensor(value, dtype=torch.float64, device=clock.device)
    upper = torch.searchsorted(clock, query).clamp(1, clock.numel() - 1)
    lower = upper - 1
    fraction = (query - clock[lower]) / (clock[upper] - clock[lower])
    progress = samples[lower] + fraction * (samples[upper] - samples[lower])
    return float(progress.item())


def temporal_velocity(progress: float, law: str) -> float:
    """Return normalized instantaneous velocity using a CUDA finite difference."""
    value = float(progress)
    if not np.isfinite(value) or not 0.0 <= value <= 1.0:
        raise ValueError("progress must be finite and in [0, 1].")
    samples, clock = _clock_table(law)
    index = int(round(value * (samples.numel() - 1)))
    index = max(1, min(index, samples.numel() - 2))
    derivative = (clock[index + 1] - clock[index - 1]) / (
        samples[index + 1] - samples[index - 1]
    )
    return float(derivative.item())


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
