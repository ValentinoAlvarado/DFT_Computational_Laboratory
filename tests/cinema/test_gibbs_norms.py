import numpy as np
import pytest

from dft_studio.mathematics.gibbs_norms import GibbsNormComparison


def test_l2_error_decreases_as_cutoff_grows() -> None:
    model = GibbsNormComparison(tail_terms=30_000)
    metrics = model.metrics_table((5, 15, 50, 200))
    errors = [item.l2_error_squared_integral for item in metrics]
    assert errors[0] > errors[1] > errors[2] > errors[3] > 0


def test_linf_error_lower_bound_does_not_vanish() -> None:
    model = GibbsNormComparison(tail_terms=20_000)
    values = [model.linf_error_lower_bound(n) for n in (5, 15, 50, 200)]
    assert values == pytest.approx([1.0, 1.0, 1.0, 1.0])
    gibbs = [model.gibbs_overshoot_lower_bound(n) for n in (5, 15, 50, 200)]
    assert gibbs[0] > gibbs[1] > gibbs[2] > gibbs[3]
    assert gibbs[-1] == pytest.approx(0.17898, abs=1e-4)


def test_partial_sum_slope_at_jump_grows_linearly_with_order() -> None:
    model = GibbsNormComparison(tail_terms=20_000)
    slopes = [model.derivative_at_jump(n) for n in (5, 15, 50, 200)]
    assert slopes[0] < slopes[1] < slopes[2] < slopes[3]
    assert slopes == pytest.approx([12 / np.pi, 32 / np.pi, 100 / np.pi, 400 / np.pi])


def test_square_wave_midpoint_and_error_profile_are_finite() -> None:
    model = GibbsNormComparison(tail_terms=20_000)
    theta = np.linspace(-0.7, 0.7, 501)
    assert model.waveform(0.0) == 0.0
    error = model.error_profile(theta, 50)
    assert error.shape == theta.shape
    assert np.all(np.isfinite(error))
    assert model.squared_error_profile(theta, 50).max() == pytest.approx(error.max()**2)


def test_l2_identity_has_the_expected_amplitude_scaling() -> None:
    unit = GibbsNormComparison(amplitude=1.0, tail_terms=20_000)
    double = GibbsNormComparison(amplitude=2.0, tail_terms=20_000)
    assert double.l2_error_squared_integral(50) == pytest.approx(
        4 * unit.l2_error_squared_integral(50), rel=1e-12
    )


def test_even_cutoff_uses_previous_odd_harmonic() -> None:
    model = GibbsNormComparison(tail_terms=20_000)
    assert model.last_odd_harmonic(50) == 49
    assert model.derivative_at_jump(50) == pytest.approx(model.derivative_at_jump(49))
