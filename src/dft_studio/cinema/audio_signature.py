"""Procedural recurring low-frequency score motif with absolute-time phase."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True, slots=True)
class HarmonicPartial:
    multiplier: int
    amplitude: float
    phase_radians: float = 0.0

    def __post_init__(self) -> None:
        if self.multiplier < 1:
            raise ValueError("Harmonic multiplier must be at least one.")
        if self.amplitude < 0:
            raise ValueError("Harmonic amplitude must be non-negative.")


@dataclass(frozen=True, slots=True)
class FrequencySignature:
    """A recurring tonal identity whose phase remains continuous across shots."""

    fundamental_hz: float = 41.0
    drift_hz_per_second: float = 0.0
    partials: tuple[HarmonicPartial, ...] = (
        HarmonicPartial(1, 1.0),
        HarmonicPartial(2, 0.34, 0.22),
        HarmonicPartial(3, 0.16, 0.47),
    )
    stereo_phase_offset: float = 0.035

    def __post_init__(self) -> None:
        if self.fundamental_hz <= 0:
            raise ValueError("fundamental_hz must be positive.")
        if self.fundamental_hz + self.drift_hz_per_second < 0:
            raise ValueError("Frequency sweep cannot become negative.")
        if not self.partials:
            raise ValueError("At least one harmonic partial is required.")

    def render(
        self,
        start_seconds: float,
        duration_seconds: float,
        sample_rate: int = 48_000,
    ) -> NDArray[np.float32]:
        """Render stereo float audio at absolute timeline positions.

        Using absolute time rather than resetting phase to zero at every shot
        boundary prevents discontinuities when adjacent score stems are joined.
        """
        if start_seconds < 0 or duration_seconds <= 0 or sample_rate <= 0:
            raise ValueError("Invalid audio interval or sample rate.")
        count = round(duration_seconds * sample_rate)
        time = start_seconds + np.arange(count, dtype=np.float64) / sample_rate
        cycles = (
            self.fundamental_hz * time
            + 0.5 * self.drift_hz_per_second * time * time
        )
        left = np.zeros(count, dtype=np.float64)
        right = np.zeros(count, dtype=np.float64)
        for partial in self.partials:
            phase = 2.0 * np.pi * partial.multiplier * cycles + partial.phase_radians
            left += partial.amplitude * np.sin(phase)
            right += partial.amplitude * np.sin(phase + self.stereo_phase_offset)
        peak = max(float(np.max(np.abs(left))), float(np.max(np.abs(right))), 1e-12)
        stereo = np.column_stack((left, right)) / peak
        return stereo.astype(np.float32)
