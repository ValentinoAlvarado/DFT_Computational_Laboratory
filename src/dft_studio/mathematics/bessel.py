"""GPU-accelerated Bessel inequality and finite Fourier projection in L2(-pi, pi)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy


@dataclass(frozen=True, slots=True)
class BesselEnergyMetrics:
    """Energy accounting for a finite orthonormal projection."""

    order: int
    coefficients: NDArray[np.complex128]
    projected_energy: float
    total_energy: float
    residual_energy: float
    bessel_gap: float

    @property
    def projected_fraction(self) -> float:
        return self.projected_energy / self.total_energy


class BesselProjectionModel:
    """Finite synthetic L2 signal represented in an orthonormal Fourier basis."""

    def __init__(self, maximum_mode: int = 24, decay_exponent: float = 1.15) -> None:
        if maximum_mode < 3:
            raise ValueError("maximum_mode must be at least 3.")
        if decay_exponent <= 0:
            raise ValueError("decay_exponent must be positive.")
        self.maximum_mode = maximum_mode
        self.decay_exponent = decay_exponent
        torch = get_torch()
        device = get_device()
        modes = torch.arange(-maximum_mode, maximum_mode + 1, dtype=torch.float64, device=device)
        magnitudes = 1.0 / torch.pow(1.0 + modes.abs(), decay_exponent)
        phases = 0.37 * modes + 0.11 * modes.square()
        raw = torch.complex(magnitudes * torch.cos(phases), magnitudes * torch.sin(phases))
        raw = raw / torch.linalg.vector_norm(raw)
        self.modes = np.asarray(to_numpy(modes), dtype=np.int64)
        self._coefficients = np.asarray(to_numpy(raw), dtype=np.complex128)
        self._total_energy = float(torch.sum(raw.abs().square()).item())

    @property
    def total_energy(self) -> float:
        return self._total_energy

    def coefficient(self, mode: int) -> complex:
        if abs(mode) > self.maximum_mode:
            return 0.0j
        return complex(self._coefficients[mode + self.maximum_mode])

    def basis_function(
        self,
        mode: int,
        t: NDArray[np.float64],
    ) -> NDArray[np.complex128]:
        torch = get_torch()
        time = torch.as_tensor(
            np.asarray(t, dtype=np.float64),
            dtype=torch.float64,
            device=get_device(),
        )
        phase = mode * time
        result = torch.exp(1j * phase) / np.sqrt(2.0 * np.pi)
        return np.asarray(to_numpy(result), dtype=np.complex128)

    def inner_product(
        self,
        f: NDArray[np.complex128],
        g: NDArray[np.complex128],
        t: NDArray[np.float64],
    ) -> complex:
        """Numerical quadrature for <f,g> = integral f * conjugate(g) dt."""
        f_values = np.asarray(f, dtype=np.complex128)
        g_values = np.asarray(g, dtype=np.complex128)
        time = np.asarray(t, dtype=np.float64)
        if (
            f_values.shape != g_values.shape
            or f_values.shape != time.shape
        ):
            raise ValueError("f, g and t must have identical shapes.")
        torch = get_torch()
        device = get_device()
        fv = torch.as_tensor(f_values, dtype=torch.complex128, device=device)
        gv = torch.as_tensor(g_values, dtype=torch.complex128, device=device)
        tv = torch.as_tensor(time, dtype=torch.float64, device=device)
        integral = torch.trapezoid(fv * torch.conj(gv), tv)
        return complex(integral.item())

    def _evaluate_modes(
        self,
        t: NDArray[np.float64],
        selected: NDArray[np.bool_],
    ) -> NDArray[np.complex128]:
        torch = get_torch()
        device = get_device()
        time = torch.as_tensor(t, dtype=torch.float64, device=device).reshape(-1)
        modes = torch.as_tensor(self.modes[selected], dtype=torch.float64, device=device)
        coefficients = torch.as_tensor(
            self._coefficients[selected],
            dtype=torch.complex128,
            device=device,
        )
        basis = torch.exp(1j * modes[:, None] * time[None, :]) / np.sqrt(2.0 * np.pi)
        values = torch.sum(coefficients[:, None] * basis, dim=0)
        return np.asarray(to_numpy(values), dtype=np.complex128).reshape(np.asarray(t).shape)

    def signal(self, t: NDArray[np.float64]) -> NDArray[np.complex128]:
        values = np.asarray(t, dtype=np.float64)
        return self._evaluate_modes(values, np.ones(self.modes.shape, dtype=bool))

    def projection(self, t: NDArray[np.float64], order: int) -> NDArray[np.complex128]:
        if order < 0:
            raise ValueError("order must be non-negative.")
        values = np.asarray(t, dtype=np.float64)
        return self._evaluate_modes(values, np.abs(self.modes) <= order)

    def metrics(self, order: int) -> BesselEnergyMetrics:
        if order < 0:
            raise ValueError("order must be non-negative.")
        selected = np.abs(self.modes) <= order
        coefficients = self._coefficients[selected].copy()
        torch = get_torch()
        tensor = torch.as_tensor(coefficients, dtype=torch.complex128, device=get_device())
        projected = float(torch.sum(tensor.abs().square()).item())
        residual = max(0.0, self._total_energy - projected)
        gap = self._total_energy - projected
        if gap < -1e-12:
            raise ArithmeticError("Bessel inequality violated by the numerical model.")
        return BesselEnergyMetrics(
            order=order,
            coefficients=coefficients,
            projected_energy=projected,
            total_energy=self._total_energy,
            residual_energy=residual,
            bessel_gap=max(0.0, gap),
        )

    def metrics_sequence(self, orders: tuple[int, ...]) -> tuple[BesselEnergyMetrics, ...]:
        if not orders:
            raise ValueError("At least one order is required.")
        if tuple(sorted(set(orders))) != orders:
            raise ValueError("orders must be strictly increasing.")
        return tuple(self.metrics(order) for order in orders)
