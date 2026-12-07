"""Numerical Parseval energy accounting for a finite complex Fourier series."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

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
    """Finite periodic signal using the same deterministic S1 coefficients as Bessel.

    Bessel's normalized-basis coefficients a_n are converted to conventional
    complex Fourier-series coefficients c_n = a_n / sqrt(2*pi). The signal is
    f(t) = sum(c_n exp(i*n*t)) and Parseval uses the period mean:
        (1/(2*pi)) integral[-pi, pi] |f(t)|^2 dt = sum |c_n|^2.
    Coefficients are synthetic pedagogical S1 data, not measured research data.
    The periodic grid does not duplicate its endpoint and resolves the highest
    difference mode used by the squared-magnitude integral.
    """
    def __init__(self, maximum_mode: int = 24, decay_exponent: float = 1.15,
                 sample_count: int = 4096) -> None:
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
        self.mode_energy = np.abs(self.coefficients) ** 2
        self.modes.setflags(write=False)
        self.coefficients.setflags(write=False)
        self.mode_energy.setflags(write=False)
        self._time_grid = np.linspace(-np.pi, np.pi, self.sample_count,
                                      endpoint=False, dtype=np.float64)
        self._signal_samples = self.signal(self._time_grid)
        self._total_time_energy = float(np.mean(np.abs(self._signal_samples) ** 2))
        self._total_spectral_energy = float(np.sum(self.mode_energy, dtype=np.float64))

    @property
    def total_time_energy(self) -> float:
        return self._total_time_energy

    @property
    def total_spectral_energy(self) -> float:
        return self._total_spectral_energy

    @property
    def time_grid(self) -> NDArray[np.float64]:
        return self._time_grid.copy()

    def signal(self, time: NDArray[np.float64] | float) -> NDArray[np.complex128]:
        values = np.asarray(time, dtype=np.float64)
        basis = np.exp(1j * self.modes[:, None] * values.reshape(1, -1))
        result = np.sum(self.coefficients[:, None] * basis, axis=0)
        return np.asarray(result.reshape(values.shape), dtype=np.complex128)

    def partial_sum(self, time: NDArray[np.float64] | float,
                    order: int) -> NDArray[np.complex128]:
        self._validate_order(order)
        values = np.asarray(time, dtype=np.float64)
        selected = np.abs(self.modes) <= order
        basis = np.exp(1j * self.modes[selected, None] * values.reshape(1, -1))
        result = np.sum(self.coefficients[selected, None] * basis, axis=0)
        return np.asarray(result.reshape(values.shape), dtype=np.complex128)

    def energy_density(self, time: NDArray[np.float64] | float) -> NDArray[np.float64]:
        return np.asarray(np.abs(self.signal(time)) ** 2, dtype=np.float64)

    def spectral_energy_by_mode(self) -> NDArray[np.float64]:
        return self.mode_energy.copy()

    def _validate_order(self, order: int) -> None:
        if not isinstance(order, (int, np.integer)) or order < 0:
            raise ValueError("order must be a non-negative integer.")
        if order > self.maximum_mode:
            raise ValueError("order cannot exceed maximum_mode.")

    def metrics(self, order: int) -> ParsevalEnergyMetrics:
        self._validate_order(order)
        selected = np.abs(self.modes) <= order
        partial = self.partial_sum(self._time_grid, order)
        projected_time_energy = float(np.mean(np.abs(partial) ** 2))
        spectral_energy = float(np.sum(self.mode_energy[selected], dtype=np.float64))
        residual_energy = max(0.0, self._total_spectral_energy - spectral_energy)
        closure_error = self._total_time_energy - (spectral_energy + residual_energy)
        projection_error = projected_time_energy - spectral_energy
        return ParsevalEnergyMetrics(
            order=int(order), total_time_energy=self._total_time_energy,
            projected_time_energy=projected_time_energy, spectral_energy=spectral_energy,
            residual_energy=residual_energy, closure_error=float(closure_error),
            projection_error=float(projection_error),
        )

    def metrics_sequence(self, orders: tuple[int, ...]) -> tuple[ParsevalEnergyMetrics, ...]:
        if not orders:
            raise ValueError("At least one order is required.")
        if tuple(sorted(set(orders))) != orders:
            raise ValueError("orders must be strictly increasing.")
        return tuple(self.metrics(order) for order in orders)
