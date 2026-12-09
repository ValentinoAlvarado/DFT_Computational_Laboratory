"""Time-dependent 4D embeddings of complex fields and orthogonal projections.

NumPy/SciPy perform the numerical work; Matplotlib supplies cyclic domain-color
maps. The discrete Fourier transform is computed by NumPy's FFT. Its samples
are evaluated as the Z-transform on a complex annulus q = exp(z).

Each domain sample is embedded in R^4 as
    (Re(z), Im(z), Re(X(q)), Im(X(q)))
and projected with orthonormal 2x4 / 2x4 coordinate-plane operators.
Time evolution uses products of Givens rotations in SO(4).
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import numpy as np
import sympy as sp
from numpy.typing import NDArray
from scipy.special import jv

from dft_studio.mathematics.complex_domain import ComplexPlaneGrid
from dft_studio.mathematics.complex_visualization import domain_coloring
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
    """Return the normalized N-point DFT in NumPy's canonical frequency order."""
    values = np.asarray(samples, dtype=np.complex128)
    if values.ndim != 1 or values.size < 2:
        raise ValueError("DFT input must be a one-dimensional vector of length >= 2.")
    if not (np.isfinite(values.real).all() and np.isfinite(values.imag).all()):
        raise ValueError("DFT input must be finite.")
    return np.asarray(np.fft.fft(values) / values.size, dtype=np.complex128)


def inverse_discrete_fourier_transform(coefficients: ComplexArray) -> ComplexArray:
    """Reconstruct the original sequence from normalized DFT coefficients."""
    values = np.asarray(coefficients, dtype=np.complex128)
    if values.ndim != 1 or values.size < 2:
        raise ValueError("IDFT input must be a one-dimensional vector of length >= 2.")
    if not (np.isfinite(values.real).all() and np.isfinite(values.imag).all()):
        raise ValueError("IDFT input must be finite.")
    return np.asarray(np.fft.ifft(values * values.size), dtype=np.complex128)


def z_transform(samples: ComplexArray, q: ComplexArray) -> ComplexArray:
    """Evaluate X(q)=sum_n x[n] q**(-n) by vectorized Horner evaluation."""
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
    inverse_q = 1.0 / points
    result = np.zeros(points.shape, dtype=np.complex128)
    for coefficient in values[::-1]:
        result = result * inverse_q + coefficient
    return result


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
            jv(order, eccentricity)
            * np.exp(1j * (order + 1) * mean_anomaly)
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


def givens_rotation4(progress: float) -> NDArray[np.float64]:
    """Construct a smooth proper orthogonal rotation in SO(4) from six Givens planes."""
    if not 0.0 <= progress <= 1.0:
        raise ValueError("progress must lie in [0, 1].")
    t = float(progress)
    matrix = np.eye(4, dtype=np.float64)
    planes = (
        (0, 1, 2.0 * np.pi * t),
        (0, 2, np.pi * t),
        (0, 3, 0.75 * np.pi * t),
        (1, 2, 1.5 * np.pi * t),
        (1, 3, 0.5 * np.pi * t),
        (2, 3, 1.25 * np.pi * t),
    )
    for first, second, angle in planes:
        cosine = np.cos(angle)
        sine = np.sin(angle)
        rotation = np.eye(4, dtype=np.float64)
        rotation[first, first] = cosine
        rotation[second, second] = cosine
        rotation[first, second] = -sine
        rotation[second, first] = sine
        matrix = rotation @ matrix
    return matrix


