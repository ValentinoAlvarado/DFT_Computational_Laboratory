from __future__ import annotations

import numpy as np
import pytest

from dft_studio.mathematics.complex_domain import ComplexPlaneGrid
from dft_studio.mathematics.complex_visualization import (
    complex_special_function,
    domain_coloring,
    phase_gradient,
    sample_complex_field,
    sobol_complex_integral,
    scalar_contour_lines,
)


def test_complex_field_sampling_tracks_singularities() -> None:
    grid = ComplexPlaneGrid(-1, 1, -1, 1, columns=21, rows=17)
    field = sample_complex_field(lambda z: 1 / z, grid)
    assert field.values.shape == (17, 21)
    assert field.valid.shape == (17, 21)
    assert not field.valid[8, 10]
    assert np.isfinite(field.values[field.valid]).all()


def test_domain_coloring_returns_rgba_and_marks_invalid_samples_transparent() -> None:
    values = np.array([[1 + 1j, -1 - 1j], [complex(np.nan, np.nan), 2j]])
    rgba = domain_coloring(values, colormap="twilight", contour_bands=8)
    assert rgba.shape == (2, 2, 4)
    assert rgba.dtype == np.float32
    assert rgba[1, 0, 3] == 0
    assert rgba[0, 0, 3] == 1
    assert np.isfinite(rgba).all()


def test_domain_coloring_rejects_unknown_colormap_and_bad_quantiles() -> None:
    with pytest.raises(ValueError, match="Unknown Matplotlib colormap"):
        domain_coloring(np.ones((3, 3), dtype=np.complex128), colormap="not-a-map")
    with pytest.raises(ValueError, match="quantiles"):
        domain_coloring(np.ones((3, 3), dtype=np.complex128), magnitude_quantiles=(0.9, 0.1))


def test_phase_gradient_is_finite_away_from_origin() -> None:
    grid = ComplexPlaneGrid(0.5, 2.0, -1.0, 1.0, columns=51, rows=41)
    field = sample_complex_field(lambda z: z, grid)
    dx, dy, magnitude = phase_gradient(field)
    assert dx.shape == (41, 51)
    assert dy.shape == (41, 51)
    assert magnitude.shape == (41, 51)
    assert np.isfinite(magnitude).all()
    assert np.all(magnitude >= 0)


@pytest.mark.parametrize("name", ["airy_ai", "erf", "gamma", "hankel1", "jv", "wofz"])
def test_scipy_complex_special_functions_are_vectorized(name: str) -> None:
    z = np.array([0.5 + 0.2j, 1.0 + 0.4j], dtype=np.complex128)
    result = complex_special_function(name, z, order=1.0)
    assert result.shape == z.shape
    assert np.isfinite(result.real).all()
    assert np.isfinite(result.imag).all()


def test_complex_special_function_rejects_unregistered_name() -> None:
    with pytest.raises(ValueError, match="Unsupported complex special function"):
        complex_special_function("eval", np.array([1 + 1j]))


def test_sobol_qmc_integrates_constant_over_complex_rectangle() -> None:
    result = sobol_complex_integral(
        lambda z: np.ones_like(z),
        real_bounds=(-2, 2),
        imag_bounds=(-1, 1),
        power=8,
        replicates=4,
        seed=42,
    )
    assert abs(result.estimate - 8.0) < 1e-12
    assert result.samples_per_replicate == 256
    assert result.replicates == 4
    assert result.domain_area == 8.0
    assert result.standard_error_magnitude < 1e-12


def test_sobol_qmc_integrates_z_over_symmetric_domain() -> None:
    result = sobol_complex_integral(
        lambda z: z,
        real_bounds=(-1, 1),
        imag_bounds=(-1, 1),
        power=10,
        replicates=8,
        seed=7,
    )
    assert abs(result.estimate) < 0.035
    assert np.isfinite(result.standard_error_magnitude)


def test_sobol_qmc_rejects_non_finite_integrand_and_invalid_bounds() -> None:
    with pytest.raises(ValueError, match="non-finite"):
        sobol_complex_integral(
            lambda z: np.full(z.shape, complex(np.nan, np.nan), dtype=np.complex128),
            real_bounds=(0, 1),
            imag_bounds=(0, 1),
            power=4,
            replicates=2,
        )
    with pytest.raises(ValueError, match="bounds"):
        sobol_complex_integral(
            lambda z: z,
            real_bounds=(1, 0),
            imag_bounds=(0, 1),
        )


def test_qmc_rejects_non_integer_controls() -> None:
    def integrand(z: np.ndarray) -> np.ndarray:
        return np.ones_like(z)

    with pytest.raises(ValueError, match="power must be an integer"):
        sobol_complex_integral(
            integrand,
            real_bounds=(0, 1),
            imag_bounds=(0, 1),
            power=4.5,
            replicates=2,
        )
    with pytest.raises(ValueError, match="replicates must be an integer"):
        sobol_complex_integral(
            integrand,
            real_bounds=(0, 1),
            imag_bounds=(0, 1),
            power=4,
            replicates=2.5,
        )
    with pytest.raises(ValueError, match="seed must be a non-negative integer"):
        sobol_complex_integral(
            integrand,
            real_bounds=(0, 1),
            imag_bounds=(0, 1),
            power=4,
            replicates=2,
            seed=2.5,
        )



def test_contourpy_extracts_closed_radial_level_curves() -> None:
    x = np.linspace(-1.0, 1.0, 201)
    y = np.linspace(-1.0, 1.0, 201)
    xx, yy = np.meshgrid(x, y)
    scalar = xx**2 + yy**2
    contours = scalar_contour_lines(scalar, x, y, [0.25], minimum_vertices=20)
    curves = contours[0.25]
    assert len(curves) == 1
    curve = curves[0]
    assert curve.shape[1] == 2
    np.testing.assert_allclose(curve[0], curve[-1], atol=0.011)
    radii = np.linalg.norm(curve, axis=1)
    assert np.mean(np.abs(radii - 0.5)) < 0.006


def test_contours_respect_masks_and_reject_invalid_axes() -> None:
    x = np.linspace(-1.0, 1.0, 41)
    y = np.linspace(-1.0, 1.0, 31)
    xx, yy = np.meshgrid(x, y)
    values = xx**2 + yy**2
    valid = np.ones_like(values, dtype=bool)
    valid[:, :8] = False
    contours = scalar_contour_lines(values, x, y, [0.5], valid=valid)
    assert all(np.isfinite(curve).all() for curve in contours[0.5])
    with pytest.raises(ValueError, match="strictly increasing"):
        scalar_contour_lines(values, x[::-1], y, [0.5])
