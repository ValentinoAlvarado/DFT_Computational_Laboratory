"""Norm-level anatomy of Fourier convergence for a periodic square wave."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True, slots=True)
class GibbsNormMetrics:
    """Finite-order diagnostics for one retained odd-harmonic cutoff."""

    cutoff: int
    last_odd_harmonic: int
    derivative_at_jump: float
    first_crest_angle: float
    linf_error_lower_bound: float
    gibbs_overshoot_lower_bound: float
    l2_error_squared_integral: float
    l2_error_norm: float


@dataclass(frozen=True, slots=True)
class GibbsNormComparison:
    """Compare L2 convergence with failure of uniform convergence.

    The unit square wave is -1 on (-pi, 0), +1 on (0, pi), periodically
    extended. Parseval gives the exact tail identity
        integral |f-S_M|^2 dtheta = (16/pi) sum_{n>M, n odd} n^-2.
    The reported numerical value evaluates a long finite tail and appends a
    conservative integral remainder; the symbolic identity remains exact.
    """

    amplitude: float = 1.0
    tail_terms: int = 500_000

    def __post_init__(self) -> None:
        if self.amplitude <= 0:
            raise ValueError("amplitude must be positive.")
        if self.tail_terms < 10_000:
            raise ValueError("tail_terms must be at least 10000.")

    @staticmethod
    def last_odd_harmonic(cutoff: int) -> int:
        if cutoff < 1:
            raise ValueError("cutoff must be a positive integer.")
        return cutoff if cutoff % 2 else cutoff - 1

    def partial_sum(
        self, theta: NDArray[np.float64] | float, cutoff: int
    ) -> NDArray[np.float64]:
        """Evaluate S_N(theta) = 4A/pi * sum_{odd n<=N} sin(n theta)/n."""
        last_odd = self.last_odd_harmonic(cutoff)
        values = np.asarray(theta, dtype=np.float64)
        odd = np.arange(1, last_odd + 1, 2, dtype=np.float64)
        shaped = odd.reshape((-1,) + (1,) * values.ndim)
        result = (4.0 * self.amplitude / np.pi) * np.sum(
            np.sin(shaped * values) / shaped, axis=0
        )
        return np.asarray(result, dtype=np.float64)

    def waveform(self, theta: NDArray[np.float64] | float) -> NDArray[np.float64]:
        """Periodic square wave; the jump value is the arithmetic midpoint."""
        values = np.asarray(theta, dtype=np.float64)
        wrapped = (values + np.pi) % (2.0 * np.pi) - np.pi
        result = np.where(wrapped > 0.0, self.amplitude, -self.amplitude)
        at_jump = np.isclose(wrapped, 0.0, atol=1e-12) | np.isclose(
            np.abs(wrapped), np.pi, atol=1e-12
        )
        return np.where(at_jump, 0.0, result).astype(np.float64)

    def derivative_at_jump(self, cutoff: int) -> float:
        """S'_N(0)=4A/pi times the number of retained positive odd modes."""
        last_odd = self.last_odd_harmonic(cutoff)
        odd_count = (last_odd + 1) // 2
        return float((4.0 * self.amplitude / np.pi) * odd_count)

    def first_crest_angle(self, cutoff: int) -> float:
        """Exact location of the first positive stationary crest."""
        last_odd = self.last_odd_harmonic(cutoff)
        return float(np.pi / (last_odd + 1))

    def linf_error_lower_bound(self, cutoff: int) -> float:
        """Essential-supremum lower bound from either one-sided jump limit.

        As theta approaches 0 from the right, f(theta)=A while S_N(theta)
        approaches S_N(0)=0. Therefore the essential supremum of the absolute
        error is at least A for every finite N; it cannot converge to zero.
        """
        self.last_odd_harmonic(cutoff)
        return float(self.amplitude)

    def gibbs_overshoot_lower_bound(self, cutoff: int) -> float:
        """Finite first-crest excess above the plateau (separate from the L-infinity norm)."""
        crest = float(self.partial_sum(self.first_crest_angle(cutoff), cutoff))
        return max(0.0, crest - self.amplitude)

    def l2_error_squared_integral(self, cutoff: int) -> float:
        """Numerically evaluate the Parseval tail for the integrated squared error.

        For q=M+2, the tail is sum_{k>=0} 1/(q+2k)^2. A long explicit
        prefix is followed by a conservative integral remainder estimate.
        """
        last_odd = self.last_odd_harmonic(cutoff)
        first_omitted = last_odd + 2
        indices = first_omitted + 2.0 * np.arange(self.tail_terms, dtype=np.float64)
        prefix = float(np.sum(1.0 / np.square(indices), dtype=np.float64))
        remainder = 1.0 / (2.0 * (float(indices[-1]) + 1.0))
        return float((16.0 * self.amplitude**2 / np.pi) * (prefix + remainder))

    def metrics(self, cutoff: int) -> GibbsNormMetrics:
        last_odd = self.last_odd_harmonic(cutoff)
        error2 = self.l2_error_squared_integral(cutoff)
        return GibbsNormMetrics(
            cutoff=cutoff,
            last_odd_harmonic=last_odd,
            derivative_at_jump=self.derivative_at_jump(cutoff),
            first_crest_angle=self.first_crest_angle(cutoff),
            linf_error_lower_bound=self.linf_error_lower_bound(cutoff),
            gibbs_overshoot_lower_bound=self.gibbs_overshoot_lower_bound(cutoff),
            l2_error_squared_integral=error2,
            l2_error_norm=float(np.sqrt(error2)),
        )

    def error_profile(
        self, theta: NDArray[np.float64], cutoff: int
    ) -> NDArray[np.float64]:
        """Absolute pointwise error |f-S_N| on a supplied angular interval."""
        return np.abs(self.waveform(theta) - self.partial_sum(theta, cutoff))

    def squared_error_profile(
        self, theta: NDArray[np.float64], cutoff: int
    ) -> NDArray[np.float64]:
        return np.square(self.error_profile(theta, cutoff))

    def metrics_table(self, cutoffs: tuple[int, ...]) -> tuple[GibbsNormMetrics, ...]:
        if not cutoffs:
            raise ValueError("At least one cutoff is required.")
        return tuple(self.metrics(cutoff) for cutoff in cutoffs)
