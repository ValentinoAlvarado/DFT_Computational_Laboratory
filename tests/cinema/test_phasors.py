from __future__ import annotations

import numpy as np
import pytest

from dft_studio.mathematics.phasors import (
    complex_phasor_locus,
    complex_phasor_vectors,
    interpolate_phasor_coefficients,
)


def _angle_difference_mod_pi(first: float, second: float) -> float:
    return (first - second + np.pi / 2.0) % np.pi - np.pi / 2.0


def test_conjugate_pair_with_arbitrary_phase_is_real_for_all_theta() -> None:
    magnitude = 1.48
    phase = 0.43
    coefficient = magnitude * np.exp(1j * phase)
    angles = np.linspace(0.0, 2.0 * np.pi, 1001)
    points = complex_phasor_locus(
        angles,
        positive_coefficient=coefficient,
        negative_coefficient=np.conjugate(coefficient),
    )
    expected = 2.0 * magnitude * np.cos(angles + phase)
    assert np.max(np.abs(points[:, 1])) < 1e-12
    assert np.allclose(points[:, 0], expected, atol=1e-12)


def test_positive_and_negative_frequency_vectors_rotate_in_opposite_directions() -> None:
    a = 1.4 * np.exp(0.31j)
    b = 0.9 * np.exp(0.82j)
    step = 0.04
    positive_0, negative_0, _ = complex_phasor_vectors(
        0.7, positive_coefficient=a, negative_coefficient=b
    )
    positive_1, negative_1, _ = complex_phasor_vectors(
        0.7 + step, positive_coefficient=a, negative_coefficient=b
    )
    positive_cross = positive_0[0] * positive_1[1] - positive_0[1] * positive_1[0]
    negative_cross = negative_0[0] * negative_1[1] - negative_0[1] * negative_1[0]
    assert positive_cross > 0.0
    assert negative_cross < 0.0


def test_arbitrary_coefficients_define_the_ellipse_orientation_and_axes() -> None:
    magnitude_a, magnitude_b = 1.6, 0.8
    phase_a, phase_b = 0.4, 1.2
    a = magnitude_a * np.exp(1j * phase_a)
    b = magnitude_b * np.exp(1j * phase_b)
    angles = np.linspace(0.0, 2.0 * np.pi, 6000, endpoint=False)
    points = complex_phasor_locus(
        angles, positive_coefficient=a, negative_coefficient=b
    )[:, :2]
    covariance = points.T @ points / len(points)
    eigenvalues, eigenvectors = np.linalg.eigh(covariance)
    major_vector = eigenvectors[:, int(np.argmax(eigenvalues))]
    observed_orientation = float(np.arctan2(major_vector[1], major_vector[0]))
    expected_orientation = 0.5 * (phase_a + phase_b)
    assert abs(
        _angle_difference_mod_pi(observed_orientation, expected_orientation)
    ) < 1e-12
    assert np.sqrt(eigenvalues[-1] * 2.0) == pytest.approx(
        magnitude_a + magnitude_b, rel=2e-3
    )
    assert np.sqrt(eigenvalues[0] * 2.0) == pytest.approx(
        abs(magnitude_a - magnitude_b), rel=2e-3
    )


def test_resultant_is_exact_sum_and_matches_locus_sample() -> None:
    theta = 1.17
    a = 1.2 * np.exp(0.27j)
    b = 0.83 * np.exp(0.91j)
    positive, negative, resultant = complex_phasor_vectors(
        theta, positive_coefficient=a, negative_coefficient=b
    )
    locus_point = complex_phasor_locus(
        np.asarray([theta, theta + 0.01]),
        positive_coefficient=a,
        negative_coefficient=b,
    )[0]
    assert np.allclose(resultant, positive + negative, atol=1e-12)
    assert np.allclose(resultant, locus_point, atol=1e-12)


def test_smooth_coefficient_transition_is_continuous_and_respects_endpoints() -> None:
    a = 1.48 * np.exp(0.35j)
    start = np.conjugate(a)
    end = 1.02 * np.exp(1.10j)
    progresses = np.linspace(0.0, 1.0, 1001)
    coefficients = [
        interpolate_phasor_coefficients(
            float(progress),
            positive_coefficient=a,
            negative_start=start,
            negative_end=end,
        )
        for progress in progresses
    ]
    negative = np.asarray([item[1] for item in coefficients])
    assert coefficients[0] == pytest.approx((a, start))
    assert coefficients[-1] == pytest.approx((a, end))
    assert np.max(np.abs(np.diff(negative))) < 0.01
    assert np.allclose([item[0] for item in coefficients], a)


@pytest.mark.parametrize(
    ("a", "b"),
    [
        (complex(float("nan"), 0.0), 1.0 + 0.0j),
        (1.0 + 0.0j, complex(0.0, float("inf"))),
    ],
)
def test_non_finite_complex_coefficients_are_rejected(a: complex, b: complex) -> None:
    with pytest.raises(ValueError, match="finite"):
        complex_phasor_vectors(0.0, positive_coefficient=a, negative_coefficient=b)


def test_non_finite_angles_are_rejected() -> None:
    with pytest.raises(ValueError, match="finite"):
        complex_phasor_locus(
            np.asarray([0.0, np.nan]),
            positive_coefficient=1.0,
            negative_coefficient=1.0,
        )
