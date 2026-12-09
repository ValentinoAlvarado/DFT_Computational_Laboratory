"""GPU-accelerated deterministic Fourier data and numerical checks for the cinematic pilot.

The model separates a real-valued periodic signal (Hermitian coefficients) from
a genuinely complex periodic contour (no conjugate-symmetry assumption).
All vector-valued trigonometric evaluation and error reductions run on the
configured PyTorch device; public outputs remain NumPy arrays/scalars.
"""

from __future__ import annotations

from collections.abc import Mapping

import numpy as np
from numpy.typing import NDArray

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy

ComplexArray = NDArray[np.complex128]
FloatArray = NDArray[np.float64]

REAL_SIGNAL_COEFFICIENTS: dict[int, complex] = {
    0: 0.12 + 0.0j,
    1: 0.42 * np.exp(1j * 0.45),
    -1: 0.42 * np.exp(-1j * 0.45),
    2: 0.24 * np.exp(-1j * 0.82),
    -2: 0.24 * np.exp(1j * 0.82),
    3: 0.13 * np.exp(1j * 1.15),
    -3: 0.13 * np.exp(-1j * 1.15),
}

COMPLEX_CONTOUR_COEFFICIENTS: dict[int, complex] = {
    0: 0.10 + 0.05j,
    1: 0.72 + 0.22j,
    -2: 0.34 - 0.18j,
    3: -0.20 + 0.28j,
    5: 0.13 - 0.11j,
    -6: -0.07 + 0.06j,
    8: 0.045 + 0.03j,
}

ERROR_ORDERS = (0, 1, 2, 3, 5, 6, 8)
FUNDAMENTAL_PERIOD = 1.0
FUNDAMENTAL_ANGULAR_FREQUENCY = 2.0 * np.pi


def _coefficient_tensors(coefficients: Mapping[int, complex]):
    if not coefficients:
        raise ValueError("At least one Fourier coefficient is required.")
    harmonics: list[int] = []
    values: list[complex] = []
    for harmonic, raw_coefficient in coefficients.items():
        if isinstance(harmonic, bool) or not isinstance(harmonic, (int, np.integer)):
            raise TypeError("Harmonic indices must be integers.")
        coefficient = complex(raw_coefficient)
        if not np.isfinite(coefficient.real) or not np.isfinite(coefficient.imag):
            raise ValueError(f"Coefficient c_{harmonic} must be finite.")
        harmonics.append(int(harmonic))
        values.append(coefficient)
    torch = get_torch()
    device = get_device()
    return (
        torch.as_tensor(harmonics, dtype=torch.float64, device=device),
        torch.as_tensor(values, dtype=torch.complex128, device=device),
    )


def evaluate_fourier(
    coefficients: Mapping[int, complex],
    parameters: NDArray[np.floating] | list[float] | float,
) -> ComplexArray:
    """Evaluate sum_k c_k exp(j*2*pi*k*t) using a GPU complex matrix product."""
    t = np.asarray(parameters, dtype=np.float64)
    if not np.all(np.isfinite(t)):
        raise ValueError("parameters must be finite.")
    torch = get_torch()
    device = get_device()
    harmonics, values = _coefficient_tensors(coefficients)
    time = torch.as_tensor(t, dtype=torch.float64, device=device)
    phase = torch.exp(
        2j * torch.pi * harmonics.reshape((-1,) + (1,) * t.ndim) * time.unsqueeze(0)
    )
    result = torch.sum(values.reshape((-1,) + (1,) * t.ndim) * phase, dim=0)
    return np.asarray(to_numpy(result), dtype=np.complex128)


def real_signal(parameters: NDArray[np.floating] | list[float] | float) -> ComplexArray:
    """Return the Hermitian-symmetric real-valued periodic demonstration."""
    return evaluate_fourier(REAL_SIGNAL_COEFFICIENTS, parameters)


def complex_contour(parameters: NDArray[np.floating] | list[float] | float) -> ComplexArray:
    """Return a closed complex-valued contour with intentionally asymmetric spectrum."""
    return evaluate_fourier(COMPLEX_CONTOUR_COEFFICIENTS, parameters)


def hermitian_symmetry_residual(coefficients: Mapping[int, complex]) -> float:
    """Return max_k |c[-k]-conjugate(c[k])| on the configured accelerator."""
    if not coefficients:
        raise ValueError("At least one Fourier coefficient is required.")
    keys = tuple(coefficients)
    if any(isinstance(k, bool) or not isinstance(k, (int, np.integer)) for k in keys):
        raise TypeError("Harmonic indices must be integers.")
    torch = get_torch()
    device = get_device()
    values = torch.as_tensor(
        [complex(coefficients[k]) for k in keys], dtype=torch.complex128, device=device
    )
    partners = torch.as_tensor(
        [complex(coefficients.get(-int(k), 0.0j)) for k in keys],
        dtype=torch.complex128,
        device=device,
    )
    return float(torch.max(torch.abs(partners - torch.conj(values))).item())


