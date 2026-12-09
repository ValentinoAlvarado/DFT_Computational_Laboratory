"""GPU-accelerated causal discrete-time LTI operations using z^-1 coefficients."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy


def moving_average_coefficients(length: int) -> NDArray[np.float64]:
    if isinstance(length, bool) or not isinstance(length, int) or length < 1:
        raise ValueError("length must be a positive integer")
    torch = get_torch()
    values = torch.full((length,), 1.0 / length, dtype=torch.float64, device=get_device())
    return np.asarray(to_numpy(values), dtype=np.float64)


def moving_average_zeros(length: int) -> NDArray[np.complex128]:
    """Return the nontrivial unit-circle zeros of a length-N moving average."""
    if isinstance(length, bool) or not isinstance(length, int) or length < 1:
        raise ValueError("length must be a positive integer")
    if length == 1:
        return np.empty(0, dtype=np.complex128)
    torch = get_torch()
    device = get_device()
    indices = torch.arange(1, length, dtype=torch.float64, device=device)
    roots = torch.exp(2j * torch.pi * indices / length)
    return np.asarray(to_numpy(roots), dtype=np.complex128)


def moving_average_cascade_coefficients(lengths: ArrayLike) -> NDArray[np.float64]:
    sizes = np.asarray(lengths)
    if sizes.ndim != 1 or sizes.size == 0:
        raise ValueError("lengths must be a nonempty one-dimensional sequence")
    torch = get_torch()
    device = get_device()
    coefficients = torch.ones(1, dtype=torch.float64, device=device)
    for raw_length in sizes:
        if isinstance(raw_length, (bool, np.bool_)) or not np.isfinite(raw_length):
            raise ValueError("each length must be a finite positive integer")
        length = int(raw_length)
        if length != raw_length or length < 1:
            raise ValueError("each length must be a finite positive integer")
        kernel = torch.full((length,), 1.0 / length, dtype=torch.float64, device=device)
        padded = torch.nn.functional.pad(coefficients.reshape(1, 1, -1), (length - 1, length - 1))
        coefficients = torch.nn.functional.conv1d(
            padded,
            kernel.flip(0).reshape(1, 1, -1),
        ).reshape(-1)
    return np.asarray(to_numpy(coefficients), dtype=np.float64)


def frequency_response(
    numerator: ArrayLike,
    denominator: ArrayLike,
    omega_rad_per_sample: ArrayLike,
) -> NDArray[np.complex128]:
    """Evaluate B(z)/A(z) on z=exp(j*omega), using CUDA complex arithmetic."""
    raw_b = np.asarray(numerator, dtype=np.complex128)
    raw_a = np.asarray(denominator, dtype=np.complex128)
    raw_omega = np.asarray(omega_rad_per_sample, dtype=np.float64)
    if raw_b.ndim != 1 or raw_b.size == 0 or not np.all(np.isfinite(raw_b)):
        raise ValueError("numerator must be a finite nonempty one-dimensional array")
    if raw_a.ndim != 1 or raw_a.size == 0 or not np.all(np.isfinite(raw_a)):
        raise ValueError("denominator must be a finite nonempty one-dimensional array")
    if np.isclose(raw_a[0], 0.0):
        raise ValueError("denominator[0] must be nonzero")
    if not np.all(np.isfinite(raw_omega)):
        raise ValueError("frequencies must be finite")
    torch = get_torch()
    device = get_device()
    b = torch.as_tensor(raw_b, dtype=torch.complex128, device=device)
    a = torch.as_tensor(raw_a, dtype=torch.complex128, device=device)
    omega = torch.as_tensor(raw_omega, dtype=torch.float64, device=device)
    delay = torch.exp(-1j * omega.unsqueeze(-1))
    powers_b = torch.arange(b.numel(), dtype=torch.int64, device=device)
    powers_a = torch.arange(a.numel(), dtype=torch.int64, device=device)
    top = torch.sum(b * delay.pow(powers_b), dim=-1)
    bottom = torch.sum(a * delay.pow(powers_a), dim=-1)
    response = top / bottom
    return np.asarray(to_numpy(response), dtype=np.complex128)


def difference_equation_filter(
    signal: ArrayLike,
    numerator: ArrayLike,
    denominator: ArrayLike,
) -> NDArray[np.complex128]:
    """Apply the causal IIR recurrence with tensor arithmetic on the accelerator.

    The recurrence is sequential by mathematical definition; its arithmetic and
    state vector reside on CUDA rather than being copied back to NumPy each step.
    """
    raw_values = np.asarray(signal, dtype=np.complex128)
    raw_b = np.asarray(numerator, dtype=np.complex128)
    raw_a = np.asarray(denominator, dtype=np.complex128)
    if raw_values.ndim != 1 or not np.all(np.isfinite(raw_values)):
        raise ValueError("signal must be a finite one-dimensional array")
    if raw_b.ndim != 1 or raw_b.size == 0 or not np.all(np.isfinite(raw_b)):
        raise ValueError("numerator must be a finite nonempty array")
    if raw_a.ndim != 1 or raw_a.size == 0 or not np.all(np.isfinite(raw_a)):
        raise ValueError("denominator must be a finite nonempty array")
    if np.isclose(raw_a[0], 0.0):
        raise ValueError("denominator[0] must be nonzero")
    torch = get_torch()
    device = get_device()
    values = torch.as_tensor(raw_values, dtype=torch.complex128, device=device)
    b = torch.as_tensor(raw_b, dtype=torch.complex128, device=device)
    a = torch.as_tensor(raw_a, dtype=torch.complex128, device=device)
    output = torch.zeros_like(values)
    for n in range(values.numel()):
        feedforward_count = min(n, b.numel() - 1) + 1
        feedback_count = min(n, a.numel() - 1)
        feedforward = torch.sum(
            b[:feedforward_count] * values[n - torch.arange(feedforward_count, device=device)]
        )
        if feedback_count:
            feedback = torch.sum(
                a[1 : feedback_count + 1]
                * output[n - torch.arange(1, feedback_count + 1, device=device)]
            )
        else:
            feedback = torch.zeros((), dtype=torch.complex128, device=device)
        output[n] = (feedforward - feedback) / a[0]
    return np.asarray(to_numpy(output), dtype=np.complex128)
