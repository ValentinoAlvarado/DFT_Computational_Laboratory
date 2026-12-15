"""Numerical core for the Slepian/DPSS spectral-concentration film scene.

The module separates all numerical work from Manim.  The one-dimensional
reference case reproduces the finite prolate matrix exactly; the two-dimensional
example and multitaper signal are deterministic synthetic demonstrations (S1).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from math import ceil, floor, log, pi
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]
IntArray = NDArray[np.int64]

SCENE_DURATION_SECONDS = 205.0
SHOT_DURATIONS_SECONDS = (34.0, 40.0, 45.0, 42.0, 44.0)
SCENE_FRAME_RATE = 60
SCENE_FRAME_COUNT = int(SCENE_DURATION_SECONDS * SCENE_FRAME_RATE)


@dataclass(frozen=True, slots=True)
class ProlateEigensystem:
    """Descending eigensystem of the finite-bandwidth concentration operator."""

    matrix: FloatArray
    eigenvalues: FloatArray
    eigenvectors: FloatArray  # One DPSS per column.
    trace: float
    trace_error: float
    orthogonality_error: float
    eigen_residual: float


@dataclass(frozen=True, slots=True)
class ConcentrationCounts:
    """Counts below, inside, and above the epsilon transition interval."""

    concentrated: int
    transition: int
    unconcentrated: int

    @property
    def total(self) -> int:
        return self.concentrated + self.transition + self.unconcentrated


@dataclass(frozen=True, slots=True)
class MultitaperResult:
    """One-sided PSD estimates and the DPSS tapers used to compute them."""

    frequencies: FloatArray
    individual_psd: FloatArray
    mean_psd: FloatArray
    tapers: FloatArray


@dataclass(frozen=True, slots=True)
class ContourGeometry:
    """Uniform arc-length sampling and local Frenet frame of a source SVG contour."""

    points: FloatArray  # Normalized image coordinates: x right, y down.
    perimeter_px: float
    signed_area_px2: float
    first_tangent: FloatArray
    first_normal: FloatArray


@dataclass(frozen=True, slots=True)
class Nonconvex2DResult:
    """Finite periodic-grid concentration operator on a square-with-hole domain.

    This is an S1 computational illustration of interior/boundary concentration;
    it is not a numerical reproduction of the constants in the 2024 paper.
    """

    grid_x: FloatArray
    grid_y: FloatArray
    spatial_mask: NDArray[np.bool_]
    positions_yx: IntArray
    eigenvalues: FloatArray
    eigenvectors: FloatArray  # Eigenvectors are columns.
    transition_mode_index: int


def _validate_n_points(n_points: int) -> None:
    if isinstance(n_points, bool) or not isinstance(n_points, int) or n_points < 2:
        raise ValueError("n_points must be an integer greater than or equal to 2.")


def _validate_half_bandwidth(half_bw: float) -> None:
    if not np.isfinite(half_bw) or not 0.0 < half_bw < 0.5:
        raise ValueError("half_bw must be finite and satisfy 0 < half_bw < 0.5.")


def _validate_epsilon(eps: float) -> None:
    if not np.isfinite(eps) or not 0.0 < eps < 0.5:
        raise ValueError("eps must be finite and satisfy 0 < eps < 0.5.")


def prolate_matrix(n_points: int, half_bw: float) -> FloatArray:
    """Build B[m,n] = sin(2πW(m-n))/(π(m-n)), with B[m,m] = 2W.

    ``numpy.sinc`` is sin(πx)/(πx), so the expression is implemented as
    ``2 W sinc(2 W (m-n))`` without a removable-singularity branch.
    """
    _validate_n_points(n_points)
    _validate_half_bandwidth(half_bw)
    indices = np.arange(n_points, dtype=np.float64)
    difference = indices[:, None] - indices[None, :]
    matrix = 2.0 * half_bw * np.sinc(2.0 * half_bw * difference)
    return np.asarray((matrix + matrix.T) * 0.5, dtype=np.float64)


def slepian_eigensystem(n_points: int, half_bw: float) -> ProlateEigensystem:
    """Return descending concentration eigenvalues and orthonormal DPSS vectors.

    SciPy's DPSS construction uses the commuting symmetric tridiagonal
    eigenproblem, avoiding a dense O(N^3) eigensolve for production-sized N.
    The dense prolate matrix is still built for independent residual checks.
    """
    _validate_n_points(n_points)
    _validate_half_bandwidth(half_bw)
    matrix = prolate_matrix(n_points, half_bw)
    try:
        from scipy.signal.windows import dpss

        sequences, concentrations = dpss(
            n_points,
            n_points * half_bw,
            Kmax=n_points,
            sym=True,
            norm=2,
            return_ratios=True,
        )
        vectors = np.asarray(sequences.T, dtype=np.float64)
        eigenvalues = np.asarray(concentrations, dtype=np.float64)
    except ImportError:
        if n_points > 2048:
            raise RuntimeError(
                "SciPy is required for DPSS eigensystems above N=2048; "
                "install the existing cinema extra rather than adding a new dependency."
            ) from None
        eigenvalues_ascending, vectors_ascending = np.linalg.eigh(matrix)
        order = np.argsort(eigenvalues_ascending)[::-1]
        eigenvalues = eigenvalues_ascending[order]
        vectors = vectors_ascending[:, order]

    # Roundoff can put ratios a few ulps outside their analytic [0, 1] range.
    eigenvalues = np.clip(eigenvalues, 0.0, 1.0)
    trace = float(np.trace(matrix))
    trace_error = abs(trace - 2.0 * n_points * half_bw)
    identity = np.eye(n_points, dtype=np.float64)
    orthogonality_error = float(np.linalg.norm(vectors.T @ vectors - identity, ord="fro"))
    residual = matrix @ vectors - vectors * eigenvalues[None, :]
    eigen_residual = float(np.linalg.norm(residual, ord="fro"))
    return ProlateEigensystem(
        matrix=matrix,
        eigenvalues=eigenvalues,
        eigenvectors=vectors,
        trace=trace,
        trace_error=trace_error,
        orthogonality_error=orthogonality_error,
        eigen_residual=eigen_residual,
    )


def concentration_counts(eigenvalues: NDArray[Any], eps: float) -> ConcentrationCounts:
    """Count λ ≥ 1−ε, ε < λ < 1−ε, and λ ≤ ε, respectively."""
    _validate_epsilon(eps)
    values = np.asarray(eigenvalues, dtype=np.float64)
    if values.ndim != 1 or not np.all(np.isfinite(values)):
        raise ValueError("eigenvalues must be a finite one-dimensional array.")
    if np.any(values < -1e-12) or np.any(values > 1.0 + 1e-12):
        raise ValueError("concentration eigenvalues must lie in [0, 1].")
    concentrated = int(np.count_nonzero(values >= 1.0 - eps))
    unconcentrated = int(np.count_nonzero(values <= eps))
    transition = int(values.size - concentrated - unconcentrated)
    return ConcentrationCounts(concentrated, transition, unconcentrated)


def krd_bounds(n_points: int, half_bw: float, eps: float) -> dict[str, Any]:
    """Evaluate previous transition bounds and the two KRD theorem bounds.

    Returned integer bounds are the greatest integer not exceeding each real
    upper bound. Since the unknown transition count is integer-valued, flooring
    a valid real upper bound is both exact and sharper. Theorem 1 is expressed
    as twice a ceiling in the source theorem and is retained in that form.
    """
    _validate_n_points(n_points)
    _validate_half_bandwidth(half_bw)
    _validate_epsilon(eps)
    nw = n_points * half_bw
    product = eps * (1.0 - eps)

    zhu_wakin_raw = (
        (2.0 / pi**2) * log(n_points - 1.0)
        + (2.0 / pi**2) * (2.0 * n_points - 1.0) / (n_points - 1.0)
    ) / product
    boulsane_raw = (
        (1.0 / pi**2) * log(2.0 * nw)
        + 0.45
        - (2.0 / 3.0) * half_bw**2
        + np.sin(2.0 * pi * nw) ** 2 / (6.0 * pi**2 * n_points**2)
    ) / product
    fast_slepian_raw = (
        (8.0 / pi**2) * log(8.0 * n_points) + 12.0
    ) * log(15.0 / eps)
    theorem_1_inner = (
        (1.0 / pi**2)
        * log(4.0 * n_points)
        * log(4.0 / product)
    )
    theorem_1 = 2 * ceil(theorem_1_inner)
    theorem_2_raw = (
        (2.0 / pi**2)
        * log(100.0 * nw + 25.0)
        * log(5.0 / product)
        + 7.0
    )
    return {
        "zhu_wakin": floor(zhu_wakin_raw),
        "boulsane_et_al": floor(boulsane_raw),
        "fast_slepian": floor(fast_slepian_raw),
        "krd_theorem_1": theorem_1,
        "krd_theorem_2": floor(theorem_2_raw),
        "raw": {
            "zhu_wakin": float(zhu_wakin_raw),
            "boulsane_et_al": float(boulsane_raw),
            "fast_slepian": float(fast_slepian_raw),
            "krd_theorem_1_inner": float(theorem_1_inner),
            "krd_theorem_2": float(theorem_2_raw),
        },
    }


def dtft_energy_ratio(
    sequence: NDArray[Any],
    half_bw: float,
    *,
    nfft: int = 1 << 22,
) -> float:
    """Numerically integrate the DTFT energy in [−W,W] for a real sequence.

    The calculation uses an independently zero-padded FFT followed by trapezoid
    quadrature over [0,W] and even-symmetry doubling. It is not derived from the
    eigenvalue or the prolate matrix. ``nfft`` must resolve W on the grid to avoid
    boundary interpolation being mistaken for a physical-bandwidth change.
    """
    _validate_half_bandwidth(half_bw)
    values = np.asarray(sequence, dtype=np.float64)
    if values.ndim != 1 or values.size < 2 or not np.all(np.isfinite(values)):
        raise ValueError("sequence must be a finite one-dimensional real array.")
    if isinstance(nfft, bool) or not isinstance(nfft, int) or nfft < values.size:
        raise ValueError("nfft must be an integer not smaller than sequence length.")
    grid_position = half_bw * nfft
    if not np.isclose(grid_position, round(grid_position), atol=1e-12, rtol=0.0):
        raise ValueError("nfft * half_bw must be an integer for exact band-edge quadrature.")
    total_energy = float(np.dot(values, values))
    if total_energy <= 0.0:
        raise ValueError("sequence must have strictly positive energy.")
    spectrum = np.fft.rfft(values, n=nfft)
    stop = int(round(grid_position))
    positive_power = np.abs(spectrum[: stop + 1]) ** 2
    spacing = 1.0 / nfft
    band_energy = 2.0 * spacing * (
        float(np.sum(positive_power))
        - 0.5 * float(positive_power[0])
        - 0.5 * float(positive_power[-1])
    )
    return float(band_energy / total_energy)


def multitaper_psd(
    signal: NDArray[Any],
    nw: float,
    k_tapers: int,
    nfft: int,
    *,
    fs: float = 1.0,
    detrend: bool = False,
) -> MultitaperResult:
    """Compute one-sided DPSS multitaper periodograms and their arithmetic mean."""
    values = np.asarray(signal, dtype=np.float64)
    if values.ndim != 1 or values.size < 4 or not np.all(np.isfinite(values)):
        raise ValueError("signal must be a finite one-dimensional array with at least 4 samples.")
    if not np.isfinite(nw) or not 0.5 < nw < values.size / 2.0:
        raise ValueError("nw must be finite and satisfy 0.5 < nw < N/2.")
    if isinstance(k_tapers, bool) or not isinstance(k_tapers, int) or k_tapers < 1:
        raise ValueError("k_tapers must be a positive integer.")
    if k_tapers > int(2.0 * nw):
        raise ValueError("k_tapers must not exceed floor(2*nw) for this taper bank.")
    if isinstance(nfft, bool) or not isinstance(nfft, int) or nfft < values.size:
        raise ValueError("nfft must be an integer not smaller than signal length.")
    if not np.isfinite(fs) or fs <= 0.0:
        raise ValueError("fs must be finite and positive.")
    try:
        from scipy.signal.windows import dpss
    except ImportError as exc:
        raise RuntimeError("SciPy is required to generate the DPSS multitaper bank.") from exc

    tapers = np.asarray(
        dpss(values.size, nw, Kmax=k_tapers, sym=True, norm=2),
        dtype=np.float64,
    )
    tapered = values[None, :] * tapers
    if detrend:
        tapered = (values - np.mean(values))[None, :] * tapers
    transforms = np.fft.rfft(tapered, n=nfft, axis=1)
    energy_norm = np.sum(tapers**2, axis=1)[:, None]
    estimates = np.abs(transforms) ** 2 / (fs * energy_norm)
    if nfft % 2 == 0:
        estimates[:, 1:-1] *= 2.0
    else:
        estimates[:, 1:] *= 2.0
    frequencies = np.fft.rfftfreq(nfft, d=1.0 / fs)
    return MultitaperResult(
        frequencies=np.asarray(frequencies, dtype=np.float64),
        individual_psd=np.asarray(estimates, dtype=np.float64),
        mean_psd=np.asarray(np.mean(estimates, axis=0), dtype=np.float64),
        tapers=tapers,
    )


def synthetic_multitaper_signal(
    n_points: int = 512,
    *,
    seed: int = 20261215,
) -> FloatArray:
    """Return a deterministic two-tone plus coloured-noise signal (evidence S1)."""
    _validate_n_points(n_points)
    rng = np.random.default_rng(seed)
    time = np.arange(n_points, dtype=np.float64)
    white_noise = rng.normal(size=n_points)
    coloured_noise = np.empty(n_points, dtype=np.float64)
    coloured_noise[0] = white_noise[0]
    for index in range(1, n_points):
        coloured_noise[index] = 0.82 * coloured_noise[index - 1] + white_noise[index]
    coloured_noise /= float(np.std(coloured_noise))
    return np.asarray(
        0.9 * np.cos(2.0 * pi * 0.083 * time)
        + 0.55 * np.cos(2.0 * pi * 0.171 * time + 0.4)
        + 0.35 * coloured_noise,
        dtype=np.float64,
    )


def nonconvex_2d_concentration(grid_size: int = 18) -> Nonconvex2DResult:
    """Build a discrete S1 concentration operator on a square-minus-disk domain.

    A periodic 2-D Fourier projection onto a central square frequency band is
    restricted to a non-convex spatial domain. Eigenvectors are ranked by their
    concentration eigenvalues. No theorem constant from the 2024 source is
    estimated from this finite-grid illustration.
    """
    if isinstance(grid_size, bool) or not isinstance(grid_size, int) or grid_size < 8:
        raise ValueError("grid_size must be an integer greater than or equal to 8.")
    axis = (np.arange(grid_size, dtype=np.float64) + 0.5) / grid_size - 0.5
    grid_x, grid_y = np.meshgrid(axis, axis)
    hole = (grid_x**2 + grid_y**2) < 0.19**2
    spatial_mask = ~hole
    positions = np.argwhere(spatial_mask).astype(np.int64)

    frequency_x = np.fft.fftfreq(grid_size)
    frequency_y = np.fft.fftfreq(grid_size)
    fx, fy = np.meshgrid(frequency_x, frequency_y)
    frequency_mask = (np.abs(fx) <= 0.22) & (np.abs(fy) <= 0.22)
    kernel = np.fft.ifft2(frequency_mask.astype(np.float64)).real
    delta = positions[:, None, :] - positions[None, :, :]
    operator = kernel[delta[..., 0] % grid_size, delta[..., 1] % grid_size]
    operator = np.asarray((operator + operator.T) * 0.5, dtype=np.float64)
    eigenvalues_ascending, vectors_ascending = np.linalg.eigh(operator)
    order = np.argsort(eigenvalues_ascending)[::-1]
    eigenvalues = np.clip(eigenvalues_ascending[order], 0.0, 1.0)
    eigenvectors = vectors_ascending[:, order]
    transition_index = int(np.argmin(np.abs(eigenvalues - 0.5)))
    return Nonconvex2DResult(
        grid_x=np.asarray(grid_x, dtype=np.float64),
        grid_y=np.asarray(grid_y, dtype=np.float64),
        spatial_mask=spatial_mask,
        positions_yx=positions,
        eigenvalues=np.asarray(eigenvalues, dtype=np.float64),
        eigenvectors=np.asarray(eigenvectors, dtype=np.float64),
        transition_mode_index=transition_index,
    )


def krd_sweep(
    *,
    n_points: int = 2048,
    eps: float = 1e-3,
    n_widths: int = 18,
) -> dict[str, FloatArray | IntArray]:
    """Compute a fast, reproducible finite-N sweep for the KRD transition plot.

    Each DPSS call adaptively increases Kmax until the last returned
    concentration eigenvalue is already below epsilon. Consequently all modes
    in the transition interval have been computed, even though tiny tail modes
    are not materialized. This is a render-speed version, not the paper's
    N=2^16 high-resolution reproduction.
    """
    _validate_n_points(n_points)
    _validate_epsilon(eps)
    if isinstance(n_widths, bool) or not isinstance(n_widths, int) or n_widths < 4:
        raise ValueError("n_widths must be an integer greater than or equal to 4.")
    try:
        from scipy.signal.windows import dpss
    except ImportError as exc:
        raise RuntimeError("SciPy is required to evaluate the DPSS transition sweep.") from exc

    bandwidths = np.geomspace(2.0**-14, 2.0**-2, n_widths)
    transitions = np.empty(n_widths, dtype=np.int64)
    first_count = np.empty(n_widths, dtype=np.int64)
    last_count = np.empty(n_widths, dtype=np.int64)
    theorem_1 = np.empty(n_widths, dtype=np.int64)
    theorem_2 = np.empty(n_widths, dtype=np.int64)
    for index, half_bw in enumerate(bandwidths):
        expected_dof = 2.0 * n_points * half_bw
        kmax = min(n_points, max(16, int(ceil(expected_dof + 96.0))))
        while True:
            _sequences, values = dpss(
                n_points,
                n_points * float(half_bw),
                Kmax=kmax,
                sym=True,
                norm=2,
                return_ratios=True,
            )
            if values[-1] <= eps or kmax == n_points:
                break
            kmax = min(n_points, kmax + 64)
        counts = concentration_counts(np.asarray(values), eps)
        transitions[index] = counts.transition
        first_count[index] = counts.concentrated
        last_count[index] = counts.unconcentrated
        bound_values = krd_bounds(n_points, float(half_bw), eps)
        theorem_1[index] = int(bound_values["krd_theorem_1"])
        theorem_2[index] = int(bound_values["krd_theorem_2"])
    return {
        "half_bandwidths": np.asarray(bandwidths, dtype=np.float64),
        "time_bandwidth_products": np.asarray(n_points * bandwidths, dtype=np.float64),
        "transition_counts": transitions,
        "concentrated_counts": first_count,
        "unconcentrated_counts_observed": last_count,
        "krd_theorem_1": theorem_1,
        "krd_theorem_2": theorem_2,
    }


def psd_to_db(
    psd: NDArray[Any],
    *,
    reference_peak: float | None = None,
    floor_db: float = -90.0,
) -> FloatArray:
    """Convert non-negative PSD values to dB using a shared reference peak."""
    values = np.asarray(psd, dtype=np.float64)
    if values.ndim < 1 or not np.all(np.isfinite(values)) or np.any(values < 0.0):
        raise ValueError("psd must contain finite, non-negative values.")
    if not np.isfinite(floor_db) or floor_db >= 0.0:
        raise ValueError("floor_db must be finite and negative.")
    peak = float(np.max(values)) if reference_peak is None else float(reference_peak)
    if not np.isfinite(peak) or peak <= 0.0:
        raise ValueError("reference_peak must be finite and positive.")
    floor_power = peak * 10.0 ** (floor_db / 10.0)
    return np.asarray(10.0 * np.log10(np.maximum(values, floor_power) / peak), dtype=np.float64)


def frequency_response_db(
    sequence: NDArray[Any],
    *,
    nfft: int = 4096,
    floor_db: float = -90.0,
) -> tuple[FloatArray, FloatArray]:
    """Return the fftshifted, peak-normalized DTFT magnitude in decibels."""
    values = np.asarray(sequence, dtype=np.float64)
    if values.ndim != 1 or values.size < 2 or not np.all(np.isfinite(values)):
        raise ValueError("sequence must be a finite one-dimensional array.")
    if isinstance(nfft, bool) or not isinstance(nfft, int) or nfft < values.size:
        raise ValueError("nfft must be an integer not smaller than sequence length.")
    if not np.isfinite(floor_db) or floor_db >= 0.0:
        raise ValueError("floor_db must be finite and negative.")
    spectrum = np.fft.fftshift(np.fft.fft(values, n=nfft))
    magnitude = np.abs(spectrum)
    peak = max(float(np.max(magnitude)), np.finfo(np.float64).tiny)
    response_db = 20.0 * np.log10(np.maximum(magnitude / peak, 10.0 ** (floor_db / 20.0)))
    frequencies = np.fft.fftshift(np.fft.fftfreq(nfft))
    return np.asarray(frequencies, dtype=np.float64), np.asarray(response_db, dtype=np.float64)



def load_source_contour(
    svg_path: str | Path,
    *,
    sample_count: int = 512,
    image_width: float = 1500.0,
    image_height: float = 1024.0,
) -> ContourGeometry:
    """Read and uniformly resample the repository's source-derived closed SVG.

    The parser intentionally supports the source asset's simple absolute M/L/Z
    path grammar. It rejects open paths and never invents or closes an open
    boundary. The SVG's own closing command is the evidence of closure.
    """
    path = Path(svg_path)
    if not path.is_file():
        raise FileNotFoundError(f"Source contour SVG does not exist: {path}")
    if isinstance(sample_count, bool) or not isinstance(sample_count, int) or sample_count < 16:
        raise ValueError("sample_count must be an integer greater than or equal to 16.")
    if not np.isfinite(image_width) or image_width <= 0.0:
        raise ValueError("image_width must be finite and positive.")
    if not np.isfinite(image_height) or image_height <= 0.0:
        raise ValueError("image_height must be finite and positive.")

    import xml.etree.ElementTree as ET

    root = ET.parse(path).getroot()
    view_box = [float(value) for value in root.attrib.get("viewBox", "").split()]
    if len(view_box) != 4 or not np.allclose(view_box[:2], [0.0, 0.0]):
        raise ValueError("SVG must declare a viewBox beginning at (0, 0).")
    if not np.isclose(view_box[2], image_width) or not np.isclose(view_box[3], image_height):
        raise ValueError("SVG viewBox does not match the declared image dimensions.")

    path_element = next(
        (element for element in root.iter() if element.tag.rsplit("}", 1)[-1] == "path"),
        None,
    )
    if path_element is None or "d" not in path_element.attrib:
        raise ValueError("SVG must contain a path with a d attribute.")
    number_pattern = r"[MLZ]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?"
    tokens = re.findall(number_pattern, path_element.attrib["d"])
    vertices: list[tuple[float, float]] = []
    cursor = 0
    command = ""
    is_closed = False
    while cursor < len(tokens):
        token = tokens[cursor]
        if token in {"M", "L", "Z"}:
            command = token
            cursor += 1
            if command == "Z":
                is_closed = True
                break
            continue
        if command not in {"M", "L"} or cursor + 1 >= len(tokens):
            raise ValueError("Unsupported or malformed SVG path command.")
        vertices.append((float(tokens[cursor]), float(tokens[cursor + 1])))
        cursor += 2
        command = "L"
    if not is_closed or len(vertices) < 4:
        raise ValueError(
            "Source contour must be explicitly closed with Z and have at least 4 vertices."
        )

    raw = np.asarray(vertices, dtype=np.float64)
    closed = np.vstack((raw, raw[0]))
    segment_lengths = np.linalg.norm(np.diff(closed, axis=0), axis=1)
    cumulative = np.concatenate(([0.0], np.cumsum(segment_lengths)))
    perimeter = float(cumulative[-1])
    if perimeter <= 0.0:
        raise ValueError("Source contour has zero perimeter.")
    target = np.linspace(0.0, perimeter, sample_count, endpoint=False)
    sampled = np.column_stack(
        (
            np.interp(target, cumulative, closed[:, 0]),
            np.interp(target, cumulative, closed[:, 1]),
        )
    )
    forward = np.roll(sampled, -1, axis=0) - np.roll(sampled, 1, axis=0)
    tangent_norm = np.linalg.norm(forward, axis=1)
    tangent = forward[0] / tangent_norm[0]
    normal = np.array([-tangent[1], tangent[0]], dtype=np.float64)
    signed_area = 0.5 * float(
        np.sum(closed[:-1, 0] * closed[1:, 1] - closed[1:, 0] * closed[:-1, 1])
    )
    normalized = np.column_stack((sampled[:, 0] / image_width, sampled[:, 1] / image_height))
    return ContourGeometry(
        points=np.asarray(normalized, dtype=np.float64),
        perimeter_px=perimeter,
        signed_area_px2=signed_area,
        first_tangent=np.asarray(tangent, dtype=np.float64),
        first_normal=np.asarray(normal, dtype=np.float64),
    )
