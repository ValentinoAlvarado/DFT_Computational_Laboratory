"""Scientific complex-domain sampling, coloring and quasi-Monte Carlo tools.

Numerical work is performed by NumPy/SciPy. Matplotlib is used only as a
colormap registry; no plotting backend, raster text, or figure rendering is
involved. Manim receives arrays, RGBA samples and geometric coordinates.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
from matplotlib import colormaps
from numpy.typing import NDArray
from scipy.stats import qmc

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
        raise ValueError(
            f"Complex function returned shape {evaluated.shape}; expected {z.shape}."
        )
    valid = np.isfinite(evaluated.real) & np.isfinite(evaluated.imag)
    values = np.where(valid, evaluated, np.nan + 1j * np.nan).astype(
        np.complex128, copy=False
    )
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
            f"Unsupported complex special function {name!r}; "
            f"choose one of {tuple(functions)}."
        ) from exc
    with np.errstate(all="ignore"):
        return np.asarray(function(values), dtype=np.complex128)


def domain_coloring(
    values: ComplexArray,
    *,
    colormap: str = "twilight",
    magnitude_quantiles: tuple[float, float] = (0.02, 0.98),
    contour_bands: int = 0,
) -> RGBAArray:
    """Map complex phase to hue and log-magnitude to perceptual brightness.

    The selected Matplotlib colormap supplies hue continuously around the
    phase circle. Magnitude is compressed logarithmically and robustly scaled
    by quantiles, preventing isolated poles from washing out the full field.
    Invalid samples are transparent.
    """
    field = np.asarray(values, dtype=np.complex128)
    if field.ndim != 2:
        raise ValueError("Domain coloring expects a two-dimensional complex field.")
    if not (0.0 <= magnitude_quantiles[0] < magnitude_quantiles[1] <= 1.0):
        raise ValueError("Magnitude quantiles must satisfy 0 <= low < high <= 1.")
    if contour_bands < 0:
        raise ValueError("contour_bands must be non-negative.")

    valid = np.isfinite(field.real) & np.isfinite(field.imag)
    phase = (np.angle(field) + np.pi) / (2.0 * np.pi)
    log_magnitude = np.log1p(np.abs(field))
    if valid.any():
        low, high = np.quantile(log_magnitude[valid], magnitude_quantiles)
    else:
        low, high = 0.0, 1.0
    span = max(float(high - low), np.finfo(np.float64).eps)
    brightness = np.clip((log_magnitude - low) / span, 0.0, 1.0)
    if contour_bands:
        brightness = np.floor(brightness * contour_bands) / contour_bands
    # Keep a readable floor while retaining a smooth magnitude response.
    brightness = 0.24 + 0.76 * np.sqrt(brightness)

    try:
        palette = colormaps[colormap]
    except KeyError as exc:
        raise ValueError(f"Unknown Matplotlib colormap: {colormap!r}.") from exc
    rgba = np.asarray(palette(np.mod(phase, 1.0)), dtype=np.float32)
    rgba[..., :3] *= brightness[..., None]
    rgba[..., 3] = valid.astype(np.float32)
    rgba[~valid, :3] = 0.0
    return rgba


def phase_gradient(field: ComplexField) -> tuple[FloatArray, FloatArray, FloatArray]:
    """Return unwrapped phase gradients (dφ/dx, dφ/dy) and their magnitude."""
    phase = np.angle(field.values)
    phase = np.unwrap(np.unwrap(phase, axis=1), axis=0)
    x, y = field.grid.axes()
    if not field.valid.all():
        phase = np.where(field.valid, phase, np.nan)
    dphase_dy, dphase_dx = np.gradient(phase, y, x, edge_order=1)
    magnitude = np.hypot(dphase_dx, dphase_dy)
    return (
        np.asarray(dphase_dx, dtype=np.float64),
        np.asarray(dphase_dy, dtype=np.float64),
        np.asarray(magnitude, dtype=np.float64),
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
            raise ValueError(
                f"Integrand returned shape {samples.shape}; expected {z.shape}."
            )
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
