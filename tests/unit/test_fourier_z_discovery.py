from __future__ import annotations

import numpy as np

from dft_studio.cinema.fourier_z_discovery import (
    build_dpss_model,
    build_graph_fourier_model,
    build_kspace_model,
    build_maf_model,
    build_nautilus_fourier_model,
    build_quaternion_stokes_model,
    build_unitary_dft_model,
)


def test_nautilus_fourier_reconstruction_is_finite_and_refines() -> None:
    model = build_nautilus_fourier_model(
        sample_count=256,
        orders=(1, 3, 9, 32, 64),
    )

    assert model.samples.shape == (256,)
    assert model.coefficients.shape == (256,)
    assert np.isfinite(model.total_arclength)
    assert model.total_arclength > 0.0
    assert all(np.isfinite(value) for value in model.rmse.values())
    assert np.all(np.diff(list(model.rmse.values())) <= 1e-10)


def test_unitary_dft_matrix_is_orthonormal() -> None:
    matrix, residual = build_unitary_dft_model(8)

    assert matrix.shape == (8, 8)
    assert residual < 1e-10


def test_dpss_operator_has_expected_trace() -> None:
    model = build_dpss_model(sample_count=64, half_bandwidth=0.125)

    assert model.eigenvalues.shape == (64,)
    assert np.all(np.diff(model.eigenvalues) <= 1e-12)
    assert np.isclose(model.effective_dimension, 16.0, atol=1e-9)
    assert model.transition_count >= 0


def test_maf_has_unit_dc_gain_and_unit_circle_zeros() -> None:
    coefficients, zeros, response, omega = build_maf_model(
        lengths=(5, 3),
        frequency_count=257,
    )

    assert coefficients.ndim == 1
    assert zeros.size == 6
    assert np.allclose(np.abs(zeros), 1.0, atol=1e-10)
    assert np.isclose(response[0], 1.0, atol=1e-10)
    assert omega.shape == response.shape


def test_cycle_closure_has_unit_circle_spectrum() -> None:
    model = build_graph_fourier_model(node_count=12)

    assert model.chain_adjacency.shape == (12, 12)
    assert model.cycle_adjacency.shape == (12, 12)
    assert np.max(np.abs(model.chain_eigenvalues)) < 1e-8
    assert np.allclose(np.abs(model.cycle_eigenvalues), 1.0, atol=1e-8)


def test_kspace_mask_has_a_central_beamstop() -> None:
    model = build_kspace_model(size=64, beamstop_width=9)
    center = 32

    assert model.object_image.shape == (64, 64)
    assert np.count_nonzero(model.object_image) == 9
    assert not model.observed_mask[center, center]
    assert model.observed_mask.shape == model.kspace_magnitude.shape
    assert model.cdi_singular_values.size > 0
    assert np.isfinite(model.cdi_singular_values).all()


def test_stokes_trajectory_respects_the_polarization_bound() -> None:
    stokes, degree = build_quaternion_stokes_model(sample_count=128)

    assert stokes.shape == (128, 3)
    assert degree.shape == (128,)
    assert np.all(degree >= 0.0)
    assert np.all(degree <= 1.0 + 1e-10)
