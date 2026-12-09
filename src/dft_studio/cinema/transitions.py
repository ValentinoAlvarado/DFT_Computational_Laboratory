"""CUDA-backed mathematical-domain transitions."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy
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
        if not np.isfinite(self.sampling_period_seconds) or self.sampling_period_seconds <= 0:
            raise ValueError("Sampling period must be finite and positive.")

    def evaluate(self, s: NDArray[np.complexfloating]) -> NDArray[np.complex128]:
        """Evaluate z=exp(s*T_s) with complex CUDA elementwise arithmetic."""
        values = np.asarray(s, dtype=np.complex128)
        if not np.isfinite(values.real).all() or not np.isfinite(values.imag).all():
            raise ValueError("s-domain values must be finite.")
        torch = get_torch()
        tensor = torch.as_tensor(values, dtype=torch.complex128, device=get_device())
        mapped = torch.exp(tensor * self.sampling_period_seconds)
        return np.asarray(to_numpy(mapped), dtype=np.complex128)

    def classify_real_part(self, s: NDArray[np.complexfloating]) -> NDArray[np.str_]:
        """Classify stability regions; string-label assembly is a CPU metadata step."""
        values = np.asarray(s, dtype=np.complex128)
        if not np.isfinite(values.real).all() or not np.isfinite(values.imag).all():
            raise ValueError("s-domain values must be finite.")
        torch = get_torch()
        tensor = torch.as_tensor(values, dtype=torch.complex128, device=get_device())
        real_part = tensor.real
        labels = torch.where(
            real_part < 0.0,
            torch.zeros_like(real_part, dtype=torch.int64),
            torch.where(
                real_part > 0.0,
                torch.full_like(real_part, 2, dtype=torch.int64),
                torch.ones_like(real_part, dtype=torch.int64),
            ),
        )
        host = np.asarray(to_numpy(labels), dtype=np.int64)
        result = np.empty(host.shape, dtype="<U20")
        result[host == 0] = "inside_unit_circle"
        result[host == 1] = "unit_circle"
        result[host == 2] = "outside_unit_circle"
        return result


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
