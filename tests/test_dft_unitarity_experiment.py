from __future__ import annotations

import numpy as np
import pytest

from dft_studio.experiments.unitary_dft import (
    SCENE_DURATION_SECONDS,
    SHOT_DURATIONS_SECONDS,
    compute_unitary_dft_experiment,
    fractional_bin_dft,
    partial_idft_reconstruction,
    unitary_dft_matrix,
)


@pytest.mark.parametrize("n_points", [8, 64])
def test_unitary_dft_matrix_is_unitary(n_points: int) -> None:
    matrix = unitary_dft_matrix(n_points)
    np.testing.assert_allclose(
        matrix.conj().T @ matrix,
        np.eye(n_points),
        atol=1e-12,
        rtol=1e-12,
    )


@pytest.mark.parametrize("n_points", [8, 64])
def test_unnormalized_fourier_gram_matrix_is_n_times_identity(
    n_points: int,
) -> None:
    result = compute_unitary_dft_experiment(n_points)
    np.testing.assert_allclose(
        result.dft_matrix.conj().T @ result.dft_matrix,
        n_points * np.eye(n_points),
        atol=1e-11,
        rtol=1e-12,
    )


@pytest.mark.parametrize("n_points", [8, 64])
def test_unitary_dft_preserves_complex_inner_products(n_points: int) -> None:
    result = compute_unitary_dft_experiment(n_points)
    sample_index = np.arange(n_points, dtype=np.float64)
    other = np.cos(0.23 * sample_index) + 1j * np.sin(0.37 * sample_index + 0.4)
    temporal_inner_product = np.vdot(other, result.samples)
    spectral_inner_product = np.vdot(
        result.unitary_matrix @ other,
        result.unitary_spectrum,
    )
    assert spectral_inner_product == pytest.approx(
        temporal_inner_product,
        rel=1e-12,
        abs=1e-12,
    )


@pytest.mark.parametrize("n_points", [8, 64])
def test_unnormalized_inverse_uses_one_over_n_factor(n_points: int) -> None:
    result = compute_unitary_dft_experiment(n_points)
    inverse = result.dft_matrix.conj().T / float(n_points)
    np.testing.assert_allclose(
        inverse @ result.dft_matrix,
        np.eye(n_points),
        atol=1e-12,
        rtol=1e-12,
    )


@pytest.mark.parametrize("n_points", [8, 64])
def test_parseval_and_unnormalized_energy_scale(n_points: int) -> None:
    result = compute_unitary_dft_experiment(n_points)
    assert result.energy_ratio_unnormalized == pytest.approx(n_points, rel=1e-12)
    assert result.energy_ratio_unitary == pytest.approx(1.0, rel=1e-12)
    assert result.unitarity_error < 1e-12


@pytest.mark.parametrize("n_points", [8, 64])
def test_unitary_transform_matches_numpy_fft(n_points: int) -> None:
    result = compute_unitary_dft_experiment(n_points)
    np.testing.assert_allclose(
        result.unitary_spectrum,
        np.fft.fft(result.samples, norm="ortho"),
        atol=1e-12,
        rtol=1e-12,
    )


@pytest.mark.parametrize("n_points", [8, 64])
def test_unitary_inverse_reconstructs_original_vector(n_points: int) -> None:
    result = compute_unitary_dft_experiment(n_points)
    np.testing.assert_allclose(result.reconstruction, result.samples, atol=1e-12)
    assert result.reconstruction_error < 1e-12


def test_partial_idft_error_is_nonincreasing_and_finishes_at_zero() -> None:
    result = compute_unitary_dft_experiment(8)
    errors = [
        np.linalg.norm(result.samples - partial_idft_reconstruction(result, modes))
        for modes in range(1, 9)
    ]
    assert all(later <= earlier + 1e-12 for earlier, later in zip(errors, errors[1:], strict=False))
    assert errors[-1] < 1e-12


def test_coherent_bin_concentrates_energy_in_one_coefficient() -> None:
    spectrum = fractional_bin_dft(2.0, 8)
    assert abs(spectrum[2]) == pytest.approx(8.0, abs=1e-12)
    assert np.max(np.abs(np.delete(spectrum, 2))) < 1e-12


def test_off_bin_tone_spreads_energy_across_bins() -> None:
    spectrum = fractional_bin_dft(2.5, 8)
    normalized = np.abs(spectrum) / 8.0
    assert np.count_nonzero(normalized > 1e-3) == 8
    assert np.max(normalized) < 1.0


def test_32_sample_half_bin_tone_has_a_dirichlet_leakage_pattern() -> None:
    n_points = 32
    on_bin = fractional_bin_dft(2.0, n_points)
    off_bin = fractional_bin_dft(2.5, n_points)
    on_bin_normalized = np.abs(on_bin) / n_points
    off_bin_normalized = np.abs(off_bin) / n_points

    assert on_bin_normalized[2] == pytest.approx(1.0, abs=1e-12)
    assert np.max(np.delete(on_bin_normalized, 2)) < 1e-12
    assert np.count_nonzero(off_bin_normalized > 1e-2) == n_points
    assert np.max(off_bin_normalized) < 1.0


def test_32_sample_half_bin_spectrum_has_dirichlet_sidelobes_in_db() -> None:
    normalized = np.abs(fractional_bin_dft(2.5, 32)) / 32.0
    decibels = 20.0 * np.log10(np.maximum(normalized, 1e-6))

    assert float(np.max(decibels)) > -5.0
    assert float(np.min(decibels)) < -25.0
    assert float(np.ptp(decibels)) > 20.0


@pytest.mark.parametrize("n_points", [0, 1, -8, True])
def test_invalid_transform_lengths_are_rejected(n_points: int) -> None:
    with pytest.raises(ValueError, match="n_points"):
        unitary_dft_matrix(n_points)


def test_invalid_fractional_bin_is_rejected() -> None:
    with pytest.raises(ValueError, match="fractional_bin"):
        fractional_bin_dft(float("nan"), 8)


def test_scene_timeline_matches_the_196_second_allocation() -> None:
    assert SHOT_DURATIONS_SECONDS == (24, 34, 40, 32, 40, 26)
    assert SCENE_DURATION_SECONDS == 196
