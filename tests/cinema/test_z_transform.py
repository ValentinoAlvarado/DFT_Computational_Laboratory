import numpy as np
import pytest

from dft_studio.mathematics.z_transform import FiniteZTransform


def test_finite_z_transform_matches_direct_laurent_sum() -> None:
    transform = FiniteZTransform(
        indices=(-1, 0, 1),
        samples=(2.0, 1.0, 2.0),
    )
    z = np.array([1.0 + 0j, 1j, -1.0 + 0j])

    expected = 2.0*z + 1.0 + 2.0/z

    assert np.allclose(transform.evaluate(z), expected)


def test_roc_excludes_origin_when_positive_time_sample_is_nonzero() -> None:
    transform = FiniteZTransform(indices=(0, 1), samples=(1.0, 2.0))

    assert transform.singular_at_zero
    assert not bool(transform.roc_contains(0j))
    assert bool(transform.roc_contains(1 + 0j))
    with pytest.raises(ValueError, match="outside its ROC"):
        transform.evaluate(0j)


def test_finite_z_transform_without_positive_indices_is_finite_at_origin() -> None:
    transform = FiniteZTransform(indices=(-2, -1, 0), samples=(1, 2, 3))

    assert not transform.singular_at_zero
    assert bool(transform.roc_contains(0j))
    assert transform.evaluate(0j) == 3 + 0j
