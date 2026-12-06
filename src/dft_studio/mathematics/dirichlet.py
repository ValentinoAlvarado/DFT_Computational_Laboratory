"""Pointwise Fourier convergence under the Dirichlet conditions."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True, slots=True)
class DirichletLimits:
    """One-sided limits and the Fourier-series value at a jump."""

    left: float
    right: float

    @property
    def midpoint(self) -> float:
        return 0.5 * (self.left + self.right)

    @property
    def jump(self) -> float:
        return self.right - self.left


@dataclass(frozen=True, slots=True)
class DirichletSquareWave:
    """Periodic square wave and its odd-harmonic Fourier partial sums.

    Convention: f(theta)=-A on (-pi, 0), f(theta)=+A on (0, pi), with
    periodic extension. At a jump, the Fourier-series limit is the arithmetic
    mean of the one-sided limits. For this symmetric waveform it equals zero.
    """

    period: float = 2.0 * np.pi
    amplitude: float = 1.0

    def __post_init__(self) -> None:
        if self.period <= 0:
            raise ValueError("period must be positive.")
        if self.amplitude <= 0:
            raise ValueError("amplitude must be positive.")

    @property
    def half_period(self) -> float:
        return self.period / 2.0

    def wrap(self, theta: NDArray[np.float64] | float) -> NDArray[np.float64]:
        values = np.asarray(theta, dtype=np.float64)
        return (values + self.half_period) % self.period - self.half_period

    def evaluate(self, theta: NDArray[np.float64] | float) -> NDArray[np.float64]:
        """Evaluate the periodic waveform, assigning midpoint values at jumps."""
        wrapped = self.wrap(theta)
        result = np.where(wrapped > 0.0, self.amplitude, -self.amplitude)
        at_jump = np.isclose(wrapped, 0.0, atol=1e-12) | np.isclose(
            np.abs(wrapped), self.half_period, atol=1e-12
        )
        return np.where(at_jump, 0.0, result).astype(np.float64)

    def limits_at_zero(self) -> DirichletLimits:
        return DirichletLimits(left=-self.amplitude, right=self.amplitude)

    def pointwise_limit(self, theta: NDArray[np.float64] | float) -> NDArray[np.float64]:
        """Dirichlet pointwise limit: f at continuity; midpoint at jumps."""
        return self.evaluate(theta)

    def partial_sum(
        self,
        theta: NDArray[np.float64] | float,
        highest_odd_harmonic: int,
    ) -> NDArray[np.float64]:
        """Evaluate S_N(theta)=4A/pi sum_{odd 1<=n<=N} sin(n theta)/n.

        ``highest_odd_harmonic`` is the cutoff N, not necessarily odd. Even
        cutoffs naturally select the same odd terms as the preceding integer.
        """
        if highest_odd_harmonic < 1:
            raise ValueError("highest_harmonic_cutoff must be a positive integer.")
        values = np.asarray(theta, dtype=np.float64)
        harmonics = np.arange(1, highest_odd_harmonic + 1, 2, dtype=np.float64)
        shaped = harmonics.reshape((-1,) + (1,) * values.ndim)
        result = (4.0 * self.amplitude / np.pi) * np.sum(
            np.sin(shaped * values) / shaped,
            axis=0,
        )
        return np.asarray(result, dtype=np.float64)

    @staticmethod
    def variation_over_period(amplitude: float = 1.0) -> float:
        """Total variation of the periodic two-jump square wave on one cycle."""
        if amplitude <= 0:
            raise ValueError("amplitude must be positive.")
        return 4.0 * amplitude
