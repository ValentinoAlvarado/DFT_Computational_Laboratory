"""Ports used to keep mathematics independent of rendering libraries."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Protocol, runtime_checkable

import numpy as np
from numpy.typing import NDArray

from dft_studio.cinema.models import FrameContext

ComplexArray = NDArray[np.complex128]
FloatArray = NDArray[np.float64]
GenericArray = NDArray[np.generic]
RGBFrame = NDArray[np.uint8]


@runtime_checkable
class MathematicalModel(Protocol):
    """Evaluate a real- or complex-valued mathematical model."""

    def evaluate(self, coordinates: GenericArray, time_seconds: float) -> GenericArray:
        ...


@runtime_checkable
class ComplexFieldModel(Protocol):
    """Evaluate a complex field F(z,t) over sampled complex coordinates."""

    def evaluate(self, z: ComplexArray, time_seconds: float) -> ComplexArray:
        ...


@runtime_checkable
class Simulation(Protocol):
    """Advance a deterministic or seeded numerical experiment."""

    def advance(self, time_seconds: float, delta_seconds: float) -> None:
        ...

    def snapshot(self) -> Mapping[str, NDArray[np.generic]]:
        ...


@runtime_checkable
class VisualizationLayer(Protocol):
    """Convert model or simulation state into one visual layer."""

    def render(self, context: FrameContext) -> RGBFrame:
        ...


@runtime_checkable
class CameraRig(Protocol):
    """Sample a continuous camera trajectory at an absolute time."""

    def sample(self, time_seconds: float) -> Mapping[str, object]:
        ...


@runtime_checkable
class Transition(Protocol):
    """Map normalized transition progress to a continuous state."""

    @property
    def duration_seconds(self) -> float:
        ...

    def sample(self, progress: float) -> Mapping[str, object]:
        ...


@runtime_checkable
class AudioMotif(Protocol):
    """Render audio using absolute timeline time to preserve continuity."""

    def render(
        self,
        start_seconds: float,
        duration_seconds: float,
        sample_rate: int,
    ) -> NDArray[np.float32]:
        ...


@runtime_checkable
class RenderBackend(Protocol):
    """Backend adapter for Manim, PyVista/VTK, Blender or OpenGL."""

    def render_frame(
        self,
        layers: Sequence[VisualizationLayer],
        context: FrameContext,
    ) -> RGBFrame:
        ...


@runtime_checkable
class ValidationRule(Protocol):
    """Return an empty tuple when an artifact satisfies this quality gate."""

    def validate(self, artifact: object) -> tuple[str, ...]:
        ...
