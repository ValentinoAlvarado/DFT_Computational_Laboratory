import importlib

import numpy as np
import pytest

manim = pytest.importorskip("manim")
renderer = importlib.import_module("dft_studio.production.vector_only_manim")


def test_dense_vector_only_renderer_caps_manim_object_count():
    axes = manim.Axes(
        x_range=[-2, 2, 1],
        y_range=[-2, 2, 1],
        x_length=4,
        y_length=4,
        tips=False,
    )
    components = np.exp(1j * np.linspace(0.0, 9.0, 10_000))
    chain = renderer.build_vector_only_phasor_chain(axes, components, max_vectors=96)
    assert isinstance(chain, manim.VGroup)
    assert len(chain.submobjects) <= 2
