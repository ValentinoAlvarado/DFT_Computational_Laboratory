"""Scientific complex-domain sampling, CUDA coloring and quasi-Monte Carlo tools.

PyTorch computes domain coloring and unwrapped phase gradients on the selected
device. Matplotlib supplies a small color lookup table. Generic NumPy callbacks,
SciPy complex special functions, Sobol point generation and ContourPy isoline
extraction remain explicit CPU boundaries. Manim receives NumPy arrays, RGBA
samples and geometric coordinates at its renderer interface.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import matplotlib
import numpy as np
from numpy.typing import NDArray
from scipy.stats import qmc

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy
from dft_studio.mathematics.complex_domain import ComplexPlaneGrid

ComplexArray = NDArray[np.complex128]
FloatArray = NDArray[np.float64]
RGBAArray = NDArray[np.float32]


@dataclass(frozen=True, slots=True)
class ComplexField:
    """A sampled complex function and its validity mask on a rectangular grid."""

    grid: ComplexPlaneGrid
    values: ComplexArray
    valid: NDArray[np.bool_]

    def __post_init__(self) -> None:
        expected = (self.grid.rows, self.grid.columns)
        if self.values.shape != expected or self.valid.shape != expected:
            raise ValueError(f"Field arrays must have shape {expected}.")
        if self.valid.dtype != np.bool_:
            raise ValueError("Field validity mask must be boolean.")

    @property
    def magnitude(self) -> FloatArray:
        return np.abs(self.values).astype(np.float64, copy=False)

    @property
    def phase(self) -> FloatArray:
        return np.angle(self.values).astype(np.float64, copy=False)


@dataclass(frozen=True, slots=True)
class ComplexIntegralEstimate:
    """Replicated scrambled-Sobol estimate of a complex area integral."""

    estimate: complex
    standard_error_real: float
    standard_error_imag: float
    samples_per_replicate: int
    replicates: int
    domain_area: float

    @property
    def standard_error_magnitude(self) -> float:
        return float(np.hypot(self.standard_error_real, self.standard_error_imag))


def sample_complex_field(
    function: Callable[[ComplexArray], ComplexArray],
    grid: ComplexPlaneGrid,
) -> ComplexField:
    """Evaluate a vectorized complex function over a regular complex-plane grid.

    Singular/non-finite samples are retained as complex NaNs and marked false
    in the validity mask. The function must accept a NumPy complex array.
    """
    z = grid.coordinates()
    with np.errstate(all="ignore"):
        evaluated = np.asarray(function(z), dtype=np.complex128)
    if evaluated.shape == ():
        evaluated = np.full(z.shape, evaluated, dtype=np.complex128)
    if evaluated.shape != z.shape:
        raise ValueError(f"Complex function returned shape {evaluated.shape}; expected {z.shape}.")
    valid = np.isfinite(evaluated.real) & np.isfinite(evaluated.imag)
    values = np.where(valid, evaluated, np.nan + 1j * np.nan).astype(np.complex128, copy=False)
    return ComplexField(grid=grid, values=values, valid=valid)


def complex_special_function(
    name: str,
    z: ComplexArray,
    *,
    order: float = 0.0,
) -> ComplexArray:
    """Evaluate a vetted SciPy complex special function without dynamic eval."""
    from scipy import special

    if not np.isfinite(float(order)):
        raise ValueError("Special-function order must be finite.")
    values = np.asarray(z, dtype=np.complex128)
    functions = {
        "airy_ai": lambda x: special.airy(x)[0],
        "erf": special.erf,
        "gamma": special.gamma,
        "hankel1": lambda x: special.hankel1(order, x),
        "jv": lambda x: special.jv(order, x),
        "wofz": special.wofz,
    }
    try:
        function = functions[name]
    except KeyError as exc:
        raise ValueError(
            f"Unsupported complex special function {name!r}; choose one of {tuple(functions)}."
        ) from exc
    with np.errstate(all="ignore"):
        return np.asarray(function(values), dtype=np.complex128)


def _domain_coloring_tensor(
    values,
    *,
    colormap: str = "twilight",
    magnitude_quantiles: tuple[float, float] = (0.02, 0.98),
    contour_bands: int = 0,
):
    """CUDA implementation; returns an RGBA float32 tensor on the active device."""
    torch = get_torch()
    field = torch.as_tensor(values, dtype=torch.complex128, device=get_device())
    if field.ndim != 2:
        raise ValueError("Domain coloring expects a two-dimensional complex field.")
    if not (0.0 <= magnitude_quantiles[0] < magnitude_quantiles[1] <= 1.0):
        raise ValueError("Magnitude quantiles must satisfy 0 <= low < high <= 1.")
    if contour_bands < 0:
        raise ValueError("contour_bands must be non-negative.")

    valid = torch.isfinite(field.real) & torch.isfinite(field.imag)
    raw_phase = torch.angle(field)
    phase = torch.where(
        valid,
        torch.remainder((raw_phase + torch.pi) / (2.0 * torch.pi), 1.0),
        torch.zeros_like(raw_phase),
    )
    raw_log_magnitude = torch.log1p(torch.abs(field))
    log_magnitude = torch.where(
        valid,
        raw_log_magnitude,
        torch.zeros_like(raw_log_magnitude),
    )
    finite_magnitude = log_magnitude[valid]
    if finite_magnitude.numel():
        low = torch.quantile(finite_magnitude, magnitude_quantiles[0])
        high = torch.quantile(finite_magnitude, magnitude_quantiles[1])
    else:
        low = torch.zeros((), dtype=torch.float64, device=field.device)
        high = torch.ones((), dtype=torch.float64, device=field.device)
    span = torch.clamp(high - low, min=torch.finfo(torch.float64).eps)
    brightness = torch.clamp((log_magnitude - low) / span, 0.0, 1.0)
    if contour_bands:
        brightness = torch.floor(brightness * contour_bands) / contour_bands
    brightness = 0.24 + 0.76 * torch.sqrt(brightness)

    try:
        palette = matplotlib.colormaps[colormap]
    except KeyError as exc:
        raise ValueError(f"Unknown Matplotlib colormap: {colormap!r}.") from exc
    # Matplotlib owns the authoritative colormap. Its small lookup table is
    # transferred once; phase indexing and magnitude shading stay on CUDA.
    palette_samples = np.asarray(palette(np.linspace(0.0, 1.0, 4096)), dtype=np.float32)
    palette_tensor = torch.as_tensor(palette_samples, dtype=torch.float32, device=field.device)
    palette_index = torch.round(phase * (palette_tensor.shape[0] - 1)).to(torch.int64)
    rgba = palette_tensor[palette_index]
    rgba = rgba.clone()
    rgba[..., :3] *= brightness.to(torch.float32)[..., None]
    rgba[..., 3] = valid.to(torch.float32)
    rgba[..., :3] = torch.where(valid[..., None], rgba[..., :3], 0.0)
    return rgba


def domain_coloring(
    values: ComplexArray,
    *,
    colormap: str = "twilight",
    magnitude_quantiles: tuple[float, float] = (0.02, 0.98),
    contour_bands: int = 0,
) -> RGBAArray:
    """Map complex phase and magnitude to RGBA, computing on the configured device."""
    rgba = _domain_coloring_tensor(
        values,
        colormap=colormap,
        magnitude_quantiles=magnitude_quantiles,
        contour_bands=contour_bands,
    )
    return np.asarray(to_numpy(rgba), dtype=np.float32)


def _unwrap_tensor(values, dim: int):
    """NumPy-compatible 2π phase unwrapping on the configured accelerator."""
    torch = get_torch()
    differences = torch.diff(values, dim=dim)
    period = 2.0 * torch.pi
    delta = torch.remainder(differences + torch.pi, period) - torch.pi
    delta = torch.where((delta == -torch.pi) & (differences > 0.0), torch.pi, delta)
    correction = torch.where(
        (differences.abs() >= torch.pi) & (delta != 0.0),
        delta - differences,
        torch.zeros_like(differences),
    )
    prefix_shape = list(values.shape)
    prefix_shape[dim] = 1
    prefix = torch.zeros(prefix_shape, dtype=values.dtype, device=values.device)
    accumulated = torch.cumsum(correction, dim=dim)
    return values + torch.cat((prefix, accumulated), dim=dim)


def phase_gradient(field: ComplexField) -> tuple[FloatArray, FloatArray, FloatArray]:
    """Return unwrapped phase gradients using CUDA phase and gradient kernels."""
    torch = get_torch()
    device = get_device()
    values = torch.as_tensor(field.values, dtype=torch.complex128, device=device)
    phase = torch.angle(values)
    phase = _unwrap_tensor(_unwrap_tensor(phase, dim=1), dim=0)
    if not bool(field.valid.all()):
        valid = torch.as_tensor(field.valid, dtype=torch.bool, device=device)
        phase = torch.where(valid, phase, torch.full_like(phase, float("nan")))
    x, y = field.grid.axes()
    dx = float(x[1] - x[0])
    dy = float(y[1] - y[0])
    dphase_dy, dphase_dx = torch.gradient(phase, spacing=(dy, dx), dim=(0, 1), edge_order=1)
    magnitude = torch.hypot(dphase_dx, dphase_dy)
    return (
        np.asarray(to_numpy(dphase_dx), dtype=np.float64),
        np.asarray(to_numpy(dphase_dy), dtype=np.float64),
        np.asarray(to_numpy(magnitude), dtype=np.float64),
    )


def sobol_complex_integral(
    function: Callable[[ComplexArray], ComplexArray],
    *,
    real_bounds: tuple[float, float],
    imag_bounds: tuple[float, float],
    power: int = 12,
    replicates: int = 8,
    seed: int = 20261208,
) -> ComplexIntegralEstimate:
    """Estimate ∫∫f(x+iy) dxdy using replicated scrambled Sobol QMC.

    Independent scrambled replicates provide a practical standard-error
    estimate. Each replicate uses 2**power low-discrepancy points.
    """
    x0, x1 = map(float, real_bounds)
    y0, y1 = map(float, imag_bounds)
    if not (np.isfinite([x0, x1, y0, y1]).all() and x1 > x0 and y1 > y0):
        raise ValueError("Complex integration bounds must be finite and increasing.")
    if isinstance(power, bool) or int(power) != power or not 1 <= int(power) <= 24:
        raise ValueError("power must be an integer in [1, 24].")
    if (
        isinstance(replicates, bool)
        or int(replicates) != replicates
        or not 2 <= int(replicates) <= 128
    ):
        raise ValueError("replicates must be an integer in [2, 128].")
    if isinstance(seed, bool) or int(seed) != seed or int(seed) < 0:
        raise ValueError("seed must be a non-negative integer.")

    count = 2 ** int(power)
    area = (x1 - x0) * (y1 - y0)
    estimates = np.empty(int(replicates), dtype=np.complex128)
    lower = np.array([x0, y0], dtype=np.float64)
    span = np.array([x1 - x0, y1 - y0], dtype=np.float64)

    for replicate in range(int(replicates)):
        sampler = qmc.Sobol(d=2, scramble=True, seed=int(seed) + replicate)
        unit_points = sampler.random_base2(m=int(power))
        points = qmc.scale(unit_points, lower, lower + span)
        z = points[:, 0] + 1j * points[:, 1]
        with np.errstate(all="ignore"):
            samples = np.asarray(function(z), dtype=np.complex128)
        if samples.shape == ():
            samples = np.full(z.shape, samples, dtype=np.complex128)
        if samples.shape != z.shape:
            raise ValueError(f"Integrand returned shape {samples.shape}; expected {z.shape}.")
        if not (np.isfinite(samples.real).all() and np.isfinite(samples.imag).all()):
            raise ValueError("Integrand returned non-finite values inside the domain.")
        estimates[replicate] = area * np.mean(samples)

    mean = complex(np.mean(estimates))
    standard_errors = np.std(
        np.column_stack((estimates.real, estimates.imag)),
        axis=0,
        ddof=1,
    ) / np.sqrt(int(replicates))
    return ComplexIntegralEstimate(
        estimate=mean,
        standard_error_real=float(standard_errors[0]),
        standard_error_imag=float(standard_errors[1]),
        samples_per_replicate=count,
        replicates=int(replicates),
        domain_area=float(area),
    )


def scalar_contour_lines(
    values: NDArray[np.float64],
    x: NDArray[np.float64],
    y: NDArray[np.float64],
    levels: tuple[float, ...] | list[float],
    *,
    valid: NDArray[np.bool_] | None = None,
    minimum_vertices: int = 5,
) -> dict[float, tuple[NDArray[np.float64], ...]]:
    """Extract isolines with ContourPy, the engine used by Matplotlib.

    The field is sampled on a rectilinear complex-plane grid:
    values[j, i] corresponds to x[i] + 1j*y[j]. Returned curves contain
    (Re(z), Im(z)) columns.
    """
    from contourpy import contour_generator

    field = np.asarray(values, dtype=np.float64)
    x_values = np.asarray(x, dtype=np.float64)
    y_values = np.asarray(y, dtype=np.float64)
    level_values = np.asarray(levels, dtype=np.float64)

    if field.ndim != 2 or field.shape != (y_values.size, x_values.size):
        raise ValueError("Scalar field shape must be (len(y), len(x)).")
    if x_values.ndim != 1 or y_values.ndim != 1:
        raise ValueError("Contour axes must be one-dimensional.")
    if x_values.size < 2 or y_values.size < 2:
        raise ValueError("Contour axes require at least two coordinates each.")
    if not np.isfinite(x_values).all() or not np.isfinite(y_values).all():
        raise ValueError("Contour axes must be finite.")
    if not np.all(np.diff(x_values) > 0.0) or not np.all(np.diff(y_values) > 0.0):
        raise ValueError("Contour axes must be strictly increasing.")
    if level_values.ndim != 1 or not np.isfinite(level_values).all():
        raise ValueError("Contour levels must be a finite one-dimensional array.")
    if isinstance(minimum_vertices, bool) or int(minimum_vertices) != minimum_vertices:
        raise ValueError("minimum_vertices must be an integer.")
    if minimum_vertices < 2:
        raise ValueError("minimum_vertices must be at least two.")

    mask = np.zeros(field.shape, dtype=bool)
    if valid is not None:
        mask = ~np.asarray(valid, dtype=bool)
        if mask.shape != field.shape:
            raise ValueError("Contour validity mask must match the scalar field.")
    mask |= ~np.isfinite(field)
    masked_field = np.ma.array(field, mask=mask, copy=False)
    generator = contour_generator(
        x=x_values,
        y=y_values,
        z=masked_field,
        name="serial",
        corner_mask=False,
    )

    result: dict[float, tuple[NDArray[np.float64], ...]] = {}
    for level in np.unique(level_values):
        lines = generator.lines(float(level))
        retained = tuple(
            np.asarray(line, dtype=np.float64)
            for line in lines
            if line.ndim == 2
            and line.shape[0] >= int(minimum_vertices)
            and line.shape[1] == 2
            and np.isfinite(line).all()
        )
        result[float(level)] = retained
    return result
