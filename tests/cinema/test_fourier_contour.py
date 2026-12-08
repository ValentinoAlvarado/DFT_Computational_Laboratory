from __future__ import annotations

import numpy as np
import pytest

from dft_studio.mathematics.fourier_contour import (
    contour_rmse,
    discrete_fourier_spectrum,
    fourier_partial_sum,
    spectral_tail_rmse,
)


def _synthetic_contour(count: int = 512) -> np.ndarray:
    phase = np.arange(count, dtype=np.float64) / count
    return (
        0.7 * np.exp(2j * np.pi * phase)
        + 0.24j * np.exp(-4j * np.pi * phase)
        + 0.11 * np.exp(6j * np.pi * phase)
        + 0.04 * np.exp(-18j * np.pi * phase)
    )


def test_dft_reconstructs_all_samples_when_all_modes_are_included() -> None:
    samples = _synthetic_contour()
    modes, coefficients = discrete_fourier_spectrum(samples)
    reconstruction = fourier_partial_sum(samples, max_harmonic=len(samples) // 2)
    assert np.array_equal(np.sort(modes), np.arange(-len(samples) // 2, len(samples) // 2))
    assert np.allclose(reconstruction, samples, atol=1e-12)
    assert np.all(np.isfinite(coefficients))


def test_rmse_is_independent_and_decreases_for_nested_harmonic_cutoffs() -> None:
    samples = _synthetic_contour()
    cutoffs = (1, 3, 9, 32)
    errors = [
        contour_rmse(samples, fourier_partial_sum(samples, cutoff))
        for cutoff in cutoffs
    ]
    assert all(first >= second - 1e-13 for first, second in zip(errors, errors[1:]))
    assert errors[-1] < errors[0]
    assert errors[0] > 0.0


def test_direct_rmse_matches_parseval_spectral_tail() -> None:
    samples = _synthetic_contour()
    modes, coefficients = discrete_fourier_spectrum(samples)
    for cutoff in (1, 3, 9, 32):
        reconstruction = fourier_partial_sum(samples, cutoff)
        direct = contour_rmse(samples, reconstruction)
        spectral = spectral_tail_rmse(modes, coefficients, cutoff)
        assert direct == pytest.approx(spectral, rel=1e-11, abs=1e-13)


def test_rmse_rejects_mismatched_or_non_finite_contours() -> None:
    with pytest.raises(ValueError, match="same shape"):
        contour_rmse(np.asarray([1j, 2j]), np.asarray([1j, 2j, 3j]))
    with pytest.raises(ValueError, match="finite"):
        contour_rmse(np.asarray([1j, complex(np.nan, 0)]), np.asarray([1j, 2j]))
