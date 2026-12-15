from __future__ import annotations

import numpy as np
import pytest

from dft_studio.production.complex_plane_ambience_v4_4 import moving_basis_matrix


@pytest.mark.parametrize("phase", np.linspace(0.0, 8.0 * np.pi, 17))
def test_ambient_basis_is_area_preserving_and_well_conditioned(phase: float) -> None:
    matrix = moving_basis_matrix(float(phase))

    assert matrix.shape == (2, 2)
    assert np.isfinite(matrix).all()
    assert np.linalg.det(matrix) == pytest.approx(1.0, abs=1e-12)
    assert np.linalg.cond(matrix) < 1.2


def test_ambient_basis_moves_smoothly_without_becoming_static() -> None:
    start = moving_basis_matrix(0.0)
    nearby = moving_basis_matrix(0.01)
    later = moving_basis_matrix(2.0 * np.pi)

    assert not np.allclose(start, later)
    assert np.linalg.norm(nearby - start) < 0.01
    assert np.linalg.norm(later - start) < 0.3


def test_ambient_basis_rejects_non_finite_phase() -> None:
    with pytest.raises(ValueError, match="phase must be finite"):
        moving_basis_matrix(float("nan"))
