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
    """A recurring tonal identity whose phase and gain remain continuous."""

    fundamental_hz: float = 41.0
    drift_hz_per_second: float = 0.0
    modulation_depth_hz: float = 0.0
    modulation_rate_hz: float = 0.0
    partials: tuple[HarmonicPartial, ...] = (
        HarmonicPartial(1, 1.0),
        HarmonicPartial(2, 0.34, 0.22),
        HarmonicPartial(3, 0.16, 0.47),
    )
    stereo_phase_offset: float = 0.035
    output_gain: float = 0.55

    def __post_init__(self) -> None:
        if self.fundamental_hz <= 0:
            raise ValueError("fundamental_hz must be positive.")
        if self.modulation_depth_hz != 0.0 and self.modulation_rate_hz <= 0.0:
            raise ValueError("A non-zero modulation depth requires a positive modulation rate.")
        if not self.partials:
            raise ValueError("At least one harmonic partial is required.")
        if not 0.0 <= self.output_gain <= 1.0:
            raise ValueError("output_gain must be in [0, 1].")
        peak_bound = self.output_gain * sum(partial.amplitude for partial in self.partials)
        if peak_bound > 1.0:
            raise ValueError("Configured harmonic sum can clip; lower amplitudes or gain.")

    def render(
        self,
        start_seconds: float,
        duration_seconds: float,
        sample_rate: int = 48_000,
    ) -> NDArray[np.float32]:
        """Render stereo float audio on absolute time with fixed gain.

        Phase and amplitude are never normalized independently per chunk. Thus
        adjacent renders are sample-identical to one render over the combined
        interval and can be concatenated without phase or gain pumping.
        """
        if start_seconds < 0 or duration_seconds <= 0 or sample_rate <= 0:
            raise ValueError("Invalid audio interval or sample rate.")
        end_seconds = start_seconds + duration_seconds
        end_frequency = self.fundamental_hz + self.drift_hz_per_second * end_seconds
        minimum_bound = min(self.fundamental_hz, end_frequency) - abs(self.modulation_depth_hz)
        if minimum_bound <= 0:
            raise ValueError("Frequency sweep must remain strictly positive over the interval.")

        count = round(duration_seconds * sample_rate)
        time = start_seconds + np.arange(count, dtype=np.float64) / sample_rate
        cycles = (
            self.fundamental_hz * time
            + 0.5 * self.drift_hz_per_second * time * time
        )
        if self.modulation_depth_hz != 0.0:
            cycles += self.modulation_depth_hz / (2.0 * np.pi * self.modulation_rate_hz) * (
                1.0 - np.cos(2.0 * np.pi * self.modulation_rate_hz * time)
            )
        left = np.zeros(count, dtype=np.float64)
        right = np.zeros(count, dtype=np.float64)
        for partial in self.partials:
            phase = 2.0 * np.pi * partial.multiplier * cycles + partial.phase_radians
            left += partial.amplitude * np.sin(phase)
            right += partial.amplitude * np.sin(phase + self.stereo_phase_offset)

        stereo = np.column_stack((left, right)) * self.output_gain
        return np.clip(stereo, -1.0, 1.0).astype(np.float32)
