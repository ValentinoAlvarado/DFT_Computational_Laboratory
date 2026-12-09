"""GPU-accelerated pointwise Fourier convergence under the Dirichlet conditions."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy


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
    """Periodic square wave and its odd-harmonic Fourier partial sums."""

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

    def _tensor(self, theta):
        torch = get_torch()
        return torch.as_tensor(
            np.asarray(theta, dtype=np.float64),
            dtype=torch.float64,
            device=get_device(),
        )

    def wrap(self, theta: NDArray[np.float64] | float) -> NDArray[np.float64]:
        values = self._tensor(theta)
        wrapped = torch_remainder(values + self.half_period, self.period) - self.half_period
        return np.asarray(to_numpy(wrapped), dtype=np.float64)

    def evaluate(self, theta: NDArray[np.float64] | float) -> NDArray[np.float64]:
        """Evaluate the periodic waveform, assigning midpoint values at jumps."""
        torch = get_torch()
        values = self._tensor(theta)
        wrapped = torch_remainder(values + self.half_period, self.period) - self.half_period
        result = torch.where(wrapped > 0.0, self.amplitude, -self.amplitude)
        at_jump = torch.isclose(
            wrapped,
            torch.zeros_like(wrapped),
            atol=1e-12,
            rtol=0.0,
        ) | torch.isclose(
            wrapped.abs(), torch.full_like(wrapped, self.half_period), atol=1e-12, rtol=0.0
        )
        return np.asarray(to_numpy(torch.where(at_jump, 0.0, result)), dtype=np.float64)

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
        """Evaluate the odd-harmonic Fourier partial sum on the configured accelerator."""
        if highest_odd_harmonic < 1:
            raise ValueError("highest_harmonic_cutoff must be a positive integer.")
        torch = get_torch()
        values = self._tensor(theta)
        harmonics = torch.arange(
            1,
            highest_odd_harmonic + 1,
            2,
            dtype=torch.float64,
            device=values.device,
        )
        shaped = harmonics.reshape((-1,) + (1,) * values.ndim)
        result = (4.0 * self.amplitude / torch.pi) * torch.sum(
            torch.sin(shaped * values) / shaped, dim=0
        )
        return np.asarray(to_numpy(result), dtype=np.float64)

    @staticmethod
    def variation_over_period(amplitude: float = 1.0) -> float:
        """Total variation of the periodic two-jump square wave on one cycle."""
        if amplitude <= 0:
            raise ValueError("amplitude must be positive.")
        return 4.0 * amplitude


def torch_remainder(value, period: float):
    """Small local helper keeps Torch lazily imported."""
    torch = get_torch()
    return torch.remainder(value, period)
