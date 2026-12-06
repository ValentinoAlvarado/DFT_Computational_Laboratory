import numpy as np
import pytest

from dft_studio.cinema.models import FrameContext
from dft_studio.cinema.rendering import CompositionalShotRenderer, FrameRenderError


class SolidLayer:
    def render(self, context: FrameContext) -> np.ndarray:
        return np.zeros((context.resolution[1], context.resolution[0], 3), dtype=np.uint8)


class FakeBackend:
    def __init__(self, invalid: bool = False) -> None:
        self.invalid = invalid
        self.call_count = 0

    def render_frame(self, layers, context: FrameContext) -> np.ndarray:
        self.call_count += 1
        if self.invalid:
            return np.zeros((10, 10, 3), dtype=np.uint8)
        return layers[0].render(context)


def test_compositional_renderer_injects_backend_and_checks_frame_shape() -> None:
    backend = FakeBackend()
    renderer = CompositionalShotRenderer(backend)
    context = FrameContext(0, 0.0, 24, (128, 72))
    frame = renderer.render([SolidLayer()], context)

    assert backend.call_count == 1
    assert frame.shape == (72, 128, 3)
    assert frame.dtype == np.uint8


def test_compositional_renderer_rejects_wrong_backend_frame_shape() -> None:
    renderer = CompositionalShotRenderer(FakeBackend(invalid=True))
    context = FrameContext(0, 0.0, 24, (128, 72))

    with pytest.raises(FrameRenderError, match="expected"):
        renderer.render([SolidLayer()], context)


def test_compositional_renderer_requires_at_least_one_layer() -> None:
    renderer = CompositionalShotRenderer(FakeBackend())
    context = FrameContext(0, 0.0, 24, (128, 72))

    with pytest.raises(ValueError, match="At least one"):
        renderer.render([], context)
