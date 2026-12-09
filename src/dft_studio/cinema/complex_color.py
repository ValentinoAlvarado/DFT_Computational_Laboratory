"""GPU-backed hue/brightness mapping for complex scientific fields."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy


@dataclass(frozen=True, slots=True)
class ComplexFieldScale:
    """Fixed magnitude calibration; do not autoscale independently per frame."""

    log10_min: float
    log10_max: float
    saturation: float = 1.0
    value_floor: float = 0.08
    value_ceiling: float = 1.0
    zero_threshold: float = 1e-12

    def __post_init__(self) -> None:
        if self.log10_max <= self.log10_min:
            raise ValueError("log10_max must exceed log10_min.")
        if not 0.0 <= self.saturation <= 1.0:
            raise ValueError("saturation must be in [0, 1].")
        if not 0.0 <= self.value_floor <= self.value_ceiling <= 1.0:
            raise ValueError("value bounds must satisfy 0 <= floor <= ceiling <= 1.")
        if self.zero_threshold <= 0:
            raise ValueError("zero_threshold must be positive.")


@dataclass(frozen=True, slots=True)
class ComplexFieldVisual:
    """Independent channels for phase, normalized modulus, height and RGB."""

    phase_radians: NDArray[np.float64]
    normalized_magnitude: NDArray[np.float64]
    height: NDArray[np.float64]
    rgb: NDArray[np.uint8]
    valid_mask: NDArray[np.bool_]


def _hsv_to_rgb_tensor(hue, saturation, value):
    torch = get_torch()
    h6 = torch.remainder(hue, 1.0) * 6.0
    sector = torch.floor(h6).to(torch.int64).remainder(6)
    fraction = h6 - torch.floor(h6)
    p = value * (1.0 - saturation)
    q = value * (1.0 - fraction * saturation)
    t = value * (1.0 - (1.0 - fraction) * saturation)
    choices = torch.stack(
        (
            torch.stack((value, t, p), dim=-1),
            torch.stack((q, value, p), dim=-1),
            torch.stack((p, value, t), dim=-1),
            torch.stack((p, q, value), dim=-1),
            torch.stack((t, p, value), dim=-1),
            torch.stack((value, p, q), dim=-1),
        ),
        dim=0,
    )
    gather_index = sector.unsqueeze(0).unsqueeze(-1).expand(
        1, *sector.shape, 3
    )
    rgb = torch.gather(choices, 0, gather_index).squeeze(0)
    return torch.round(torch.clamp(rgb, 0.0, 1.0) * 255.0).to(torch.uint8)


class ComplexFieldColorMapper:
    """Map arg(F) to cyclic hue and |F| to calibrated brightness/relief on CUDA."""

    def __init__(self, scale: ComplexFieldScale) -> None:
        self.scale = scale

    def map(self, field: NDArray[np.complexfloating]) -> ComplexFieldVisual:
        torch = get_torch()
        device = get_device()
        values = torch.as_tensor(
            np.asarray(field, dtype=np.complex128),
            dtype=torch.complex128,
            device=device,
        )
        magnitude = torch.abs(values)
        valid = torch.isfinite(values.real) & torch.isfinite(values.imag)
        phase_tensor = torch.angle(values)
        safe_magnitude = torch.where(
            valid,
            magnitude,
            torch.full_like(magnitude, self.scale.zero_threshold),
        )
        safe_phase = torch.where(valid, phase_tensor, torch.zeros_like(phase_tensor))
        log_magnitude = torch.log10(
            torch.clamp(safe_magnitude, min=self.scale.zero_threshold)
        )
        normalized = torch.clamp(
            (log_magnitude - self.scale.log10_min)
            / (self.scale.log10_max - self.scale.log10_min),
            0.0,
            1.0,
        )
        height = normalized.clone()
        value = self.scale.value_floor + normalized * (
            self.scale.value_ceiling - self.scale.value_floor
        )

        # Hue wraps smoothly at -pi/pi. At a zero, phase is undefined; desaturate.
        hue = torch.remainder((safe_phase + torch.pi) / (2.0 * torch.pi), 1.0)
        saturation = torch.full_like(values.real, self.scale.saturation)
        saturation = torch.where(
            safe_magnitude <= self.scale.zero_threshold,
            torch.zeros_like(saturation),
            saturation,
        )
        rgb = _hsv_to_rgb_tensor(hue, saturation, value)
        normalized = torch.where(valid, normalized, torch.zeros_like(normalized))
        height = torch.where(valid, height, torch.zeros_like(height))
        phase = torch.where(valid, phase_tensor, torch.full_like(phase_tensor, float("nan")))
        rgb = torch.where(valid[..., None], rgb, torch.zeros_like(rgb))
        return ComplexFieldVisual(
            phase_radians=np.asarray(to_numpy(phase), dtype=np.float64),
            normalized_magnitude=np.asarray(to_numpy(normalized), dtype=np.float64),
            height=np.asarray(to_numpy(height), dtype=np.float64),
            rgb=np.asarray(to_numpy(rgb), dtype=np.uint8),
            valid_mask=np.asarray(to_numpy(valid), dtype=np.bool_),
        )

    @staticmethod
    def _hsv_to_rgb(
        hue: NDArray[np.float64],
        saturation: NDArray[np.float64],
        value: NDArray[np.float64],
    ) -> NDArray[np.uint8]:
        """Vectorized HSV conversion; arithmetic executes on the configured device."""
        torch = get_torch()
        device = get_device()
        h = torch.as_tensor(hue, dtype=torch.float64, device=device)
        s = torch.as_tensor(saturation, dtype=torch.float64, device=device)
        v = torch.as_tensor(value, dtype=torch.float64, device=device)
        rgb = _hsv_to_rgb_tensor(h, s, v)
        return np.asarray(to_numpy(rgb), dtype=np.uint8)
