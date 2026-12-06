"""Backend-agnostic renderer that composes independent visualization layers."""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from dft_studio.cinema.interfaces import RenderBackend, VisualizationLayer
from dft_studio.cinema.models import FrameContext


class FrameRenderError(RuntimeError):
    """Raised when a render backend violates its frame contract."""


class CompositionalShotRenderer:
    """Compose one frame from layers through an injected render backend.

    Mathematical models do not import VTK, Manim, Blender or OpenGL. The backend
    owns those dependencies and is replaceable through dependency injection.
    """

    def __init__(self, backend: RenderBackend) -> None:
        self._backend = backend

    def render(
        self,
        layers: Sequence[VisualizationLayer],
        context: FrameContext,
    ) -> np.ndarray:
        if not layers:
            raise ValueError("At least one visualization layer is required.")
        frame = self._backend.render_frame(layers, context)
        frame = np.asarray(frame)
        expected_height, expected_width = context.resolution[1], context.resolution[0]
        if frame.shape != (expected_height, expected_width, 3):
            raise FrameRenderError(
                f"Backend returned shape {frame.shape}; expected "
                f"{(expected_height, expected_width, 3)}."
            )
        if frame.dtype != np.uint8:
            raise FrameRenderError(f"Backend returned {frame.dtype}; expected uint8.")
        return frame
