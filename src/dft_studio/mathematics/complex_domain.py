"""Reusable GPU-backed models and coordinate grids for the complex plane."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy


@dataclass(frozen=True, slots=True)
class ComplexPlaneGrid:
    """Uniform Cartesian sampling grid for a complex domain."""

    real_min: float
    real_max: float
    imag_min: float
    imag_max: float
    columns: int = 401
    rows: int = 301

    def __post_init__(self) -> None:
        if self.real_max <= self.real_min:
            raise ValueError("real_max must exceed real_min.")
        if self.imag_max <= self.imag_min:
            raise ValueError("imag_max must exceed imag_min.")
        if self.columns < 2 or self.rows < 2:
            raise ValueError("A complex grid requires at least two samples per axis.")

    @staticmethod
    def _snap_exact_zero(axis, lower: float, upper: float) -> None:
        """Set zero exactly when it belongs to the mathematically uniform grid."""
        if lower <= 0.0 <= upper:
            location = (-lower / (upper - lower)) * (axis.numel() - 1)
            index = int(np.rint(location))
            tolerance = 8.0 * np.finfo(np.float64).eps * max(1.0, abs(location))
            if 0 <= index < axis.numel() and abs(location - index) <= tolerance:
                axis[index] = 0.0

    def coordinates(self) -> NDArray[np.complex128]:
        """Return a complex mesh Z=X+iY, generated on the configured accelerator."""
        torch = get_torch()
        device = get_device()
        real = torch.linspace(
            self.real_min,
            self.real_max,
            self.columns,
            dtype=torch.float64,
            device=device,
        )
        imag = torch.linspace(
            self.imag_min,
            self.imag_max,
            self.rows,
            dtype=torch.float64,
            device=device,
        )
        self._snap_exact_zero(real, self.real_min, self.real_max)
        self._snap_exact_zero(imag, self.imag_min, self.imag_max)
        x, y = torch.meshgrid(real, imag, indexing="xy")
        return np.asarray(to_numpy(torch.complex(x, y)), dtype=np.complex128)

    def axes(self) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
        """Return the real and imaginary axes generated on the configured accelerator."""
        torch = get_torch()
        device = get_device()
        real = torch.linspace(
            self.real_min,
            self.real_max,
            self.columns,
            dtype=torch.float64,
            device=device,
        )
        imag = torch.linspace(
            self.imag_min,
            self.imag_max,
            self.rows,
            dtype=torch.float64,
            device=device,
        )
        self._snap_exact_zero(real, self.real_min, self.real_max)
        self._snap_exact_zero(imag, self.imag_min, self.imag_max)
        return (
            np.asarray(to_numpy(real), dtype=np.float64),
            np.asarray(to_numpy(imag), dtype=np.float64),
        )


@dataclass(frozen=True, slots=True)
class ComplexPolynomial:
    """Polynomial p(z)=a_0+a_1 z+...+a_n z^n with ascending coefficients."""

    coefficients_ascending: tuple[complex, ...]

    def __post_init__(self) -> None:
        if not self.coefficients_ascending:
            raise ValueError("At least one polynomial coefficient is required.")
        if not any(complex(value) != 0 for value in self.coefficients_ascending):
            raise ValueError("The zero polynomial has no finite root set.")

    @property
    def degree(self) -> int:
        coefficients = list(self.coefficients_ascending)
        while len(coefficients) > 1 and coefficients[-1] == 0:
            coefficients.pop()
        return len(coefficients) - 1

    def evaluate(
        self,
        z: NDArray[np.complexfloating] | complex,
    ) -> NDArray[np.complex128] | np.complex128:
        raw = np.asarray(z, dtype=np.complex128)
        torch = get_torch()
        values = torch.as_tensor(raw, dtype=torch.complex128, device=get_device())
        coefficients = torch.as_tensor(
            self.coefficients_ascending, dtype=torch.complex128, device=values.device
        )
        result = torch.zeros_like(values)
        for coefficient in reversed(coefficients):
            result = result * values + coefficient
        host = np.asarray(to_numpy(result), dtype=np.complex128)
        return np.complex128(host.item()) if raw.ndim == 0 else host

    def roots(self) -> NDArray[np.complex128]:
        """Return polynomial roots as companion-matrix eigenvalues on the accelerator."""
        coefficients = np.asarray(self.coefficients_ascending, dtype=np.complex128)
        while coefficients.size > 1 and coefficients[-1] == 0:
            coefficients = coefficients[:-1]
        degree = coefficients.size - 1
        if degree <= 0:
            return np.empty(0, dtype=np.complex128)
        torch = get_torch()
        device = get_device()
        values = torch.as_tensor(coefficients, dtype=torch.complex128, device=device)
        companion = torch.zeros((degree, degree), dtype=torch.complex128, device=device)
        if degree > 1:
            companion[1:, :-1] = torch.eye(degree - 1, dtype=torch.complex128, device=device)
        companion[:, -1] = -values[:-1] / values[-1]
        roots = torch.linalg.eigvals(companion)
        return np.asarray(to_numpy(roots), dtype=np.complex128)
