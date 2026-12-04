"""Numerical evaluation of the Z-transform for finite-support sequences."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray


def finite_sequence_z_transform(
    sequence: ArrayLike,
    z: complex | ArrayLike,
    *,
    start_index: int = 0,
) -> complex | NDArray[np.complex128]:
    """Evaluate sum(x[n] * z**(-n)) for a finite sequence.

    This evaluates a finite Laurent sum only. It does not infer the ROC,
    perform symbolic inversion, or define a bilateral infinite-sequence transform.
    """
    values = np.asarray(sequence, dtype=np.complex128)
    if values.ndim != 1 or values.size == 0 or not np.all(np.isfinite(values)):
        raise ValueError("sequence must be a nonempty finite one-dimensional array")
    if isinstance(start_index, bool) or not isinstance(start_index, int):
        raise ValueError("start_index must be an integer")
    points = np.asarray(z, dtype=np.complex128)
    if not np.all(np.isfinite(points)) or np.any(points == 0):
        raise ValueError("z evaluation points must be finite and nonzero")
    result = np.zeros_like(points, dtype=np.complex128)
    for offset, value in enumerate(values):
        result += value * points ** (-(start_index + offset))
    if points.ndim == 0:
        return complex(result)
    return np.asarray(result, dtype=np.complex128)
