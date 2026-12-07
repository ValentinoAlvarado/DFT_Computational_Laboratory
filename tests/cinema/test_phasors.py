from __future__ import annotations

import numpy as np
import pytest

from dft_studio.mathematics.phasors import (
    conjugate_phasor_locus,
    conjugate_phasor_vectors,
    phasor_asymmetry,
)


def test_equal_conjugate_phasors_cancel_imaginary_component() -> None:
    angles = np.linspace(0.0, 2.0 * np.pi, 501)
    resultants = np.asarray([
        conjugate_phasor_vectors(float(angle), radius=1.48, asymmetry=0.0)[2]
        for angle in angles
    ])
    assert np.max(np.abs(resultants[:, 1])) < 1e-12
    assert np.allclose(
        resultants[:, 0],
        2.0 * 1.48 * np.cos(angles),
        atol=1e-12,
    )


def test_unequal_conjugate_pair_has_elliptical_locus() -> None:
    radius = 1.48
    asymmetry = 0.42
    angles = np.linspace(0.0, 2.0 * np.pi, 1001)
    points = conjugate_phasor_locus(
        angles,
        radius=radius,
        asymmetry=asymmetry,
    )
    expected_horizontal_axis = radius * (2.0 - asymmetry)
    expected_vertical_axis = radius * asymmetry
    assert np.max(np.abs(points[:, 0])) == pytest.approx(expected_horizontal_axis)
    assert np.max(np.abs(points[:, 1])) == pytest.approx(expected_vertical_axis)
    assert np.ptp(points[:, 1]) > 0.0


def test_yellow_marker_endpoint_is_vector_sum() -> None:
    positive, negative, resultant = conjugate_phasor_vectors(
        np.pi / 3.0,
        radius=1.48,
        asymmetry=0.0,
    )
    assert np.allclose(resultant, positive + negative)
    assert resultant[1] == pytest.approx(0.0, abs=1e-12)


def test_asymmetry_transition_is_monotone_and_bounded() -> None:
    values = np.asarray([
        phasor_asymmetry(progress)
        for progress in np.linspace(0.0, 1.0, 101)
    ])
    assert values[0] == 0.0
    assert values[-1] == pytest.approx(0.42)
    assert np.all(np.diff(values) >= -1e-12)


@pytest.mark.parametrize(
    ("radius", "asymmetry"),
    [(0.0, 0.0), (-1.0, 0.0), (1.0, -0.1), (1.0, 1.0)],
)
def test_invalid_phasor_geometry_is_rejected(radius: float, asymmetry: float) -> None:
    with pytest.raises(ValueError):
        conjugate_phasor_vectors(
            0.0,
            radius=radius,
            asymmetry=asymmetry,
        )
