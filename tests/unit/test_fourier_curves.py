import numpy as np
import pytest

from dft_studio.visualization.fourier_curves import analyze_periodic_curve


def test_recovers_positive_and_negative_complex_harmonics():
    def curve(t):
        return (
            1.2 * np.exp(2j * np.pi * t)
            + 0.4 * np.exp(-4j * np.pi * t)
            + 0.2 * np.exp(8j * np.pi * t)
        )

    result = analyze_periodic_curve(curve, max_harmonic=4, sample_count=2048)

    assert abs(result.coefficients[1] - 1.2) < 1e-12
    assert abs(result.coefficients[-2] - 0.4) < 1e-12
    assert abs(result.coefficients[4] - 0.2) < 1e-12
    assert abs(result.coefficients[0]) < 1e-12


def test_truncation_error_matches_omitted_orthogonal_harmonic():
    def curve(t):
        return (
            1.0 * np.exp(2j * np.pi * t)
            + 0.25 * np.exp(-8j * np.pi * t)
            + 0.1 * np.exp(12j * np.pi * t)
        )

    result = analyze_periodic_curve(curve, max_harmonic=6, sample_count=2048)

    assert result.truncation_rms(2) == pytest.approx(np.sqrt(0.25**2 + 0.1**2))
    assert result.truncation_rms(6) < 1e-12
    expected_relative = np.sqrt(0.25**2 + 0.1**2) / np.sqrt(1.0**2 + 0.25**2 + 0.1**2)
    assert result.relative_truncation_rms(2) == pytest.approx(expected_relative)


def test_rejects_invalid_sampling_and_curve_shapes():
    with pytest.raises(ValueError, match="sample_count"):
        analyze_periodic_curve(lambda t: t.astype(complex), max_harmonic=8, sample_count=16)

    with pytest.raises(ValueError, match="one complex value"):
        analyze_periodic_curve(lambda t: np.array([1.0 + 0j]), max_harmonic=2)

    with pytest.raises(ValueError, match="non-finite"):
        analyze_periodic_curve(
            lambda t: np.full(t.shape, np.nan + 0j),
            max_harmonic=2,
        )


def test_rejects_invalid_truncation_order():
    result = analyze_periodic_curve(
        lambda t: np.exp(2j * np.pi * t),
        max_harmonic=3,
    )
    with pytest.raises(ValueError, match="order"):
        result.truncation_rms(4)
