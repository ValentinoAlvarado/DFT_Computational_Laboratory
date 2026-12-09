"""Quantitative Gibbs overshoot model for Fourier partial sums."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy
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
    The excess above the plateau is 0.178979744... of one-side amplitude,
    or 0.089489872... of the complete 2A jump.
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
        """Evaluate the first local maximum at theta=pi/(M_N+1).

        M_N is the last odd harmonic included by the integer cutoff. The
        location follows from the derivative identity
        S'_N(theta) = (4A/pi) sin((M_N+1)theta)/(2 sin(theta)).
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
        # Gauss-Legendre node construction is a small CPU setup operation;
        # quadrature evaluation and reduction execute on the configured GPU.
        nodes, weights = np.polynomial.legendre.leggauss(self.quadrature_order)
        torch = get_torch()
        device = get_device()
        nodes_t = torch.as_tensor(nodes, dtype=torch.float64, device=device)
        weights_t = torch.as_tensor(weights, dtype=torch.float64, device=device)
        u = 0.5 * torch.pi * (nodes_t + 1.0)
        integrand = torch.sin(u) / u
        integral = 0.5 * torch.pi * torch.sum(weights_t * integrand)
        return float(((2.0 * self.amplitude / torch.pi) * integral).item())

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
        """Evaluate S_N at theta=xi/(M_N+1) in the universal local coordinate."""
        last_odd = self.last_odd_harmonic(cutoff)
        theta = np.asarray(scaled_coordinate, dtype=np.float64) / (last_odd + 1)
        return DirichletSquareWave(amplitude=self.amplitude).partial_sum(theta, cutoff)
