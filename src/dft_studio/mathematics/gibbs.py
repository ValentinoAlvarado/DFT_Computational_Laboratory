"""Quantitative Gibbs overshoot model for Fourier partial sums."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from dft_studio.mathematics.dirichlet import DirichletSquareWave


@dataclass(frozen=True, slots=True)
class GibbsPeak:
    """First positive overshoot associated with one Fourier cutoff."""

    cutoff: int
    last_odd_harmonic: int
    theta_peak_radians: float
    peak_value: float
    overshoot_above_plateau: float
    fraction_of_total_jump: float


@dataclass(frozen=True, slots=True)
class GibbsPhenomenon:
    """Finite-order peaks and the universal asymptotic Gibbs constant.

    For a symmetric unit square wave, the positive first maximum tends to
        (2/pi) * integral_0^pi sin(u)/u du = 1.178979744...
    Therefore the excess above the plateau is 0.178979744... of one-side
    amplitude, or 0.089489872... of the complete 2A jump.
    """

    amplitude: float = 1.0
    quadrature_order: int = 1024

    def __post_init__(self) -> None:
        if self.amplitude <= 0:
            raise ValueError("amplitude must be positive.")
        if self.quadrature_order < 64:
            raise ValueError("quadrature_order must be at least 64.")

    @staticmethod
    def last_odd_harmonic(cutoff: int) -> int:
        if cutoff < 1:
            raise ValueError("cutoff must be a positive integer.")
        return cutoff if cutoff % 2 else cutoff - 1

    def partial_sum(
        self,
        theta: NDArray[np.float64] | float,
        cutoff: int,
    ) -> NDArray[np.float64]:
        """Evaluate the Fourier partial sum retaining odd harmonics <= cutoff."""
        if cutoff < 1:
            raise ValueError("cutoff must be a positive integer.")
        return DirichletSquareWave(amplitude=self.amplitude).partial_sum(theta, cutoff)

    def first_peak(self, cutoff: int) -> GibbsPeak:
        """Evaluate the first local maximum exactly at theta=pi/(M+1).

        M is the last odd harmonic included by the integer cutoff. The identity
        follows from S'_N(theta) = (4A/pi) * sin((M+1)theta)/(2 sin(theta)).
        """
        last_odd = self.last_odd_harmonic(cutoff)
        theta_peak = np.pi / (last_odd + 1)
        wave = DirichletSquareWave(amplitude=self.amplitude)
        peak = float(wave.partial_sum(theta_peak, cutoff))
        plateau = self.amplitude
        jump = 2.0 * self.amplitude
        overshoot = peak - plateau
        return GibbsPeak(
            cutoff=cutoff,
            last_odd_harmonic=last_odd,
            theta_peak_radians=float(theta_peak),
            peak_value=peak,
            overshoot_above_plateau=float(overshoot),
            fraction_of_total_jump=float(overshoot / jump),
        )

    def asymptotic_peak_value(self) -> float:
        """Evaluate the limiting first-lobe height by Gauss-Legendre quadrature."""
        nodes, weights = np.polynomial.legendre.leggauss(self.quadrature_order)
        u = 0.5 * np.pi * (nodes + 1.0)
        integral = 0.5 * np.pi * np.sum(weights * np.sinc(u / np.pi))
        return float((2.0 * self.amplitude / np.pi) * integral)

    def asymptotic_overshoot_fraction(self) -> float:
        """Universal overshoot expressed as a fraction of the full jump size."""
        jump = 2.0 * self.amplitude
        return float((self.asymptotic_peak_value() - self.amplitude) / jump)

    def convergence_table(self, cutoffs: tuple[int, ...]) -> tuple[GibbsPeak, ...]:
        if not cutoffs:
            raise ValueError("At least one Fourier cutoff is required.")
        return tuple(self.first_peak(cutoff) for cutoff in cutoffs)

    def local_profile(
        self,
        scaled_coordinate: NDArray[np.float64],
        cutoff: int,
    ) -> NDArray[np.float64]:
        """Evaluate the actual finite partial sum at theta = xi/(M+1)."""
        last_odd = self.last_odd_harmonic(cutoff)
        theta = np.asarray(scaled_coordinate, dtype=np.float64) / (last_odd + 1)
        wave = DirichletSquareWave(amplitude=self.amplitude)
        return wave.partial_sum(theta, cutoff)


@dataclass(frozen=True, slots=True)
class GibbsOrderMetric:
    """Finite-order peak metrics when N counts retained positive odd harmonics."""

    order: int
    peak_angle_radians: float
    peak_value: float
    overshoot_percent_of_jump: float


@dataclass(frozen=True, slots=True)
class GibbsOvershootModel(GibbsPhenomenon):
    """Gibbs model whose order N counts terms sin((2k+1)theta)/(2k+1).

    This matches the film script convention: N is the number of retained odd
    harmonics, so the highest harmonic is 2N-1 and the first stationary peak
    is located exactly at theta = pi/(2N).
    """

    def partial_sum(
        self,
        theta: NDArray[np.float64] | float,
        order: int,
    ) -> NDArray[np.float64]:
        if order < 1:
            raise ValueError("Gibbs order must be a positive integer.")
        highest_harmonic = 2 * order - 1
        wave = DirichletSquareWave(amplitude=self.amplitude)
        return wave.partial_sum(theta, highest_harmonic)

    def metrics(self, order: int) -> GibbsOrderMetric:
        if order < 1:
            raise ValueError("Gibbs order must be a positive integer.")
        peak_angle = np.pi / (2.0 * order)
        peak_value = float(self.partial_sum(peak_angle, order))
        percentage = 100.0 * (peak_value - self.amplitude) / (2.0 * self.amplitude)
        return GibbsOrderMetric(
            order=order,
            peak_angle_radians=float(peak_angle),
            peak_value=peak_value,
            overshoot_percent_of_jump=float(percentage),
        )

    def metrics_for_orders(self, orders: tuple[int, ...]) -> tuple[GibbsOrderMetric, ...]:
        if not orders:
            raise ValueError("At least one Gibbs order is required.")
        return tuple(self.metrics(order) for order in orders)

    def asymptotic_overshoot_percent_of_jump(self) -> float:
        return 100.0 * self.asymptotic_overshoot_fraction()
