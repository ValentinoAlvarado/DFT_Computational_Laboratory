import numpy as np
import pytest

from dft_studio.mathematics.dirichlet import DirichletSquareWave


def test_jump_value_is_arithmetic_mean_of_one_sided_limits() -> None:
    model = DirichletSquareWave()
    limits = model.limits_at_zero()
    assert (limits.left, limits.right, limits.midpoint) == (-1.0, 1.0, 0.0)
    assert model.pointwise_limit(0.0) == 0.0


def test_fourier_partial_sum_is_zero_at_symmetric_jump_for_every_order() -> None:
    model = DirichletSquareWave()
    for order in (1, 3, 15, 63, 127):
        assert abs(float(model.partial_sum(0.0, order))) < 1e-14


def test_partial_sums_converge_at_continuity_point() -> None:
    model = DirichletSquareWave()
    theta = np.pi / 2.0
    values = [float(model.partial_sum(theta, n)) for n in (3, 15, 63, 255, 1023)]
    assert values[-1] == pytest.approx(1.0, abs=0.002)
    assert abs(values[-1] - 1.0) < abs(values[0] - 1.0)


def test_total_variation_and_periodicity_are_explicit() -> None:
    model = DirichletSquareWave(amplitude=2.0)
    assert model.variation_over_period(2.0) == 8.0
    theta = np.array([-0.4, 0.3, 1.2])
    assert np.allclose(model.evaluate(theta), model.evaluate(theta + 2*np.pi))


def test_even_cutoff_uses_only_odd_harmonics_below_it() -> None:
    model = DirichletSquareWave()
    theta = np.linspace(-np.pi, np.pi, 257)
    assert np.allclose(model.partial_sum(theta, 8), model.partial_sum(theta, 7))


def test_partial_sum_rejects_non_positive_cutoff() -> None:
    model = DirichletSquareWave()
    with pytest.raises(ValueError, match="positive integer"):
        model.partial_sum(np.linspace(-np.pi, np.pi, 5), 0)
