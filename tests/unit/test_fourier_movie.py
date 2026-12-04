from __future__ import annotations

import numpy as np
import pytest

from dft_studio.visualization.fourier_movie import (
    COMPLEX_CONTOUR_COEFFICIENTS,
    ERROR_ORDERS,
    REAL_SIGNAL_COEFFICIENTS,
    coefficient_vector,
    complex_contour,
    error_curve,
    hermitian_symmetry_residual,
    parseval_truncation_rmse,
    real_signal,
    smooth_order_rmse,
    truncation_rmse,
)


def test_real_signal_coefficients_have_hermitian_symmetry() -> None:
    assert hermitian_symmetry_residual(REAL_SIGNAL_COEFFICIENTS) < 1e-14


def test_real_signal_has_numerically_zero_imaginary_part() -> None:
    parameters = np.linspace(0.0, 1.0, 2049, endpoint=False)
    samples = real_signal(parameters)
    assert np.max(np.abs(samples.imag)) < 1e-13


def test_complex_contour_is_periodic_and_not_hermitian_symmetric() -> None:
    endpoints = complex_contour(np.asarray([0.0, 1.0]))
    assert abs(endpoints[0] - endpoints[1]) < 1e-12
    assert hermitian_symmetry_residual(COMPLEX_CONTOUR_COEFFICIENTS) > 0.1


@pytest.mark.parametrize("harmonic", [-6, -2, 1, 3, 5, 8])
def test_harmonic_rotation_has_signed_angular_velocity(harmonic: int) -> None:
    t0 = 0.137
    dt = 1e-5
    v0 = coefficient_vector(COMPLEX_CONTOUR_COEFFICIENTS, harmonic, t0)
    v1 = coefficient_vector(COMPLEX_CONTOUR_COEFFICIENTS, harmonic, t0 + dt)
    measured_rate = np.angle(v1 / v0) / dt
    assert measured_rate == pytest.approx(2.0 * np.pi * harmonic, rel=1e-8)


@pytest.mark.parametrize("order", ERROR_ORDERS)
def test_parseval_matches_sampled_truncation_rmse(order: int) -> None:
    measured = truncation_rmse(COMPLEX_CONTOUR_COEFFICIENTS, order)
    predicted = parseval_truncation_rmse(COMPLEX_CONTOUR_COEFFICIENTS, order)
    assert measured == pytest.approx(predicted, abs=1e-12)


def test_truncation_error_is_monotone_and_reaches_zero() -> None:
    _, errors = error_curve(COMPLEX_CONTOUR_COEFFICIENTS)
    assert np.all(np.diff(errors) <= 1e-14)
    assert errors[-1] == 0.0


def test_smooth_order_rmse_decreases_continuously() -> None:
    values = np.asarray(
        [smooth_order_rmse(COMPLEX_CONTOUR_COEFFICIENTS, k) for k in np.linspace(0, 8, 81)]
    )
    assert np.all(np.diff(values) <= 1e-14)
    assert values[-1] == 0.0


def test_invalid_order_is_rejected() -> None:
    with pytest.raises(ValueError):
        parseval_truncation_rmse(COMPLEX_CONTOUR_COEFFICIENTS, -1)
