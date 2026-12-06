"""Bessel inequality and finite Fourier projection in L2(-pi, pi)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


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
    """Finite synthetic L2 signal represented in an orthonormal Fourier basis.

    The coefficient sequence is pedagogical S1 data, not a measurement taken
    from any source paper. The basis functions exp(i*n*t)/sqrt(2*pi) are
    orthonormal under <f,g> = integral f(t)*conj(g(t)) dt on [-pi,pi].
    """

    def __init__(self, maximum_mode: int = 24, decay_exponent: float = 1.15) -> None:
        if maximum_mode < 3:
            raise ValueError("maximum_mode must be at least 3.")
        if decay_exponent <= 0:
            raise ValueError("decay_exponent must be positive.")
        self.maximum_mode = maximum_mode
        self.decay_exponent = decay_exponent
        self.modes = np.arange(-maximum_mode, maximum_mode + 1, dtype=np.int64)
        magnitudes = 1.0 / np.power(1.0 + np.abs(self.modes), decay_exponent)
        phases = 0.37 * self.modes + 0.11 * self.modes**2
        raw = magnitudes * np.exp(1j * phases)
        raw /= np.linalg.norm(raw)
        self._coefficients = raw.astype(np.complex128)
        self._total_energy = float(np.vdot(self._coefficients, self._coefficients).real)

    @property
    def total_energy(self) -> float:
        return self._total_energy

    def coefficient(self, mode: int) -> complex:
        if abs(mode) > self.maximum_mode:
            return 0.0j
        return complex(self._coefficients[mode + self.maximum_mode])

    def basis_function(self, mode: int, t: NDArray[np.float64]) -> NDArray[np.complex128]:
        values = np.asarray(t, dtype=np.float64)
        return np.exp(1j * mode * values) / np.sqrt(2.0 * np.pi)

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
        if f_values.shape != g_values.shape or f_values.shape != time.shape:
            raise ValueError("f, g and t must have identical shapes.")
        return complex(np.trapezoid(f_values * np.conjugate(g_values), time))

    def signal(self, t: NDArray[np.float64]) -> NDArray[np.complex128]:
        values = np.asarray(t, dtype=np.float64)
        modes = self.modes[:, None]
        basis = np.exp(1j * modes * values[None, :]) / np.sqrt(2.0 * np.pi)
        return np.sum(self._coefficients[:, None] * basis, axis=0)

    def projection(self, t: NDArray[np.float64], order: int) -> NDArray[np.complex128]:
        if order < 0:
            raise ValueError("order must be non-negative.")
        values = np.asarray(t, dtype=np.float64)
        selected = np.abs(self.modes) <= order
        basis = np.exp(1j * self.modes[selected, None] * values[None, :]) / np.sqrt(2.0 * np.pi)
        return np.sum(self._coefficients[selected, None] * basis, axis=0)

    def metrics(self, order: int) -> BesselEnergyMetrics:
        if order < 0:
            raise ValueError("order must be non-negative.")
        selected = np.abs(self.modes) <= order
        coefficients = self._coefficients[selected].copy()
        projected = float(np.vdot(coefficients, coefficients).real)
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
