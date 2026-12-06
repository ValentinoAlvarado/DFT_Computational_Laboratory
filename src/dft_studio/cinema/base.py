"""Abstract base classes for reusable, composable film components."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence

from dft_studio.cinema.interfaces import VisualizationLayer
from dft_studio.cinema.models import FrameContext, ShotSpec


class BaseShot(ABC):
    """Template for a shot composed from independent visual layers."""

    @property
    @abstractmethod
    def spec(self) -> ShotSpec:
        """Return the immutable specification of this shot."""

    @abstractmethod
    def build_layers(self) -> Sequence[VisualizationLayer]:
        """Create or retrieve the layers needed by this shot."""

    @abstractmethod
    def update(self, context: FrameContext) -> None:
        """Update simulation and animation state for an absolute frame."""

    def validate_configuration(self) -> tuple[str, ...]:
        """Override to add shot-specific scientific preflight checks."""
        return ()


class BaseTransition(ABC):
    """Polymorphic base for transformations between mathematical domains."""

    def __init__(self, duration_seconds: float) -> None:
        if duration_seconds <= 0:
            raise ValueError("Transition duration must be positive.")
        self._duration_seconds = float(duration_seconds)

    @property
    def duration_seconds(self) -> float:
        return self._duration_seconds

    @abstractmethod
    def sample(self, progress: float) -> dict[str, object]:
        """Return interpolated state for progress in [0, 1]."""

    @staticmethod
    def clamp_progress(progress: float) -> float:
        return min(1.0, max(0.0, float(progress)))
