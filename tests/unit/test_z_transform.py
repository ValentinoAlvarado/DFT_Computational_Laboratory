import numpy as np
import pytest

from dft_studio.signals.z_transform.finite import finite_sequence_z_transform
from dft_studio.signals.z_transform.lti import (
    difference_equation_filter,
    frequency_response,
    moving_average_cascade_coefficients,
    moving_average_coefficients,
    moving_average_zeros,
)


def test_finite_sequence_z_transform() -> None:
    assert np.isclose(finite_sequence_z_transform([1, 2], 2), 2.0)


def test_moving_average_dc_gain_and_zeros() -> None:
    coefficients = moving_average_coefficients(4)
    assert np.isclose(np.sum(coefficients), 1.0)
    zeros = moving_average_zeros(4)
    np.testing.assert_allclose(np.abs(zeros), 1.0)
    assert zeros.size == 3


def test_cascade_coefficients_sum_to_unity() -> None:
    assert np.isclose(np.sum(moving_average_cascade_coefficients((4, 3))), 1.0)


def test_difference_equation_impulse_matches_fir() -> None:
    actual = difference_equation_filter([1, 0, 0, 0], [0.5, 0.5], [1.0])
    np.testing.assert_allclose(actual, [0.5, 0.5, 0, 0])


def test_frequency_response_dc_gain() -> None:
    response = frequency_response([0.5, 0.5], [1.0], [0.0])
    assert np.isclose(response[0], 1.0)


def test_reject_z_zero_for_finite_laurent_sum() -> None:
    with pytest.raises(ValueError):
        finite_sequence_z_transform([1, 2], 0)
