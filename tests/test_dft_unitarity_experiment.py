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
        np.linalg.norm(
            result.samples - partial_idft_reconstruction(result, modes)
        )
        for modes in range(1, 9)
    ]
    assert all(
        later <= earlier + 1e-12
        for earlier, later in zip(errors, errors[1:], strict=False)
    )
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