def truncated_coefficients(
    coefficients: Mapping[int, complex],
    order: int,
) -> dict[int, complex]:
    """Return coefficients satisfying |k| <= order."""
    if isinstance(order, bool) or not isinstance(order, (int, np.integer)):
        raise TypeError("order must be a non-negative integer.")
    if order < 0:
        raise ValueError("order must be a non-negative integer.")
    return {
        int(harmonic): complex(value)
        for harmonic, value in coefficients.items()
        if abs(int(harmonic)) <= int(order)
    }


def truncation_rmse(
    coefficients: Mapping[int, complex],
    order: int,
    *,
    sample_count: int = 8192,
) -> float:
    """Compute finite-model RMS residual using CUDA reductions."""
    if isinstance(sample_count, bool) or not isinstance(sample_count, int):
        raise TypeError("sample_count must be an integer.")
    if sample_count < 32:
        raise ValueError("sample_count must be at least 32.")
    t = np.arange(sample_count, dtype=np.float64) / sample_count
    reference = evaluate_fourier(coefficients, t)
    approximation = evaluate_fourier(truncated_coefficients(coefficients, order), t)
    torch = get_torch()
    device = get_device()
    a = torch.as_tensor(reference, dtype=torch.complex128, device=device)
    b = torch.as_tensor(approximation, dtype=torch.complex128, device=device)
    return float(torch.sqrt(torch.mean(torch.abs(a - b).square())).item())


def parseval_truncation_rmse(coefficients: Mapping[int, complex], order: int) -> float:
    """Predict finite-model truncation RMSE from omitted orthogonal coefficients."""
    if isinstance(order, bool) or not isinstance(order, (int, np.integer)):
        raise TypeError("order must be a non-negative integer.")
    if order < 0:
        raise ValueError("order must be a non-negative integer.")
    torch = get_torch()
    device = get_device()
    omitted = [
        abs(complex(value)) ** 2
        for harmonic, value in coefficients.items()
        if abs(int(harmonic)) > int(order)
    ]
    energy = torch.tensor(omitted, dtype=torch.float64, device=device).sum()
    return float(torch.sqrt(energy).item())


def error_curve(
    coefficients: Mapping[int, complex],
    orders: tuple[int, ...] = ERROR_ORDERS,
) -> tuple[FloatArray, FloatArray]:
    """Return finite-model Parseval RMSE samples indexed by truncation order."""
    x = torch_array(orders, dtype="float64")
    y = torch_array(
        [parseval_truncation_rmse(coefficients, order) for order in orders],
        dtype="float64",
    )
    return (
        np.asarray(to_numpy(x), dtype=np.float64),
        np.asarray(to_numpy(y), dtype=np.float64),
    )


def coefficient_vector(
    coefficients: Mapping[int, complex],
    harmonic: int,
    parameter: float,
) -> complex:
    """Return v_k(t)=c_k exp(j k omega_0 t) using CUDA complex arithmetic."""
    if harmonic not in coefficients:
        raise KeyError(f"Harmonic {harmonic} is not in the coefficient map.")
    if not np.isfinite(parameter):
        raise ValueError("parameter must be finite.")
    torch = get_torch()
    device = get_device()
    angle = torch.tensor(
        harmonic * FUNDAMENTAL_ANGULAR_FREQUENCY * parameter,
        dtype=torch.float64,
        device=device,
    )
    value = complex(coefficients[harmonic]) * torch.exp(1j * angle)
    return complex(value.item())


def smooth_order_weights(
    coefficients: Mapping[int, complex],
    order: float,
) -> dict[int, complex]:
    """Continuously activate each harmonic across a one-order interval on CUDA."""
    if not np.isfinite(order) or order < 0.0:
        raise ValueError("order must be finite and non-negative.")
    torch = get_torch()
    device = get_device()
    keys = list(coefficients)
    values = torch.as_tensor(
        [complex(coefficients[k]) for k in keys], dtype=torch.complex128, device=device
    )
    harmonic = torch.as_tensor(keys, dtype=torch.float64, device=device).abs()
    weights = torch.clamp(order + 1.0 - harmonic, 0.0, 1.0)
    weighted = values * weights
    return {
        int(key): complex(value)
        for key, value in zip(keys, to_numpy(weighted), strict=True)
    }


def smooth_order_rmse(coefficients: Mapping[int, complex], order: float) -> float:
    """Finite-model residual during a smooth harmonic activation transition."""
    weights = smooth_order_weights(coefficients, order)
    torch = get_torch()
    device = get_device()
    residuals = [
        abs(complex(value) - weights[int(harmonic)]) ** 2
        for harmonic, value in coefficients.items()
    ]
    squared_residuals = torch.tensor(
        residuals,
        dtype=torch.float64,
        device=device,
    ).sum()
    return float(torch.sqrt(squared_residuals).item())


def torch_array(values, *, dtype: str):
    """Create a typed tensor on the selected accelerator."""
    torch = get_torch()
    selected_dtype = torch.float64 if dtype == "float64" else torch.complex128
    return torch.as_tensor(values, dtype=selected_dtype, device=get_device())
