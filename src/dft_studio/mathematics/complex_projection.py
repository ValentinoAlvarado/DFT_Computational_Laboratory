"""CUDA-backed 4D embeddings of complex fields and orthogonal projections.

PyTorch performs the DFT, finite Z-transform, complex-field evaluation,
SO(4) rotations, projections, Julia escape-time texture and domain coloring on
the configured accelerator. SciPy special-function source samples and exact
SymPy residue proofs remain CPU stages; ContourPy extracts isolines on CPU.

Each domain sample is embedded in R^4 as
    (Re(z), Im(z), Re(X(q)), Im(X(q)))
and projected with orthonormal coordinate-plane operators. Public frame arrays
are transferred to NumPy only at the Manim/ContourPy interface boundary.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import numpy as np
import sympy as sp
from numpy.typing import NDArray
from scipy.special import jv

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy
from dft_studio.mathematics.complex_domain import ComplexPlaneGrid
from dft_studio.mathematics.complex_visualization import _domain_coloring_tensor
from dft_studio.mathematics.symbolic_complex import (
    complex_residues,
    lambdify_complex_expression,
)
from dft_studio.mathematics.temporal_functions import (
    temporal_coordinate,
    temporal_law_for_family,
)

ComplexArray = NDArray[np.complex128]
FloatArray = NDArray[np.float64]
BoolArray = NDArray[np.bool_]
RGBAArray = NDArray[np.float32]

_SIGNAL_COUNT = 64


@dataclass(frozen=True, slots=True)
class ComplexProjectionFrame:
    """One numerical instant of the animated complex 4D manifold."""

    family: str
    progress: float
    effective_time: float
    temporal_law: str
    coordinates: ComplexArray
    signal: ComplexArray
    dft_coefficients: ComplexArray
    field: ComplexArray
    embedding4d: NDArray[np.float64]
    rotation4d: NDArray[np.float64]
    projection3d: NDArray[np.float64]
    projections: dict[str, NDArray[np.float64]]
    rgba: RGBAArray
    fractal_texture: FloatArray
    valid: BoolArray

    def __post_init__(self) -> None:
        shape = self.coordinates.shape
        if self.signal.ndim != 1 or self.dft_coefficients.shape != self.signal.shape:
            raise ValueError("Signal and DFT coefficients must be same-length vectors.")
        if self.field.shape != shape or self.valid.shape != shape:
            raise ValueError("Complex field and validity mask must match the domain grid.")
        if self.embedding4d.shape != (*shape, 4):
            raise ValueError("The complex graph must be embedded in four real dimensions.")
        if self.rgba.shape != (*shape, 4):
            raise ValueError("Domain-color output must be an RGBA grid.")
        if self.fractal_texture.shape != shape:
            raise ValueError("Fractal texture must match the complex domain grid.")
        if not np.isfinite(self.fractal_texture).all():
            raise ValueError("Fractal texture must be finite.")
        if self.rotation4d.shape != (4, 4):
            raise ValueError("The time-dependent rotation must be a 4x4 matrix.")
        if self.projection3d.shape != (*shape, 3):
            raise ValueError("The real 4D embedding must expose a three-dimensional projection.")
        if any(points.shape != (*shape, 2) for points in self.projections.values()):
            raise ValueError("Every orthogonal view must be a two-dimensional projection.")


def discrete_fourier_transform(samples: ComplexArray) -> ComplexArray:
    """Return the normalized N-point DFT on the configured accelerator."""
    values = np.asarray(samples, dtype=np.complex128)
    if values.ndim != 1 or values.size < 2:
        raise ValueError("DFT input must be a one-dimensional vector of length >= 2.")
    if not (np.isfinite(values.real).all() and np.isfinite(values.imag).all()):
        raise ValueError("DFT input must be finite.")
    torch = get_torch()
    tensor = torch.as_tensor(values, dtype=torch.complex128, device=get_device())
    return np.asarray(to_numpy(torch.fft.fft(tensor) / tensor.numel()), dtype=np.complex128)


def inverse_discrete_fourier_transform(coefficients: ComplexArray) -> ComplexArray:
    """Reconstruct a sequence with the normalized inverse DFT on the accelerator."""
    values = np.asarray(coefficients, dtype=np.complex128)
    if values.ndim != 1 or values.size < 2:
        raise ValueError("IDFT input must be a one-dimensional vector of length >= 2.")
    if not (np.isfinite(values.real).all() and np.isfinite(values.imag).all()):
        raise ValueError("IDFT input must be finite.")
    torch = get_torch()
    tensor = torch.as_tensor(values, dtype=torch.complex128, device=get_device())
    reconstructed = torch.fft.ifft(tensor * tensor.numel())
    return np.asarray(to_numpy(reconstructed), dtype=np.complex128)


def z_transform(samples: ComplexArray, q: ComplexArray) -> ComplexArray:
    """Evaluate the finite Z-transform with one batched complex accelerator operation."""
    values = np.asarray(samples, dtype=np.complex128)
    points = np.asarray(q, dtype=np.complex128)
    if values.ndim != 1 or values.size < 1:
        raise ValueError("Z-transform input must be a non-empty vector.")
    if not (np.isfinite(values.real).all() and np.isfinite(values.imag).all()):
        raise ValueError("Z-transform samples must be finite.")
    if not (np.isfinite(points.real).all() and np.isfinite(points.imag).all()):
        raise ValueError("Z-transform evaluation points must be finite.")
    if np.any(np.abs(points) <= np.finfo(np.float64).tiny):
        raise ValueError("Z-transform evaluation points cannot be zero.")
    torch = get_torch()
    device = get_device()
    sequence = torch.as_tensor(values, dtype=torch.complex128, device=device)
    locations = torch.as_tensor(points, dtype=torch.complex128, device=device)
    indices = torch.arange(sequence.numel(), dtype=torch.float64, device=device)
    inverse_powers = torch.exp(
        -indices.reshape((-1,) + (1,) * locations.ndim) * torch.log(locations).unsqueeze(0)
    )
    result = torch.sum(sequence.reshape((-1,) + (1,) * locations.ndim) * inverse_powers, dim=0)
    return np.asarray(to_numpy(result), dtype=np.complex128)

@lru_cache(maxsize=1)
def _complex_residue_evaluator():
    """Build and cache the exact SymPy meromorphic model and its residue proof."""
    q_symbol = sp.symbols("q")
    expression = 1 / ((q_symbol - sp.I) * (q_symbol - 1 - sp.I))
    poles = (sp.I, 1 + sp.I)
    residues = complex_residues(expression, q_symbol, poles)
    if not np.allclose(residues, (-1.0, 1.0), rtol=0.0, atol=1e-12):
        raise ArithmeticError(f"Unexpected exact residues for the meromorphic model: {residues}.")
    return lambdify_complex_expression(expression, q_symbol)


def _family_signal(
    family: str,
    progress: float,
    count: int = _SIGNAL_COUNT,
    contour_samples: ComplexArray | None = None,
) -> ComplexArray:
    """Generate a deterministic, time-dependent sequence for a screenplay family."""
    if not 0.0 <= progress <= 1.0:
        raise ValueError("progress must lie in [0, 1].")
    if count < 8:
        raise ValueError("At least eight temporal samples are required.")

    n = np.arange(count, dtype=np.float64)
    phase = 2.0 * np.pi * n / count
    t = float(progress)
    family = family.lower()

    if family == "thermal_diffusion":
        signal = np.zeros(count, dtype=np.complex128)
        for harmonic in range(1, 12, 2):
            signal += (
                4.0
                / (harmonic * np.pi)
                * np.sin(harmonic * phase)
                * np.exp(-0.28 * harmonic**2 * t)
            )
    elif family == "eigenmodes":
        signal = sum(
            np.sin(mode * phase + 0.13 * mode) * np.exp(-0.15 * mode**2 * t) / mode
            for mode in range(1, 8)
        )
    elif family in {"fourier_series", "gibbs_convergence"}:
        harmonic_count = 2 + int(26 * t) if family == "gibbs_convergence" else 1 + int(10 * t)
        signal = sum(
            4.0 / np.pi * np.sin(harmonic * phase) / harmonic
            for harmonic in range(1, 2 * harmonic_count, 2)
        )
    elif family in {"functional_spaces", "continuous_fourier_limit", "plancherel_distributions"}:
        signal = np.exp(-(0.15 + t) * np.abs(np.sin(phase / 2))) * np.cos(3 * phase)
    elif family == "orthogonal_projection":
        signal = np.exp(1j * phase) + 0.55 * np.exp(-2j * phase)
    elif family == "bessel_parseval":
        modulation = 0.8 + 1.2 * t
        signal = sum(jv(order, modulation) * np.exp(1j * order * phase) for order in range(-6, 7))
    elif family == "complex_phasors":
        a = 1.48 * np.exp(0.35j)
        b = (1.02 * np.exp(1.10j) * t) + (np.conjugate(a) * (1.0 - t))
        signal = a * np.exp(1j * phase) + b * np.exp(-1j * phase)
    elif family == "complex_residues":
        signal = np.exp(-0.14 * n) * np.exp(1j * (0.31 * n + 0.02 * n**2 * t))
    elif family in {
        "epicycle_reconstruction",
        "nautilus_source_boundary",
        "nautilus_contour",
        "nautilus_arclength_sampling",
        "nautilus_dft",
        "nautilus_epicycles",
        "nautilus_full_cycle",
    }:
        if contour_samples is not None:
            contour = np.asarray(contour_samples, dtype=np.complex128)
            if contour.ndim != 1 or contour.size < count:
                raise ValueError("Nautilus contour samples must be a 1D complex vector.")
            indices = np.linspace(0, contour.size - 1, count, endpoint=False, dtype=int)
            signal = contour[indices]
            signal = signal - np.mean(signal)
            signal = signal / max(float(np.max(np.abs(signal))), 1e-12)
        else:
            signal = (
                0.78 * np.exp(1j * phase)
                + 0.29 * np.exp(-2j * phase)
                + 0.13 * np.exp(4j * phase)
                + 0.07 * np.exp(-7j * phase)
            )
        signal *= np.exp(1j * 2.0 * np.pi * t)
    elif family in {"dtft_dft_roots", "fourier_matrix", "fft_butterflies"}:
        signal = (
            np.exp(1j * (2.0 * phase + 0.4 * t))
            + 0.65 * np.exp(-1j * 5.0 * phase)
            + 0.28 * np.exp(1j * 11.0 * phase)
        )
    elif family == "spectral_leakage_windows":
        window = np.hanning(count)
        signal = window * np.exp(1j * (7.4 + 0.6 * t) * phase)
    elif family == "convolution_dpss":
        window = np.kaiser(count, 3.5 + 5.0 * t)
        signal = window * (np.exp(1j * 4.0 * phase) + 0.45 * np.exp(-1j * 7.0 * phase))
    elif family == "dirac_sampling_comb":
        signal = np.zeros(count, dtype=np.complex128)
        signal[int(t * (count - 1)) % count] = 1.0
    elif family == "nyquist_aliasing":
        signal = np.exp(1j * (count / 2.0 - 1.0 + 3.0 * t) * phase)
    elif family in {"laplace_z_mapping", "roc_bibo", "bode_fir_iir", "moving_average_notches"}:
        pole = 0.25 + 0.68 * t
        signal = pole**n * np.exp(1j * 0.34 * n)
        if family == "moving_average_notches":
            signal = np.convolve(signal, np.ones(5) / 5.0, mode="full")[:count]
    elif family == "nlse_tdse":
        x = np.linspace(-3.0, 3.0, count)
        width = 0.35 + 0.9 * t
        envelope = 1.0 / np.cosh(x / width)
        signal = envelope * np.exp(1j * (2.2 * x + t * x**2))
    elif family == "gabor_heisenberg_uncertainty":
        x = np.linspace(-3.0, 3.0, count)
        sigma = 0.28 + 0.95 * t
        carrier = 2.5 + 2.0 * t
        signal = np.exp(-(x**2) / (2.0 * sigma**2)) * np.exp(1j * carrier * x)
    elif family == "drude_von_neumann":
        signal = np.exp(-(0.08 + 1.8 * t) * n / count) * np.exp(1j * 0.6 * phase)
    elif family == "directed_graph_fourier_hilbert":
        signal = np.exp(1j * phase) + 0.72 * np.exp(-3j * phase) + 0.24 * np.exp(7j * phase)
    elif family == "quaternion_bearings":
        signal = np.cos(phase) + 1j * (0.75 * np.sin(phase + 0.8 * t))
    elif family in {"naval_microgrid", "tokamak_mse", "pmsm_identification", "fbg_generator"}:
        signal = (
            0.9 * np.exp(1j * 2.0 * phase)
            + 0.38 * np.exp(-1j * 5.0 * phase)
            + 0.15 * np.exp(1j * (12.0 + 2.0 * t) * phase)
        )
    elif family in {"ssvep_bci", "one_bit_psd"}:
        signal = np.sign(np.sin((7.0 + 2.0 * t) * phase)) + 0.2j * np.sin(2.0 * phase)
    elif family in {"vehicle_mr_suspension", "medical_industrial_imaging", "cdi_rasm"}:
        signal = np.exp(-0.12 * n / count) * (np.sin(2.0 * phase) + 1j * np.cos(4.0 * phase + t))
    elif family == "epistemic_gap_inventory":
        signal = np.exp(1j * phase) - 0.75 * np.exp(-2j * phase) + 0.25 * np.exp(5j * phase)
    elif family == "orbital_synthesis":
        eccentricity = 0.22 + 0.07 * np.sin(2.0 * np.pi * t)
        mean_anomaly = phase + 2.0 * np.pi * t
        apsidal_precession = 0.12 * np.sin(2.0 * np.pi * np.sqrt(2.0) * t)
        signal = sum(
            jv(order, eccentricity) * np.exp(1j * (order + 1) * mean_anomaly)
            for order in range(-12, 13)
        )
        signal = signal * np.exp(1j * apsidal_precession)
    else:
        # A finite complex multitone sequence is the declared generic model;
        # the exact shot formula remains visible and governs editorial meaning.
        signal = (
            np.exp(1j * phase) + 0.52 * np.exp(-2j * phase) + 0.21 * np.exp(1j * (5.0 + t) * phase)
        )

    result = np.asarray(signal, dtype=np.complex128)
    if result.shape != (count,):
        raise ValueError(f"Family {family!r} returned an invalid sample shape.")
    if not (np.isfinite(result.real).all() and np.isfinite(result.imag).all()):
        raise ValueError(f"Family {family!r} produced a non-finite signal.")
    return result


def _family_signal_tensor(
    family: str,
    progress: float,
    count: int = _SIGNAL_COUNT,
    contour_samples: ComplexArray | None = None,
):
    """Construct the animated family source sequence directly on CUDA.

    SciPy Bessel-J coefficients remain a small scalar CPU input; the signal
    waveform, modulation, windows, convolution, and phasor sums are CUDA kernels.
    """
    if not 0.0 <= progress <= 1.0:
        raise ValueError("progress must lie in [0, 1].")
    if count < 8:
        raise ValueError("At least eight temporal samples are required.")

    torch = get_torch()
    device = get_device()
    n = torch.arange(count, dtype=torch.float64, device=device)
    phase = 2.0 * torch.pi * n / count
    t = float(progress)
    family = family.lower()

    if family == "thermal_diffusion":
        signal = torch.zeros(count, dtype=torch.complex128, device=device)
        for harmonic in range(1, 12, 2):
            signal = signal + (
                4.0
                / (harmonic * torch.pi)
                * torch.sin(harmonic * phase)
                * torch.exp(-0.28 * harmonic**2 * t)
            )
    elif family == "eigenmodes":
        signal = torch.zeros(count, dtype=torch.float64, device=device)
        for mode in range(1, 8):
            signal = signal + (
                torch.sin(mode * phase + 0.13 * mode)
                * torch.exp(-0.15 * mode**2 * t)
                / mode
            )
    elif family in {"fourier_series", "gibbs_convergence"}:
        harmonic_count = (
            2 + int(26 * t)
            if family == "gibbs_convergence"
            else 1 + int(10 * t)
        )
        signal = torch.zeros(count, dtype=torch.float64, device=device)
        for harmonic in range(1, 2 * harmonic_count, 2):
            signal = signal + 4.0 / torch.pi * torch.sin(harmonic * phase) / harmonic
    elif family in {
        "functional_spaces",
        "continuous_fourier_limit",
        "plancherel_distributions",
    }:
        signal = (
            torch.exp(-(0.15 + t) * torch.abs(torch.sin(phase / 2.0)))
            * torch.cos(3.0 * phase)
        )
    elif family == "orthogonal_projection":
        signal = torch.exp(1j * phase) + 0.55 * torch.exp(-2j * phase)
    elif family == "bessel_parseval":
        modulation = 0.8 + 1.2 * t
        orders = np.arange(-6, 7, dtype=np.float64)
        coefficients = torch.as_tensor(
            jv(orders, modulation),
            dtype=torch.float64,
            device=device,
        )
        order_tensor = torch.as_tensor(orders, dtype=torch.float64, device=device)
        signal = torch.sum(
            coefficients[:, None]
            * torch.exp(1j * order_tensor[:, None] * phase[None, :]),
            dim=0,
        )
    elif family == "complex_phasors":
        coefficient_a = 1.48 * np.exp(0.35j)
        coefficient_b = (
            1.02 * np.exp(1.10j) * t
            + np.conjugate(coefficient_a) * (1.0 - t)
        )
        signal = (
            coefficient_a * torch.exp(1j * phase)
            + coefficient_b * torch.exp(-1j * phase)
        )
    elif family == "complex_residues":
        signal = torch.exp(-0.14 * n) * torch.exp(
            1j * (0.31 * n + 0.02 * n.square() * t)
        )
    elif family in {
        "epicycle_reconstruction",
        "nautilus_source_boundary",
        "nautilus_contour",
        "nautilus_arclength_sampling",
        "nautilus_dft",
        "nautilus_epicycles",
        "nautilus_full_cycle",
    }:
        if contour_samples is not None:
            contour = torch.as_tensor(
                np.asarray(contour_samples, dtype=np.complex128),
                dtype=torch.complex128,
                device=device,
            )
            if contour.ndim != 1 or contour.numel() < count:
                raise ValueError("Nautilus contour samples must be a 1D complex vector.")
            indices = torch.linspace(
                0,
                contour.numel() - 1,
                count,
                dtype=torch.float64,
                device=device,
            ).to(torch.int64)
            signal = contour[indices]
            signal = signal - signal.mean()
            signal = signal / torch.clamp(signal.abs().max(), min=1e-12)
        else:
            signal = (
                0.78 * torch.exp(1j * phase)
                + 0.29 * torch.exp(-2j * phase)
                + 0.13 * torch.exp(4j * phase)
                + 0.07 * torch.exp(-7j * phase)
            )
        signal = signal * torch.exp(1j * 2.0 * torch.pi * t)
    elif family in {"dtft_dft_roots", "fourier_matrix", "fft_butterflies"}:
        signal = (
            torch.exp(1j * (2.0 * phase + 0.4 * t))
            + 0.65 * torch.exp(-1j * 5.0 * phase)
            + 0.28 * torch.exp(1j * 11.0 * phase)
        )
    elif family == "spectral_leakage_windows":
        window = torch.hann_window(
            count,
            periodic=False,
            dtype=torch.float64,
            device=device,
        )
        signal = window * torch.exp(1j * (7.4 + 0.6 * t) * phase)
    elif family == "convolution_dpss":
        window = torch.kaiser_window(
            count,
            periodic=False,
            beta=3.5 + 5.0 * t,
            dtype=torch.float64,
            device=device,
        )
        signal = window * (
            torch.exp(1j * 4.0 * phase)
            + 0.45 * torch.exp(-1j * 7.0 * phase)
        )
    elif family == "dirac_sampling_comb":
        signal = torch.zeros(count, dtype=torch.complex128, device=device)
        impulse_index = int(t * (count - 1)) % count
        signal[impulse_index] = 1.0
    elif family == "nyquist_aliasing":
        signal = torch.exp(
            1j * (count / 2.0 - 1.0 + 3.0 * t) * phase
        )
    elif family in {
        "laplace_z_mapping",
        "roc_bibo",
        "bode_fir_iir",
        "moving_average_notches",
    }:
        pole = 0.25 + 0.68 * t
        signal = pole**n * torch.exp(1j * 0.34 * n)
        if family == "moving_average_notches":
            filtered = torch.zeros_like(signal)
            for delay in range(5):
                if delay == 0:
                    filtered = filtered + signal
                else:
                    filtered[delay:] = filtered[delay:] + signal[:-delay]
            signal = filtered / 5.0
    elif family == "nlse_tdse":
        x = torch.linspace(-3.0, 3.0, count, dtype=torch.float64, device=device)
        width = 0.35 + 0.9 * t
        envelope = 1.0 / torch.cosh(x / width)
        signal = envelope * torch.exp(1j * (2.2 * x + t * x.square()))
    elif family == "gabor_heisenberg_uncertainty":
        x = torch.linspace(-3.0, 3.0, count, dtype=torch.float64, device=device)
        sigma = 0.28 + 0.95 * t
        carrier = 2.5 + 2.0 * t
        signal = torch.exp(-x.square() / (2.0 * sigma**2)) * torch.exp(
            1j * carrier * x
        )
    elif family == "drude_von_neumann":
        signal = torch.exp(-(0.08 + 1.8 * t) * n / count) * torch.exp(
            1j * 0.6 * phase
        )
    elif family == "directed_graph_fourier_hilbert":
        signal = (
            torch.exp(1j * phase)
            + 0.72 * torch.exp(-3j * phase)
            + 0.24 * torch.exp(7j * phase)
        )
    elif family == "quaternion_bearings":
        signal = torch.cos(phase) + 1j * (0.75 * torch.sin(phase + 0.8 * t))
    elif family in {
        "naval_microgrid",
        "tokamak_mse",
        "pmsm_identification",
        "fbg_generator",
    }:
        signal = (
            0.9 * torch.exp(1j * 2.0 * phase)
            + 0.38 * torch.exp(-1j * 5.0 * phase)
            + 0.15 * torch.exp(1j * (12.0 + 2.0 * t) * phase)
        )
    elif family in {"ssvep_bci", "one_bit_psd"}:
        signal = torch.sign(torch.sin((7.0 + 2.0 * t) * phase)) + (
            0.2j * torch.sin(2.0 * phase)
        )
    elif family in {
        "vehicle_mr_suspension",
        "medical_industrial_imaging",
        "cdi_rasm",
    }:
        signal = torch.exp(-0.12 * n / count) * (
            torch.sin(2.0 * phase)
            + 1j * torch.cos(4.0 * phase + t)
        )
    elif family == "epistemic_gap_inventory":
        signal = (
            torch.exp(1j * phase)
            - 0.75 * torch.exp(-2j * phase)
            + 0.25 * torch.exp(5j * phase)
        )
    elif family == "orbital_synthesis":
        eccentricity = 0.22 + 0.07 * torch.sin(2.0 * torch.pi * t)
        mean_anomaly = phase + 2.0 * torch.pi * t
        precession = 0.12 * torch.sin(2.0 * torch.pi * np.sqrt(2.0) * t)
        orders = np.arange(-12, 13, dtype=np.float64)
        coefficients = torch.as_tensor(
            jv(orders, float(eccentricity.item())),
            dtype=torch.float64,
            device=device,
        )
        order_tensor = torch.as_tensor(orders, dtype=torch.float64, device=device)
        signal = torch.sum(
            coefficients[:, None]
            * torch.exp(1j * (order_tensor[:, None] + 1.0) * mean_anomaly[None, :]),
            dim=0,
        )
        signal = signal * torch.exp(1j * precession)
    else:
        signal = (
            torch.exp(1j * phase)
            + 0.52 * torch.exp(-2j * phase)
            + 0.21 * torch.exp(1j * (5.0 + t) * phase)
        )

    result = signal.to(torch.complex128)
    if result.shape != (count,):
        raise ValueError(f"Family {family!r} returned an invalid sample shape.")
    if not bool(torch.isfinite(result.real).all()) or not bool(
        torch.isfinite(result.imag).all()
    ):
        raise ValueError(f"Family {family!r} produced a non-finite signal.")
    return result


def _givens_rotation4_tensor(progress: float, device):
    torch = get_torch()
    if not 0.0 <= progress <= 1.0:
        raise ValueError("progress must lie in [0, 1].")
    t = float(progress)
    matrix = torch.eye(4, dtype=torch.float64, device=device)
    planes = (
        (0, 1, 2.0 * torch.pi * t),
        (0, 2, torch.pi * t),
        (0, 3, 0.75 * torch.pi * t),
        (1, 2, 1.5 * torch.pi * t),
        (1, 3, 0.5 * torch.pi * t),
        (2, 3, 1.25 * torch.pi * t),
    )
    for first, second, angle in planes:
        cosine = torch.cos(torch.as_tensor(angle, dtype=torch.float64, device=device))
        sine = torch.sin(torch.as_tensor(angle, dtype=torch.float64, device=device))
        rotation = torch.eye(4, dtype=torch.float64, device=device)
        rotation[first, first] = cosine
        rotation[second, second] = cosine
        rotation[first, second] = -sine
        rotation[second, first] = sine
        matrix = rotation @ matrix
    return matrix


def givens_rotation4(progress: float) -> NDArray[np.float64]:
    """Construct a smooth proper orthogonal SO(4) rotation on the accelerator."""
    return np.asarray(to_numpy(_givens_rotation4_tensor(progress, get_device())), dtype=np.float64)

def _orthogonal_projection_matrices_tensor(progress: float, device) -> dict[str, object]:
    torch = get_torch()
    rotation = _givens_rotation4_tensor(progress, device)
    oblique = torch.tensor(
        [[1.0, 0.0, 1.0, 0.0], [0.0, 1.0, 0.0, 1.0]],
        dtype=torch.float64,
        device=device,
    ) / torch.sqrt(torch.tensor(2.0, dtype=torch.float64, device=device))
    oblique = oblique @ rotation
    return {
        "4d": oblique,
        "xy": torch.tensor(
            [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0]],
            dtype=torch.float64,
            device=device,
        ),
        "re_im": torch.tensor(
            [[0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]],
            dtype=torch.float64,
            device=device,
        ),
    }


def orthogonal_projection_matrices(
    progress: float,
) -> dict[str, NDArray[np.float64]]:
    """Return orthogonal coordinate planes computed on the accelerator."""
    matrices = _orthogonal_projection_matrices_tensor(progress, get_device())
    return {
        name: np.asarray(to_numpy(matrix), dtype=np.float64)
        for name, matrix in matrices.items()
    }

def _julia_escape_texture_tensor(
    coordinates,
    progress: float,
    *,
    iterations: int = 64,
):
    torch = get_torch()
    points = torch.as_tensor(coordinates, dtype=torch.complex128, device=get_device())
    t = float(progress)
    parameter = -0.74543 + 0.18620j + 0.018 * torch.exp(
        torch.as_tensor(2j * torch.pi * t, dtype=torch.complex128, device=points.device)
    )
    orbit = 0.52 * points
    escaped_at = torch.full(
        points.shape,
        int(iterations),
        dtype=torch.float64,
        device=points.device,
    )
    active = torch.ones(points.shape, dtype=torch.bool, device=points.device)
    for index in range(int(iterations)):
        next_orbit = orbit.square() + parameter
        newly_escaped = active & (next_orbit.abs() > 2.0)
        escaped_at = torch.where(newly_escaped, float(index + 1), escaped_at)
        orbit = torch.where(active, next_orbit, orbit)
        active = active & ~newly_escaped
        if not bool(torch.any(active)):
            break
    escaped = escaped_at < int(iterations)
    smooth = escaped_at - torch.log2(torch.clamp(torch.log(orbit.abs()), min=1e-12))
    return torch.clamp(torch.where(escaped, smooth, escaped_at) / int(iterations), 0.0, 1.0)


def julia_escape_texture(
    coordinates: ComplexArray,
    progress: float,
    *,
    iterations: int = 64,
) -> FloatArray:
    """Evaluate a quadratic Julia escape-time field on the configured accelerator."""
    if not 0.0 <= progress <= 1.0:
        raise ValueError("progress must lie in [0, 1].")
    if isinstance(iterations, bool) or int(iterations) != iterations or iterations < 8:
        raise ValueError("iterations must be an integer of at least 8.")
    points = np.asarray(coordinates, dtype=np.complex128)
    if points.ndim != 2 or not (np.isfinite(points.real).all() and np.isfinite(points.imag).all()):
        raise ValueError("Julia coordinates must be a finite 2D complex array.")
    texture = _julia_escape_texture_tensor(points, progress, iterations=int(iterations))
    return np.asarray(to_numpy(texture), dtype=np.float64)

def complex_projection_frame(
    family: str,
    grid: ComplexPlaneGrid,
    progress: float,
    *,
    contour_samples: ComplexArray | None = None,
) -> ComplexProjectionFrame:
    """Calculate DFT/Z fields, SO(4) projections, coloring and Julia texture on CUDA."""
    if not np.isfinite(float(progress)) or not 0.0 <= float(progress) <= 1.0:
        raise ValueError("progress must be finite and in [0, 1].")
    torch = get_torch()
    device = get_device()
    temporal_law = temporal_law_for_family(family)
    effective_time = temporal_coordinate(float(progress), temporal_law)
    coordinates = grid.coordinates()
    sequence_t = _family_signal_tensor(
        family,
        effective_time,
        contour_samples=contour_samples,
    )
    coordinates_t = torch.as_tensor(coordinates, dtype=torch.complex128, device=device)
    dft_t = torch.fft.fft(sequence_t) / sequence_t.numel()
    q = torch.exp(coordinates_t)
    if family == "complex_residues":
        _complex_residue_evaluator()
        pole_translation = 0.018 * np.exp(2j * np.pi * effective_time)
        shifted = q - complex(pole_translation)
        field_t = 1.0 / ((shifted - 1j) * (shifted - 1.0 - 1j))
    else:
        indices = torch.arange(sequence_t.numel(), dtype=torch.float64, device=device)
        powers = torch.exp(-indices[:, None, None] * torch.log(q)[None, :, :])
        field_t = torch.sum(sequence_t[:, None, None] * powers, dim=0)

    valid_t = torch.isfinite(field_t.real) & torch.isfinite(field_t.imag)
    magnitude = torch.abs(field_t[valid_t])
    robust_scale = (
        torch.quantile(magnitude, 0.975)
        if magnitude.numel()
        else torch.ones((), dtype=torch.float64, device=device)
    )
    robust_scale = torch.clamp(robust_scale, min=1e-12)
    x_scale = max(abs(grid.real_min), abs(grid.real_max), 1e-12)
    y_scale = max(abs(grid.imag_min), abs(grid.imag_max), 1e-12)
    embedding_t = torch.stack(
        (
            coordinates_t.real / x_scale,
            coordinates_t.imag / y_scale,
            torch.clamp(field_t.real / robust_scale, -1.5, 1.5),
            torch.clamp(field_t.imag / robust_scale, -1.5, 1.5),
        ),
        dim=-1,
    )
    embedding_t = torch.where(valid_t[..., None], embedding_t, 0.0)
    rotation_t = _givens_rotation4_tensor(effective_time, device)
    matrices_t = _orthogonal_projection_matrices_tensor(effective_time, device)
    flat = embedding_t.reshape(-1, 4)
    projection3d_t = (flat @ rotation_t[:3, :].T).reshape(*coordinates.shape, 3)
    projections_t = {
        name: (flat @ matrix.T).reshape(*coordinates.shape, 2)
        for name, matrix in matrices_t.items()
    }
    rgba_t = _domain_coloring_tensor(
        field_t,
        colormap="twilight_shifted",
        magnitude_quantiles=(0.015, 0.985),
        contour_bands=18,
    )
    fractal_t = _julia_escape_texture_tensor(coordinates_t, effective_time)
    fractal_luminance = 0.72 + 0.28 * torch.cos(8.0 * torch.pi * fractal_t).square()
    rgba_t = rgba_t.clone()
    rgba_t[..., :3] *= fractal_luminance.to(torch.float32)[..., None]
    rgba_t[..., 3] = torch.where(valid_t, rgba_t[..., 3], 0.0)

    return ComplexProjectionFrame(
        family=family,
        progress=float(progress),
        effective_time=effective_time,
        temporal_law=temporal_law,
        coordinates=coordinates,
        signal=np.asarray(to_numpy(sequence_t), dtype=np.complex128),
        dft_coefficients=np.asarray(to_numpy(dft_t), dtype=np.complex128),
        field=np.asarray(to_numpy(field_t), dtype=np.complex128),
        embedding4d=np.asarray(to_numpy(embedding_t), dtype=np.float64),
        rotation4d=np.asarray(to_numpy(rotation_t), dtype=np.float64),
        projection3d=np.asarray(to_numpy(projection3d_t), dtype=np.float64),
        projections={
            name: np.asarray(to_numpy(values), dtype=np.float64)
            for name, values in projections_t.items()
        },
        rgba=np.asarray(to_numpy(rgba_t), dtype=np.float32),
        fractal_texture=np.asarray(to_numpy(fractal_t), dtype=np.float64),
        valid=np.asarray(to_numpy(valid_t), dtype=np.bool_),
    )

def validate_complex_projection(
    frame: ComplexProjectionFrame,
    *,
    atol: float = 2e-12,
) -> dict[str, object]:
    """Return numerical evidence for DFT, SO(4), projection and field invariants."""
    identity = np.eye(4, dtype=np.float64)
    rotation_error = float(np.linalg.norm(frame.rotation4d @ frame.rotation4d.T - identity))
    determinant = float(np.linalg.det(frame.rotation4d))
    projection_matrices = orthogonal_projection_matrices(frame.effective_time)
    projection_errors = {
        name: float(np.linalg.norm(matrix @ matrix.T - np.eye(2)))
        for name, matrix in projection_matrices.items()
    }
    projection3d_matrix = givens_rotation4(frame.effective_time)[:3, :]
    projection3d_error = float(
        np.linalg.norm(projection3d_matrix @ projection3d_matrix.T - np.eye(3))
    )
    reconstructed = inverse_discrete_fourier_transform(frame.dft_coefficients)
    dft_error = float(np.max(np.abs(reconstructed - frame.signal)))
    unit_circle = np.exp(2j * np.pi * np.arange(frame.signal.size) / frame.signal.size)
    dft_from_z = z_transform(frame.signal, unit_circle)
    z_dft_error = float(np.max(np.abs(dft_from_z - np.fft.fft(frame.signal))))
    finite_count = int(np.count_nonzero(frame.valid))
    sample_count = int(frame.valid.size)
    finite_fraction = finite_count / sample_count
    checks = {
        "rotation_orthogonal": rotation_error <= atol,
        "rotation_proper": abs(determinant - 1.0) <= atol,
        "projections_row_orthonormal": (
            all(error <= atol for error in projection_errors.values())
            and projection3d_error <= atol
        ),
        "dft_inverse_consistent": dft_error <= atol,
        "z_transform_equals_dft_on_unit_circle": z_dft_error <= atol * frame.signal.size,
        "field_finite_fraction": finite_fraction >= 0.98,
        "embedding_4d": frame.embedding4d.shape[-1] == 4,
    }
    return {
        "status": "PASS" if all(checks.values()) else "FAIL",
        "family": frame.family,
        "progress": frame.progress,
        "effective_time": frame.effective_time,
        "temporal_law": frame.temporal_law,
        "dimension": 4,
        "samples": sample_count,
        "finite_samples": finite_count,
        "finite_fraction": finite_fraction,
        "checks": checks,
        "rotation_orthogonality_error": rotation_error,
        "rotation_determinant": determinant,
        "projection_orthogonality_errors": projection_errors,
        "projection3d_orthogonality_error": projection3d_error,
        "fractal_texture_finite": bool(np.isfinite(frame.fractal_texture).all()),
        "dft_inverse_max_error": dft_error,
    }


def validate_projection_suite(
    shots: list[dict[str, object]],
    *,
    progress_values: tuple[float, ...] = (0.0, 0.5, 1.0),
    contour_samples: ComplexArray | None = None,
) -> dict[str, object]:
    """Exercise every screenplay family at multiple times before rendering."""
    grid = ComplexPlaneGrid(
        real_min=-0.8,
        real_max=0.8,
        imag_min=-np.pi,
        imag_max=np.pi,
        columns=17,
        rows=13,
    )
    results: list[dict[str, object]] = []
    for shot in shots:
        family = str(shot["visual_family"])
        shot_id = str(shot["shot_id"])
        for progress in progress_values:
            frame = complex_projection_frame(
                family,
                grid,
                float(progress),
                contour_samples=contour_samples,
            )
            result = validate_complex_projection(frame)
            results.append({"shot_id": shot_id, **result})
    failed = [item for item in results if item["status"] != "PASS"]
    return {
        "schema": "dft-studio-complex-projection-validation-v1",
        "status": "FAIL" if failed else "PASS",
        "dimension": 4,
        "time_samples": list(progress_values),
        "shots_checked": len(shots),
        "evaluations": len(results),
        "failed_evaluations": failed,
        "results": results,
    }
