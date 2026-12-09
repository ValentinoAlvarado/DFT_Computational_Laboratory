"""GPU-accelerated Parseval energy accounting for finite complex Fourier series."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy
from dft_studio.mathematics.bessel import BesselProjectionModel


@dataclass(frozen=True, slots=True)
class ParsevalEnergyMetrics:
    """Time/spectral energy balance for a selected symmetric Fourier truncation."""

    order: int
    total_time_energy: float
    projected_time_energy: float
    spectral_energy: float
    residual_energy: float
    closure_error: float
    projection_error: float


class ParsevalEnergyModel:
    """Finite periodic signal whose time/spectral energy identities are evaluated on CUDA."""

    def __init__(
        self,
        maximum_mode: int = 24,
        decay_exponent: float = 1.15,
        sample_count: int = 4096,
    ) -> None:
        if maximum_mode < 1:
            raise ValueError("maximum_mode must be at least 1.")
        if decay_exponent <= 0:
            raise ValueError("decay_exponent must be positive.")
        if sample_count < 4 * maximum_mode + 1:
            raise ValueError("sample_count must exceed twice the highest difference mode.")
        self.maximum_mode = int(maximum_mode)
        self.decay_exponent = float(decay_exponent)
        self.sample_count = int(sample_count)
        source = BesselProjectionModel(maximum_mode, decay_exponent)
        self.modes = source.modes.copy()
        self.coefficients = np.asarray(
            [source.coefficient(int(mode)) / np.sqrt(2.0 * np.pi) for mode in self.modes],
            dtype=np.complex128,
        )
        torch = get_torch()
        device = get_device()
        coeff = torch.as_tensor(self.coefficients, dtype=torch.complex128, device=device)
        self.mode_energy = np.asarray(to_numpy(coeff.abs().square()), dtype=np.float64)
        self.modes.setflags(write=False)
        self.coefficients.setflags(write=False)
        self.mode_energy.setflags(write=False)
        grid = torch.linspace(
            -torch.pi,
            torch.pi,
            self.sample_count + 1,
            dtype=torch.float64,
            device=device,
        )[:-1]
        self._time_grid = np.asarray(to_numpy(grid), dtype=np.float64)
        signal = self._evaluate_tensor(grid, self.modes, coeff)
        self._signal_samples = np.asarray(to_numpy(signal), dtype=np.complex128)
        self._total_time_energy = float(signal.abs().square().mean().item())
        self._total_spectral_energy = float(coeff.abs().square().sum().item())

    @property
    def total_time_energy(self) -> float:
        return self._total_time_energy

    @property
    def total_spectral_energy(self) -> float:
        return self._total_spectral_energy

    @property
    def time_grid(self) -> NDArray[np.float64]:
        return self._time_grid.copy()

    @staticmethod
    def _evaluate_tensor(time, modes, coefficients):
        """Normalize all Fourier-sum operands to the active accelerator."""
        torch = get_torch()
        device = get_device()
        time_tensor = torch.as_tensor(time, dtype=torch.float64, device=device)
        modes_tensor = torch.as_tensor(modes, dtype=torch.float64, device=device)
        coefficients_tensor = torch.as_tensor(
            coefficients,
            dtype=torch.complex128,
            device=device,
        )
        return torch_sum_modes(time_tensor, modes_tensor, coefficients_tensor)

    def signal(self, time: NDArray[np.float64] | float) -> NDArray[np.complex128]:
        raw = np.asarray(time, dtype=np.float64)
        torch = get_torch()
        device = get_device()
        t = torch.as_tensor(raw, dtype=torch.float64, device=device)
        modes = torch.as_tensor(self.modes, dtype=torch.float64, device=device)
        coefficients = torch.as_tensor(
            self.coefficients,
            dtype=torch.complex128,
            device=device,
        )
        result = self._evaluate_tensor(t, modes, coefficients)
        return np.asarray(to_numpy(result), dtype=np.complex128).reshape(raw.shape)

    def partial_sum(self, time: NDArray[np.float64] | float, order: int) -> NDArray[np.complex128]:
        self._validate_order(order)
        raw = np.asarray(time, dtype=np.float64)
        torch = get_torch()
        device = get_device()
        t = torch.as_tensor(raw, dtype=torch.float64, device=device)
        modes = torch.as_tensor(self.modes, dtype=torch.float64, device=device)
        coefficients = torch.as_tensor(self.coefficients, dtype=torch.complex128, device=device)
        selected = modes.abs() <= order
        result = self._evaluate_tensor(t, modes[selected], coefficients[selected])
        return np.asarray(to_numpy(result), dtype=np.complex128).reshape(raw.shape)

    def energy_density(self, time: NDArray[np.float64] | float) -> NDArray[np.float64]:
        torch = get_torch()
        values = torch.as_tensor(
            self.signal(time),
            dtype=torch.complex128,
            device=get_device(),
        )
        return np.asarray(to_numpy(values.abs().square()), dtype=np.float64)

    def spectral_energy_by_mode(self) -> NDArray[np.float64]:
        return self.mode_energy.copy()

    def _validate_order(self, order: int) -> None:
        if not isinstance(order, (int, np.integer)) or order < 0:
            raise ValueError("order must be a non-negative integer.")
        if order > self.maximum_mode:
            raise ValueError("order cannot exceed maximum_mode.")

    def metrics(self, order: int) -> ParsevalEnergyMetrics:
        self._validate_order(order)
        torch = get_torch()
        device = get_device()
        modes = torch.as_tensor(self.modes, dtype=torch.int64, device=device)
        coeff = torch.as_tensor(self.coefficients, dtype=torch.complex128, device=device)
        selected = modes.abs() <= order
        time_grid = torch.as_tensor(self._time_grid, dtype=torch.float64, device=device)
        partial = self._evaluate_tensor(
            time_grid,
            modes[selected].to(torch.float64),
            coeff[selected],
        )
        projected_time_energy = float(partial.abs().square().mean().item())
        spectral_energy = float(coeff[selected].abs().square().sum().item())
        residual_energy = max(0.0, self._total_spectral_energy - spectral_energy)
        closure_error = self._total_time_energy - (spectral_energy + residual_energy)
        projection_error = projected_time_energy - spectral_energy
        return ParsevalEnergyMetrics(
            order=int(order),
            total_time_energy=self._total_time_energy,
            projected_time_energy=projected_time_energy,
            spectral_energy=spectral_energy,
            residual_energy=residual_energy,
            closure_error=float(closure_error),
            projection_error=float(projection_error),
        )

    def metrics_sequence(self, orders: tuple[int, ...]) -> tuple[ParsevalEnergyMetrics, ...]:
        if not orders:
            raise ValueError("At least one order is required.")
        if tuple(sorted(set(orders))) != orders:
            raise ValueError("orders must be strictly increasing.")
        return tuple(self.metrics(order) for order in orders)


def torch_sum_modes(time, modes, coefficients):
    """Evaluate a finite complex Fourier sum in one accelerator matrix operation."""
    torch = get_torch()
    shaped_modes = modes.reshape((-1,) + (1,) * time.ndim)
    shaped_time = time.unsqueeze(0)
    basis = torch.exp(1j * shaped_modes * shaped_time)
    return torch.sum(coefficients.reshape((-1,) + (1,) * time.ndim) * basis, dim=0)
