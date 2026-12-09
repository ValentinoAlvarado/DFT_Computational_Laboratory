"""Numerical models for the Fourier/Z-transform discovery film.

The scene layer consumes these models; all large linear-algebra, FFT, complex
field, and concentration computations are dispatched to the configured device.
The Nautilus asset is interpreted only as a 2-D closed silhouette.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy
from dft_studio.signals.fourier.dft import dft, dft_matrix, idft
from dft_studio.signals.z_transform.lti import (
    frequency_response,
    moving_average_zeros,
)

ComplexArray = NDArray[np.complex128]
FloatArray = NDArray[np.float64]


def _repository_root() -> Path:
    return Path(__file__).resolve().parents[3]


@dataclass(frozen=True, slots=True)
class NautilusFourierModel:
    """Equal-arclength samples and finite Fourier reconstructions of a 2-D outline."""

    samples: ComplexArray
    coefficients: ComplexArray
    harmonic_numbers: NDArray[np.int64]
    reconstructions: dict[int, ComplexArray]
    rmse: dict[int, float]
    total_arclength: float

    def __post_init__(self) -> None:
        size = self.samples.size
        if self.samples.ndim != 1 or size < 32:
            raise ValueError("Nautilus samples must be a 1-D vector with at least 32 points.")
        if self.coefficients.shape != self.samples.shape:
            raise ValueError("Nautilus samples and Fourier coefficients must have equal shape.")
        if self.harmonic_numbers.shape != self.samples.shape:
            raise ValueError("Harmonic-number array must match the sample vector.")
        if not np.isfinite(self.samples.real).all() or not np.isfinite(self.samples.imag).all():
            raise ValueError("Nautilus contour samples must be finite.")
        for order, curve in self.reconstructions.items():
            if curve.shape != self.samples.shape or order not in self.rmse:
                raise ValueError("Each requested order requires one full reconstruction and RMSE.")


@dataclass(frozen=True, slots=True)
class DPSSModel:
    """Eigenvalue concentration spectrum of the finite discrete prolate operator."""

    eigenvalues: FloatArray
    time_bandwidth: float
    sample_count: int
    transition_count: int
    effective_dimension: float

    def __post_init__(self) -> None:
        if self.eigenvalues.shape != (self.sample_count,):
            raise ValueError("DPSS eigenvalue vector has the wrong dimension.")
        if not np.isfinite(self.eigenvalues).all():
            raise ValueError("DPSS eigenvalues must be finite.")
        if np.any(self.eigenvalues < -1e-10) or np.any(self.eigenvalues > 1.0 + 1e-10):
            raise ValueError("DPSS concentration eigenvalues must lie in [0, 1].")


@dataclass(frozen=True, slots=True)
class GraphFourierModel:
    """A Jordan-chain graph and its one-edge cycle closure."""

    chain_eigenvalues: ComplexArray
    cycle_eigenvalues: ComplexArray
    chain_adjacency: NDArray[np.float64]
    cycle_adjacency: NDArray[np.float64]


@dataclass(frozen=True, slots=True)
class KSpaceModel:
    """Synthetic point-scatterer k-space with an explicitly masked beamstop."""

    object_image: NDArray[np.float64]
    kspace_magnitude: FloatArray
    observed_mask: NDArray[np.bool_]
    masked_kspace: ComplexArray
    cdi_singular_values: FloatArray


def _read_svg_polygon(svg_path: str | Path | None = None) -> FloatArray:
    path = (
        Path(svg_path)
        if svg_path is not None
        else _repository_root() / "assets/digital-twin/nautilus/nautilus_outer_silhouette_v3.svg"
    )
    if not path.is_file():
        raise FileNotFoundError(f"Nautilus silhouette asset not found: {path}")
    root = ET.parse(path).getroot()
    path_element = next(
        (element for element in root.iter() if element.tag.rsplit("}", 1)[-1] == "path"),
        None,
    )
    if path_element is None or "d" not in path_element.attrib:
        raise ValueError(f"No SVG path data found in {path}.")
    tokens = re.findall(
        r"[A-Za-z]|[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?",
        path_element.attrib["d"],
    )
    commands = [token for token in tokens if token.isalpha()]
    if any(command not in {"M", "L", "Z"} for command in commands):
        raise ValueError("The Nautilus SVG parser accepts only M, L and Z path commands.")
    values = [float(token) for token in tokens if not token.isalpha()]
    if len(values) < 8 or len(values) % 2:
        raise ValueError("The Nautilus SVG path does not contain coordinate pairs.")
    points = np.asarray(values, dtype=np.float64).reshape(-1, 2)
    if np.linalg.norm(points[0] - points[-1]) < 1e-12:
        points = points[:-1]
    return points


def _equal_arclength_samples(vertices: FloatArray, sample_count: int) -> tuple[ComplexArray, float]:
    if sample_count < 32:
        raise ValueError("sample_count must be at least 32.")
    closed = np.vstack((vertices, vertices[0]))
    segment_starts = closed[:-1]
    segment_vectors = np.diff(closed, axis=0)
    segment_lengths = np.linalg.norm(segment_vectors, axis=1)
    keep = segment_lengths > np.finfo(np.float64).eps
    segment_starts = segment_starts[keep]
    segment_vectors = segment_vectors[keep]
    segment_lengths = segment_lengths[keep]
    if segment_lengths.size < 3:
        raise ValueError("The silhouette must contain at least three nonzero segments.")
    cumulative = np.concatenate(([0.0], np.cumsum(segment_lengths)))
    total = float(cumulative[-1])
    targets = np.linspace(0.0, total, sample_count, endpoint=False)
    segment_index = np.searchsorted(cumulative[1:], targets, side="right")
    local = (targets - cumulative[segment_index]) / segment_lengths[segment_index]
    sampled = segment_starts[segment_index] + local[:, None] * segment_vectors[segment_index]
    centered = sampled - sampled.mean(axis=0, keepdims=True)
    scale = float(np.max(np.linalg.norm(centered, axis=1)))
    if scale <= np.finfo(np.float64).eps:
        raise ValueError("The silhouette has zero spatial extent.")
    normalized = centered / scale
    return normalized[:, 0] + 1j * normalized[:, 1], total


def build_nautilus_fourier_model(
    *,
    sample_count: int = 2048,
    orders: tuple[int, ...] = (1, 3, 9, 32, 256),
    svg_path: str | Path | None = None,
) -> NautilusFourierModel:
    """Compute an arclength-parametrized silhouette reconstruction on CUDA."""
    vertices = _read_svg_polygon(svg_path)
    samples, total_arclength = _equal_arclength_samples(vertices, sample_count)
    coefficients = dft(samples, norm="forward")
    harmonic_numbers = np.rint(np.fft.fftfreq(sample_count) * sample_count).astype(np.int64)
    reconstructions: dict[int, ComplexArray] = {}
    errors: dict[int, float] = {}
    torch = get_torch()
    device = get_device()
    reference = torch.as_tensor(samples, dtype=torch.complex128, device=device)
    for order in orders:
        if isinstance(order, bool) or order < 0:
            raise ValueError("Fourier reconstruction orders must be non-negative integers.")
        retained = np.abs(harmonic_numbers) <= int(order)
        spectrum = np.where(retained, coefficients, 0.0)
        reconstruction = idft(spectrum, norm="forward")
        candidate = torch.as_tensor(reconstruction, dtype=torch.complex128, device=device)
        error = torch.sqrt(torch.mean(torch.abs(reference - candidate).square()))
        reconstructions[int(order)] = reconstruction
        errors[int(order)] = float(error.item())
    return NautilusFourierModel(
        samples=samples,
        coefficients=coefficients,
        harmonic_numbers=harmonic_numbers,
        reconstructions=reconstructions,
        rmse=errors,
        total_arclength=total_arclength,
    )


def build_unitary_dft_model(size: int = 8) -> tuple[ComplexArray, float]:
    """Return U_N and the Frobenius residual of U_N^H U_N - I."""
    matrix = dft_matrix(size, unitary=True)
    torch = get_torch()
    unitary = torch.as_tensor(matrix, dtype=torch.complex128, device=get_device())
    residual = torch.linalg.matrix_norm(
        unitary.mH @ unitary - torch.eye(size, dtype=torch.complex128, device=get_device())
    )
    return matrix, float(residual.item())


def build_dpss_model(
    sample_count: int = 1000,
    half_bandwidth: float = 1.0 / 8.0,
    transition_epsilon: float = 1e-3,
) -> DPSSModel:
    """Diagonalize the finite prolate sinc matrix using the selected accelerator."""
    if sample_count < 16:
        raise ValueError("sample_count must be at least 16.")
    if not 0.0 < half_bandwidth < 0.5:
        raise ValueError("half_bandwidth must lie in (0, 0.5).")
    if not 0.0 < transition_epsilon < 0.5:
        raise ValueError("transition_epsilon must lie in (0, 0.5).")
    torch = get_torch()
    device = get_device()
    indices = torch.arange(sample_count, dtype=torch.float64, device=device)
    delta = indices[:, None] - indices[None, :]
    matrix = 2.0 * half_bandwidth * torch.sinc(2.0 * half_bandwidth * delta)
    eigenvalues = torch.linalg.eigvalsh(matrix).flip(0).clamp(0.0, 1.0)
    transition = (eigenvalues > transition_epsilon) & (eigenvalues < 1.0 - transition_epsilon)
    return DPSSModel(
        eigenvalues=np.asarray(to_numpy(eigenvalues), dtype=np.float64),
        time_bandwidth=float(sample_count * half_bandwidth),
        sample_count=sample_count,
        transition_count=int(transition.sum().item()),
        effective_dimension=float(eigenvalues.sum().item()),
    )


def build_maf_model(
    lengths: tuple[int, ...] = (10, 5, 10),
    frequency_count: int = 4097,
) -> tuple[FloatArray, ComplexArray, ComplexArray, FloatArray]:
    """Return cascade taps, unit-circle zeros and frequency response."""
    if not lengths or frequency_count < 64:
        raise ValueError("MAF cascade requires lengths and at least 64 frequency samples.")
    from dft_studio.signals.z_transform.lti import moving_average_cascade_coefficients

    coefficients = moving_average_cascade_coefficients(lengths)
    omega = np.linspace(0.0, np.pi, frequency_count, dtype=np.float64)
    response = frequency_response(coefficients, [1.0], omega)
    zeros = np.concatenate([moving_average_zeros(length) for length in lengths])
    return coefficients, zeros, response, omega


def build_graph_fourier_model(node_count: int = 20) -> GraphFourierModel:
    """Compare a nilpotent directed path with its cyclic closure."""
    if node_count < 4:
        raise ValueError("node_count must be at least four.")
    torch = get_torch()
    device = get_device()
    chain = torch.zeros((node_count, node_count), dtype=torch.float64, device=device)
    indices = torch.arange(node_count - 1, device=device)
    chain[indices, indices + 1] = 1.0
    cycle = chain.clone()
    cycle[-1, 0] = 1.0
    chain_eigenvalues = torch.linalg.eigvals(chain.to(torch.complex128))
    cycle_eigenvalues = torch.linalg.eigvals(cycle.to(torch.complex128))
    return GraphFourierModel(
        chain_eigenvalues=np.asarray(to_numpy(chain_eigenvalues), dtype=np.complex128),
        cycle_eigenvalues=np.asarray(to_numpy(cycle_eigenvalues), dtype=np.complex128),
        chain_adjacency=np.asarray(to_numpy(chain), dtype=np.float64),
        cycle_adjacency=np.asarray(to_numpy(cycle), dtype=np.float64),
    )


def build_kspace_model(size: int = 128, beamstop_width: int = 15) -> KSpaceModel:
    """Create a deterministic nine-scatterer example and its masked Fourier data."""
    if size < 32 or beamstop_width < 1 or beamstop_width >= size // 2:
        raise ValueError("Invalid k-space dimensions or beamstop width.")
    torch = get_torch()
    device = get_device()
    object_image = torch.zeros((size, size), dtype=torch.float64, device=device)
    locations = (
        (size // 4, size // 4),
        (size // 4, size // 2),
        (size // 4, 3 * size // 4),
        (size // 2, size // 4),
        (size // 2, size // 2),
        (size // 2, 3 * size // 4),
        (3 * size // 4, size // 4),
        (3 * size // 4, size // 2),
        (3 * size // 4, 3 * size // 4),
    )
    for index, (row, column) in enumerate(locations):
        object_image[row, column] = 1.0 + 0.1 * index
    kspace = torch.fft.fftshift(torch.fft.fft2(object_image.to(torch.complex128), norm="ortho"))
    center = size // 2
    half = beamstop_width // 2
    mask = torch.ones((size, size), dtype=torch.bool, device=device)
    mask[center - half : center + half + 1, center - half : center + half + 1] = False
    observed = torch.where(mask, kspace, 0.0)
    fourier = torch.fft.fft(torch.eye(size, dtype=torch.complex128, device=device), norm="ortho")
    missing_indices = torch.arange(center - half, center + half + 1, device=device)
    observed_indices = torch.cat(
        (
            torch.arange(0, center - half, device=device),
            torch.arange(center + half + 1, size, device=device),
        )
    )
    restriction = fourier[observed_indices][:, missing_indices]
    singular_values = torch.linalg.svdvals(restriction)
    return KSpaceModel(
        object_image=np.asarray(to_numpy(object_image), dtype=np.float64),
        kspace_magnitude=np.asarray(to_numpy(torch.abs(kspace)), dtype=np.float64),
        observed_mask=np.asarray(to_numpy(mask), dtype=np.bool_),
        masked_kspace=np.asarray(to_numpy(observed), dtype=np.complex128),
        cdi_singular_values=np.asarray(to_numpy(singular_values), dtype=np.float64),
    )


def build_quaternion_stokes_model(sample_count: int = 1024) -> tuple[FloatArray, FloatArray]:
    """Compute a normalized Stokes trajectory for a deterministic complex pair."""
    if sample_count < 32:
        raise ValueError("sample_count must be at least 32.")
    torch = get_torch()
    device = get_device()
    time = torch.linspace(0.0, 2.0 * torch.pi, sample_count, dtype=torch.float64, device=device)
    first = torch.exp(1j * time)
    second = 0.75 * torch.exp(1j * (2.0 * time + 0.8))
    s0 = first.abs().square() + second.abs().square()
    cross = first * torch.conj(second)
    s1 = first.abs().square() - second.abs().square()
    s2 = 2.0 * cross.real
    s3 = 2.0 * cross.imag
    stokes = torch.stack((s1, s2, s3), dim=-1) / s0[:, None]
    degree = torch.linalg.vector_norm(stokes, dim=-1)
    return (
        np.asarray(to_numpy(stokes), dtype=np.float64),
        np.asarray(to_numpy(degree), dtype=np.float64),
    )


def discovery_numerical_audit() -> dict[str, object]:
    """Run deterministic numerical gates used before rendering the sequence."""
    naut = build_nautilus_fourier_model(sample_count=512, orders=(1, 3, 9, 32, 128))
    matrix, dft_residual = build_unitary_dft_model(8)
    dpss = build_dpss_model(sample_count=256, half_bandwidth=1.0 / 8.0)
    maf, zeros, response, omega = build_maf_model(lengths=(10, 5, 10), frequency_count=257)
    graph = build_graph_fourier_model(20)
    kspace = build_kspace_model(size=64, beamstop_width=9)
    stokes, degree = build_quaternion_stokes_model(256)
    torch = get_torch()
    device = get_device()
    checks = {
        "nautilus_equal_arclength_fourier": bool(
            np.all(np.diff(list(naut.rmse.values())) <= 1e-12)
        ),
        "unitary_dft": dft_residual < 1e-10 and matrix.shape == (8, 8),
        "dpss_spectrum": dpss.eigenvalues.size == 256 and 0.0 <= dpss.effective_dimension <= 256.0,
        "maf_dc_gain": bool(np.isclose(response[0], 1.0, atol=1e-10)),
        "maf_zeros_on_unit_circle": bool(np.allclose(np.abs(zeros), 1.0, atol=1e-10)),
        "graph_cycle_spectrum": bool(
            np.allclose(np.sort(np.abs(graph.cycle_eigenvalues)), 1.0, atol=1e-10)
        ),
        "kspace_finite": bool(np.isfinite(kspace.kspace_magnitude).all()),
        "stokes_physical_bound": bool(np.all(degree <= 1.0 + 1e-10)),
    }
    return {
        "status": "PASS" if all(checks.values()) else "FAIL",
        "device": str(device),
        "checks": checks,
        "dpss_transition_count_n256": dpss.transition_count,
        "dpss_effective_dimension_n256": dpss.effective_dimension,
        "nautilus_rmse": naut.rmse,
        "unitary_dft_residual": dft_residual,
        "maf_tap_count": int(maf.size),
        "maf_frequency_samples": int(omega.size),
        "graph_nodes": int(graph.chain_adjacency.shape[0]),
        "kspace_observed_fraction": float(kspace.observed_mask.mean()),
        "stokes_max_degree": float(np.max(degree)),
        "torch_version": torch.__version__,
    }
