"""GPU-accelerated norm-level diagnostics for Fourier convergence."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy


@dataclass(frozen=True, slots=True)
class GibbsNormMetrics:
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

    def _tensor(self, value):
        torch = get_torch()
        return torch.as_tensor(
            np.asarray(value, dtype=np.float64),
            dtype=torch.float64,
            device=get_device(),
        )

    def partial_sum(
        self,
        theta: NDArray[np.float64] | float,
        cutoff: int,
    ) -> NDArray[np.float64]:
        """Evaluate the odd-harmonic partial sum on CUDA."""
        last_odd = self.last_odd_harmonic(cutoff)
        torch = get_torch()
        values = self._tensor(theta)
        odd = torch.arange(
            1,
            last_odd + 1,
            2,
            dtype=torch.float64,
            device=values.device,
        )
        shaped = odd.reshape((-1,) + (1,) * values.ndim)
        result = (4.0 * self.amplitude / torch.pi) * torch.sum(
            torch.sin(shaped * values) / shaped,
            dim=0,
        )
        return np.asarray(to_numpy(result), dtype=np.float64)

    def waveform(self, theta: NDArray[np.float64] | float) -> NDArray[np.float64]:
        """Periodic square wave; the jump value is the arithmetic midpoint."""
        torch = get_torch()
        values = self._tensor(theta)
        wrapped = torch.remainder(values + torch.pi, 2.0 * torch.pi) - torch.pi
        result = torch.where(wrapped > 0.0, self.amplitude, -self.amplitude)
        at_jump = torch.isclose(
            wrapped,
            torch.zeros_like(wrapped),
            atol=1e-12,
            rtol=0.0,
        ) | torch.isclose(
            wrapped.abs(),
            torch.full_like(wrapped, torch.pi),
            atol=1e-12,
            rtol=0.0,
        )
        return np.asarray(to_numpy(torch.where(at_jump, 0.0, result)), dtype=np.float64)

    def derivative_at_jump(self, cutoff: int) -> float:
        last_odd = self.last_odd_harmonic(cutoff)
        odd_count = (last_odd + 1) // 2
        return float((4.0 * self.amplitude / np.pi) * odd_count)

    def first_crest_angle(self, cutoff: int) -> float:
        last_odd = self.last_odd_harmonic(cutoff)
        return float(np.pi / (last_odd + 1))

    def linf_error_lower_bound(self, cutoff: int) -> float:
        self.last_odd_harmonic(cutoff)
        return float(self.amplitude)

    def gibbs_overshoot_lower_bound(self, cutoff: int) -> float:
        crest = float(self.partial_sum(self.first_crest_angle(cutoff), cutoff))
        return max(0.0, crest - self.amplitude)

    def l2_error_squared_integral(self, cutoff: int) -> float:
        """Evaluate the Parseval tail prefix and integral remainder on CUDA."""
        last_odd = self.last_odd_harmonic(cutoff)
        first_omitted = last_odd + 2
        torch = get_torch()
        device = get_device()
        indices = first_omitted + 2.0 * torch.arange(
            self.tail_terms,
            dtype=torch.float64,
            device=device,
        )
        prefix = torch.sum(1.0 / indices.square())
        remainder = 1.0 / (2.0 * (indices[-1] + 1.0))
        return float(((16.0 * self.amplitude**2 / torch.pi) * (prefix + remainder)).item())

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
        self,
        theta: NDArray[np.float64],
        cutoff: int,
    ) -> NDArray[np.float64]:
        """Absolute pointwise error |f-S_N| on a supplied angular interval."""
        torch = get_torch()
        device = get_device()
        wave = torch.as_tensor(self.waveform(theta), dtype=torch.float64, device=device)
        partial = torch.as_tensor(
            self.partial_sum(theta, cutoff),
            dtype=torch.float64,
            device=device,
        )
        return np.asarray(to_numpy((wave - partial).abs()), dtype=np.float64)

    def squared_error_profile(
        self,
        theta: NDArray[np.float64],
        cutoff: int,
    ) -> NDArray[np.float64]:
        torch = get_torch()
        error = torch.as_tensor(
            self.error_profile(theta, cutoff),
            dtype=torch.float64,
            device=get_device(),
        )
        return np.asarray(to_numpy(error.square()), dtype=np.float64)

    def metrics_table(self, cutoffs: tuple[int, ...]) -> tuple[GibbsNormMetrics, ...]:
        if not cutoffs:
            raise ValueError("At least one cutoff is required.")
        return tuple(self.metrics(cutoff) for cutoff in cutoffs)
