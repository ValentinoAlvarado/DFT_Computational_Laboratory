"""Physically separated hue (phase) and value/height (complex magnitude)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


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


class ComplexFieldColorMapper:
    """Map arg(F) to cyclic hue and |F| to calibrated brightness/relief.

    Phase and magnitude are never mixed into one scalar color scale. The fixed
    logarithmic magnitude range prevents temporal color pumping between frames.
    """

    def __init__(self, scale: ComplexFieldScale) -> None:
        self.scale = scale

    def map(self, field: NDArray[np.complexfloating]) -> ComplexFieldVisual:
        values = np.asarray(field, dtype=np.complex128)
        magnitude = np.abs(values)
        valid = np.isfinite(values.real) & np.isfinite(values.imag)
        phase = np.angle(values)

        log_magnitude = np.log10(np.maximum(magnitude, self.scale.zero_threshold))
        normalized = np.clip(
            (log_magnitude - self.scale.log10_min)
            / (self.scale.log10_max - self.scale.log10_min),
            0.0,
            1.0,
        )
        height = normalized.copy()
        value = self.scale.value_floor + normalized * (
            self.scale.value_ceiling - self.scale.value_floor
        )

        # Hue wraps smoothly at -pi/pi. At a zero, phase is undefined; desaturate.
        hue = np.mod((phase + np.pi) / (2.0 * np.pi), 1.0)
        saturation = np.full(values.shape, self.scale.saturation, dtype=np.float64)
        saturation[magnitude <= self.scale.zero_threshold] = 0.0
        rgb = self._hsv_to_rgb(hue, saturation, value)
        rgb[~valid] = 0
        normalized[~valid] = 0.0
        height[~valid] = 0.0
        phase[~valid] = np.nan
        return ComplexFieldVisual(
            phase_radians=phase,
            normalized_magnitude=normalized,
            height=height,
            rgb=rgb,
            valid_mask=valid,
        )

    @staticmethod
    def _hsv_to_rgb(
        hue: NDArray[np.float64],
        saturation: NDArray[np.float64],
        value: NDArray[np.float64],
    ) -> NDArray[np.uint8]:
        """Vectorized HSV conversion without an additional plotting dependency."""
        h6 = np.mod(hue, 1.0) * 6.0
        sector = np.floor(h6).astype(np.int8)
        fraction = h6 - np.floor(h6)
        p = value * (1.0 - saturation)
        q = value * (1.0 - fraction * saturation)
        t = value * (1.0 - (1.0 - fraction) * saturation)

        choices = (
            np.stack((value, t, p), axis=-1),
            np.stack((q, value, p), axis=-1),
            np.stack((p, value, t), axis=-1),
            np.stack((p, q, value), axis=-1),
            np.stack((t, p, value), axis=-1),
            np.stack((value, p, q), axis=-1),
        )
        rgb = np.zeros((*hue.shape, 3), dtype=np.float64)
        for index, candidate in enumerate(choices):
            mask = (sector % 6) == index
            rgb[mask] = candidate[mask]
        return np.rint(np.clip(rgb, 0.0, 1.0) * 255.0).astype(np.uint8)
