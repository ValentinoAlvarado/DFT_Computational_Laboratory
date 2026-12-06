"""Reusable mathematical-domain transitions."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from dft_studio.cinema.base import BaseTransition


@dataclass(frozen=True, slots=True)
class LaplaceToZMap:
    """Bilinear-free exponential correspondence z = exp(s T_s).

    For s = sigma + i omega:
      sigma < 0 maps inside the unit circle,
      sigma = 0 maps onto the unit circle,
      sigma > 0 maps outside the unit circle.
    """

    sampling_period_seconds: float

    def __post_init__(self) -> None:
        if self.sampling_period_seconds <= 0:
            raise ValueError("Sampling period must be positive.")

    def evaluate(self, s: NDArray[np.complexfloating]) -> NDArray[np.complex128]:
        values = np.asarray(s, dtype=np.complex128)
        return np.exp(values * self.sampling_period_seconds)

    def classify_real_part(self, s: NDArray[np.complexfloating]) -> NDArray[np.str_]:
        values = np.asarray(s, dtype=np.complex128)
        return np.select(
            [values.real < 0.0, values.real > 0.0],
            ["inside_unit_circle", "outside_unit_circle"],
            default="unit_circle",
        )


class LaplaceToZTransition(BaseTransition):
    """Camera-ready transition driven by the exact exponential s-to-z map."""

    def __init__(
        self,
        sampling_period_seconds: float,
        duration_seconds: float,
        s_domain: NDArray[np.complexfloating],
    ) -> None:
        super().__init__(duration_seconds)
        self.mapping = LaplaceToZMap(sampling_period_seconds)
        self.s_domain = np.asarray(s_domain, dtype=np.complex128)
        if self.s_domain.ndim != 1 or self.s_domain.size < 2:
            raise ValueError("s_domain must be a one-dimensional complex array.")

    def sample(self, progress: float) -> dict[str, object]:
        alpha = self.clamp_progress(progress)
        z_values = self.mapping.evaluate(self.s_domain)
        return {
            "progress": alpha,
            "source_domain": "s = sigma + i omega",
            "target_domain": "z = exp(s T_s)",
            "s_values": self.s_domain.copy(),
            "z_values": z_values,
            "region_classification": self.mapping.classify_real_part(self.s_domain),
            "unit_circle_radius": 1.0,
        }
