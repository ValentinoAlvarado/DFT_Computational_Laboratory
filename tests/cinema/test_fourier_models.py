import numpy as np

from dft_studio.mathematics.fourier import ConjugateFourierPair, FiniteFourierSeries


def test_conjugate_pair_reconstructs_real_trigonometric_harmonic() -> None:
    pair = ConjugateFourierPair.from_real_coefficients(
        harmonic=2,
        omega0_rad_s=3.0,
        cosine_coefficient=2.0,
        sine_coefficient=-1.5,
    )
    time = np.linspace(0.0, 2.0, 500)

    snapshot = pair.evaluate(time)
    expected = 2.0*np.cos(6.0*time) - 1.5*np.sin(6.0*time)

    assert np.max(np.abs(snapshot.imaginary_residual)) < 1e-12
    assert np.allclose(snapshot.resultant.real, expected, atol=1e-12)


def test_finite_fourier_series_matches_sum_of_harmonics() -> None:
    pair1 = ConjugateFourierPair.from_real_coefficients(1, 2.0, 1.0, 0.5)
    pair3 = ConjugateFourierPair.from_real_coefficients(3, 2.0, -0.2, 0.75)
    series = FiniteFourierSeries(0.4, (pair1, pair3))
    time = np.linspace(-1.0, 1.0, 300)

    expected = (
        0.2
        + np.cos(2.0*time)
        + 0.5*np.sin(2.0*time)
        - 0.2*np.cos(6.0*time)
        + 0.75*np.sin(6.0*time)
    )

    assert np.allclose(series.evaluate_real(time), expected, atol=1e-12)


def test_square_wave_partial_contains_only_odd_harmonics() -> None:
    series = FiniteFourierSeries.square_wave_partial(9)

    assert [pair.harmonic for pair in series.pairs] == [1, 3, 5, 7, 9]
    assert np.all(np.isfinite(series.evaluate_real(np.linspace(-np.pi, np.pi, 1000))))