def orthogonal_projection_matrices(
    progress: float,
) -> dict[str, NDArray[np.float64]]:
    """Return a moving 4D-to-2D projection and fixed orthogonal coordinate planes."""
    rotation = givens_rotation4(progress)
    oblique = np.array(
        [
            [1.0, 0.0, 1.0, 0.0],
            [0.0, 1.0, 0.0, 1.0],
        ],
        dtype=np.float64,
    ) / np.sqrt(2.0)
    oblique = oblique @ rotation
    return {
        "4d": oblique,
        "xy": np.array([[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0]]),
        "re_im": np.array([[0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]),
    }


def julia_escape_texture(
    coordinates: ComplexArray,
    progress: float,
    *,
    iterations: int = 64,
) -> FloatArray:
    """Evaluate a time-varying quadratic Julia escape-time field.

    The Julia parameter moves smoothly on a small circle. Escape time is used
    only as a secondary luminance texture; the hue of the final domain coloring
    remains the argument of the DFT/Z-transform field.
    """
    if not 0.0 <= progress <= 1.0:
        raise ValueError("progress must lie in [0, 1].")
    if isinstance(iterations, bool) or int(iterations) != iterations or iterations < 8:
        raise ValueError("iterations must be an integer of at least 8.")
    points = np.asarray(coordinates, dtype=np.complex128)
    if points.ndim != 2 or not (np.isfinite(points.real).all() and np.isfinite(points.imag).all()):
        raise ValueError("Julia coordinates must be a finite 2D complex array.")

    t = float(progress)
    parameter = -0.74543 + 0.18620j + 0.018 * np.exp(2j * np.pi * t)
    orbit = 0.52 * points.copy()
    escaped_at = np.full(points.shape, int(iterations), dtype=np.float64)
    active = np.ones(points.shape, dtype=bool)

    for index in range(int(iterations)):
        orbit[active] = orbit[active] ** 2 + parameter
        newly_escaped = active & (np.abs(orbit) > 2.0)
        escaped_at[newly_escaped] = index + 1
        active &= ~newly_escaped
        if not active.any():
            break

    escaped = escaped_at < int(iterations)
    smooth_count = escaped_at.copy()
    magnitudes = np.abs(orbit[escaped])
    smooth_count[escaped] -= np.log2(np.maximum(np.log(magnitudes), 1e-12))
    texture = np.clip(smooth_count / int(iterations), 0.0, 1.0)
    return np.asarray(texture, dtype=np.float64)


def complex_projection_frame(
    family: str,
    grid: ComplexPlaneGrid,
    progress: float,
    *,
    contour_samples: ComplexArray | None = None,
) -> ComplexProjectionFrame:
    """Calculate a time-warped DFT/Z field, fractal texture and orthogonal embeddings."""
    if not np.isfinite(float(progress)) or not 0.0 <= float(progress) <= 1.0:
        raise ValueError("progress must be finite and in [0, 1].")
    temporal_law = temporal_law_for_family(family)
    effective_time = temporal_coordinate(float(progress), temporal_law)
    coordinates = grid.coordinates()
    sequence = _family_signal(
        family,
        effective_time,
        contour_samples=contour_samples,
    )
    dft = discrete_fourier_transform(sequence)
    q = np.exp(coordinates)
    field = z_transform(sequence, q)

    if family == "complex_residues":
        # A common analytic translation moves both simple poles while keeping
        # their exact residues (-1,+1) invariant.
        pole_translation = 0.018 * np.exp(2j * np.pi * effective_time)
        field = _complex_residue_evaluator()(q - pole_translation)

    valid = np.isfinite(field.real) & np.isfinite(field.imag)
    magnitude = np.abs(field[valid])
    robust_scale = float(np.quantile(magnitude, 0.975)) if magnitude.size else 1.0
    robust_scale = max(robust_scale, 1e-12)
    x_scale = max(abs(grid.real_min), abs(grid.real_max), 1e-12)
    y_scale = max(abs(grid.imag_min), abs(grid.imag_max), 1e-12)
    embedding = np.stack(
        (
            coordinates.real / x_scale,
            coordinates.imag / y_scale,
            np.clip(field.real / robust_scale, -1.5, 1.5),
            np.clip(field.imag / robust_scale, -1.5, 1.5),
        ),
        axis=-1,
    ).astype(np.float64, copy=False)
    embedding[~valid] = 0.0

    rotation = givens_rotation4(effective_time)
    matrices = orthogonal_projection_matrices(effective_time)
    flat = embedding.reshape(-1, 4)
    projection3d_matrix = rotation[:3, :]
    projection3d = (flat @ projection3d_matrix.T).reshape(*coordinates.shape, 3)
    projections = {
        name: (flat @ matrix.T).reshape(*coordinates.shape, 2) for name, matrix in matrices.items()
    }
    rgba = domain_coloring(
        field,
        colormap="twilight_shifted",
        magnitude_quantiles=(0.015, 0.985),
        contour_bands=18,
    )
    fractal_texture = julia_escape_texture(coordinates, effective_time)
    fractal_luminance = 0.72 + 0.28 * np.cos(8.0 * np.pi * fractal_texture) ** 2
    rgba[..., :3] *= fractal_luminance[..., None].astype(np.float32)
    rgba[~valid, 3] = 0.0
    return ComplexProjectionFrame(
        family=family,
        progress=float(progress),
        effective_time=effective_time,
        temporal_law=temporal_law,
        coordinates=coordinates,
        signal=sequence,
        dft_coefficients=dft,
        field=field,
        embedding4d=embedding,
        rotation4d=rotation,
        projection3d=projection3d,
        projections=projections,
        rgba=rgba,
        fractal_texture=fractal_texture,
        valid=valid,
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
