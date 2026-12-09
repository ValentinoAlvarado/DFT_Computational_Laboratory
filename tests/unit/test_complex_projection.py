from __future__ import annotations

import numpy as np
import pytest

from dft_studio.mathematics.complex_domain import ComplexPlaneGrid
from dft_studio.mathematics.complex_projection import (
    complex_projection_frame,
    discrete_fourier_transform,
    givens_rotation4,
    inverse_discrete_fourier_transform,
    orthogonal_projection_matrices,
    validate_complex_projection,
    validate_projection_suite,
    z_transform,
)


def _grid() -> ComplexPlaneGrid:
    return ComplexPlaneGrid(-0.8, 0.8, -np.pi, np.pi, columns=29, rows=19)


def test_dft_and_inverse_dft_are_numerically_consistent() -> None:
    samples = np.exp(1j * np.linspace(0, 3.0 * np.pi, 64)) + 0.3j
    coefficients = discrete_fourier_transform(samples)
    reconstructed = inverse_discrete_fourier_transform(coefficients)
    np.testing.assert_allclose(reconstructed, samples, atol=2e-13, rtol=2e-13)


def test_z_transform_matches_numpy_dft_on_unit_circle_roots() -> None:
    samples = np.asarray([1.0, 0.2j, -0.4, 0.7 - 0.1j, 0.3j], dtype=np.complex128)
    roots = np.exp(2j * np.pi * np.arange(samples.size) / samples.size)
    transformed = z_transform(samples, roots)
    np.testing.assert_allclose(transformed, np.fft.fft(samples), atol=2e-12, rtol=2e-12)


def test_givens_rotation_remains_in_special_orthogonal_group() -> None:
    for progress in np.linspace(0.0, 1.0, 9):
        rotation = givens_rotation4(float(progress))
        np.testing.assert_allclose(rotation @ rotation.T, np.eye(4), atol=2e-13)
        assert np.linalg.det(rotation) == pytest.approx(1.0, abs=2e-13)


def test_projection_operators_are_row_orthonormal() -> None:
    for progress in (0.0, 0.3, 0.7, 1.0):
        for matrix in orthogonal_projection_matrices(progress).values():
            np.testing.assert_allclose(matrix @ matrix.T, np.eye(2), atol=2e-13)


def test_projection_frame_is_four_dimensional_and_time_dependent() -> None:
    first = complex_projection_frame("fourier_series", _grid(), 0.0)
    second = complex_projection_frame("fourier_series", _grid(), 0.7)
    assert first.embedding4d.shape == (19, 29, 4)
    assert set(first.projections) == {"4d", "xy", "re_im"}
    assert not np.allclose(first.field, second.field)
    assert not np.allclose(first.rotation4d, second.rotation4d)
    assert first.rgba.shape == (19, 29, 4)
    assert first.rgba.dtype == np.float32


@pytest.mark.parametrize(
    "family",
    [
        "thermal_diffusion",
        "eigenmodes",
        "fourier_series",
        "gibbs_convergence",
        "functional_spaces",
        "orthogonal_projection",
        "bessel_parseval",
        "complex_phasors",
        "epicycle_reconstruction",
        "complex_residues",
        "dtft_dft_roots",
        "fourier_matrix",
        "fft_butterflies",
        "spectral_leakage_windows",
        "convolution_dpss",
        "dirac_sampling_comb",
        "nyquist_aliasing",
        "laplace_z_mapping",
        "roc_bibo",
        "bode_fir_iir",
        "moving_average_notches",
        "nautilus_contour",
        "naval_microgrid",
        "tokamak_mse",
        "quaternion_bearings",
        "pmsm_identification",
        "ssvep_bci",
        "one_bit_psd",
        "vehicle_mr_suspension",
        "nlse_tdse",
        "drude_von_neumann",
        "directed_graph_fourier_hilbert",
        "gabor_heisenberg_uncertainty",
        "epistemic_gap_inventory",
    ],
)
def test_each_declared_family_produces_a_valid_complex_4d_projection(family: str) -> None:
    frame = complex_projection_frame(family, _grid(), 0.37)
    report = validate_complex_projection(frame)
    assert report["status"] == "PASS", report
    assert report["dimension"] == 4
    assert report["checks"]["rotation_orthogonal"]
    assert report["checks"]["projections_row_orthonormal"]
    assert report["checks"]["dft_inverse_consistent"]
    assert report["checks"]["z_transform_equals_dft_on_unit_circle"]


def test_z_transform_rejects_zero_and_non_finite_points() -> None:
    samples = np.asarray([1.0, 2.0, 3.0], dtype=np.complex128)
    with pytest.raises(ValueError, match="cannot be zero"):
        z_transform(samples, np.asarray([0.0 + 0.0j]))
    with pytest.raises(ValueError, match="must be finite"):
        z_transform(samples, np.asarray([complex(np.nan, 0.0)]))


def test_all_screenplay_shots_pass_numerical_projection_preflight() -> None:
    shots = [
        {"shot_id": "3.1", "visual_family": "complex_phasors"},
        {"shot_id": "6.1", "visual_family": "dtft_dft_roots"},
        {"shot_id": "8.1", "visual_family": "laplace_z_mapping"},
    ]
    report = validate_projection_suite(shots, progress_values=(0.0, 0.5, 1.0))
    assert report["status"] == "PASS", report
    assert report["shots_checked"] == 3
    assert report["evaluations"] == 9
