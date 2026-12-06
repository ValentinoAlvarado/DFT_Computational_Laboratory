import numpy as np
import pytest

from dft_studio.mathematics.gibbs import GibbsPhenomenon


def test_asymptotic_gibbs_peak_matches_classical_value() -> None:
    model = GibbsPhenomenon()
    assert model.asymptotic_peak_value() == pytest.approx(1.178979744, abs=2e-9)
    assert model.asymptotic_overshoot_fraction() == pytest.approx(0.089489872, abs=1e-9)


def test_finite_gibbs_peaks_approach_the_universal_overshoot() -> None:
    model = GibbsPhenomenon()
    peaks = model.convergence_table((5, 15, 50, 200))
    ratios = np.array([peak.fraction_of_total_jump for peak in peaks])
    target = model.asymptotic_overshoot_fraction()

    assert np.all(np.diff(ratios) < 0)
    assert ratios[-1] == pytest.approx(target, abs=5e-6)
    assert peaks[0].peak_value > peaks[-1].peak_value > model.amplitude


def test_peak_width_contracts_with_inverse_harmonic_order() -> None:
    model = GibbsPhenomenon()
    peaks = model.convergence_table((5, 15, 50, 200))
    scaled_locations = np.array(
        [
            peak.theta_peak_radians * (peak.last_odd_harmonic + 1)
            for peak in peaks
        ]
    )
    assert np.allclose(scaled_locations, np.pi)


def test_gibbs_profile_uses_scaled_local_coordinate() -> None:
    model = GibbsPhenomenon()
    xi = np.unique(np.concatenate((np.linspace(0.0, 5.0, 501), [np.pi])))
    values = model.local_profile(xi, 200)

    assert values.shape == xi.shape
    assert np.all(np.isfinite(values))
    assert values[0] == 0.0
    assert values.max() == pytest.approx(model.first_peak(200).peak_value, abs=1e-10)


def test_even_integer_cutoff_uses_previous_odd_harmonic() -> None:
    model = GibbsPhenomenon()
    assert model.first_peak(50).last_odd_harmonic == 49
    assert model.first_peak(200).last_odd_harmonic == 199
