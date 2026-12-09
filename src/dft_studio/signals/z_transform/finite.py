"""Numerical evaluation of the Z-transform for finite-support sequences."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy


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
    raw_values = np.asarray(sequence, dtype=np.complex128)
    if raw_values.ndim != 1 or raw_values.size == 0 or not np.all(np.isfinite(raw_values)):
        raise ValueError("sequence must be a nonempty finite one-dimensional array")
    if isinstance(start_index, bool) or not isinstance(start_index, int):
        raise ValueError("start_index must be an integer")
    raw_points = np.asarray(z, dtype=np.complex128)
    if not np.all(np.isfinite(raw_points)) or np.any(raw_points == 0):
        raise ValueError("z evaluation points must be finite and nonzero")

    torch = get_torch()
    device = get_device()
    values = torch.as_tensor(raw_values, dtype=torch.complex128, device=device)
    points = torch.as_tensor(raw_points, dtype=torch.complex128, device=device)
    exponents = torch.arange(
        start_index,
        start_index + values.numel(),
        dtype=torch.float64,
        device=device,
    )
    flat_points = points.reshape(-1)
    powers = torch.exp(-exponents[:, None] * torch.log(flat_points[None, :]))
    result = torch.sum(values[:, None] * powers, dim=0).reshape(points.shape)
    host_result = np.asarray(to_numpy(result), dtype=np.complex128)
    if raw_points.ndim == 0:
        return complex(host_result.item())
    return host_result
