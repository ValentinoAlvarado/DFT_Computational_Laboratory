import numpy as np
import pytest

from dft_studio.cinema.typography import (
    EquationSpec,
    FrameCompositor,
    MathematicalGutter,
    TypographyPanelSpec,
)


def test_gutter_builds_math_panel_on_pure_black() -> None:
    gutter = MathematicalGutter()
    spec = TypographyPanelSpec(
        label="CAMPO COMPLEJO",
        equations=(EquationSpec(r"F(z)=z^2+1", 26),),
        notes=("Módulo y fase se codifican por separado.",),
    )

    panel = gutter.build(spec)

    assert panel.size == (640, 1080)
    assert panel.getpixel((0, 0)) == (0, 0, 0, 255)


def test_gutter_rejects_content_that_cannot_fit() -> None:
    gutter = MathematicalGutter()
    spec = TypographyPanelSpec(
        label="OVERFLOW",
        equations=(EquationSpec(r"F(z)=z", 26),),
        height=350,
    )

    with pytest.raises(ValueError, match="overflows vertically"):
        gutter.build(spec)


def test_frame_compositor_keeps_separator_black() -> None:
    gutter = MathematicalGutter()
    panel = gutter.build(
        TypographyPanelSpec(
            label="DFT",
            equations=(EquationSpec(r"X[k]=\sum_n x[n]e^{-i2\pi kn/N}", 20),),
        )
    )
    frame = np.full((1080, 1920, 3), 18, dtype=np.uint8)
    compositor = FrameCompositor(panel_width=640, separator_width=12)

    output = compositor.compose(frame, panel, "t=1.0 s")

    assert output.shape == frame.shape
    assert np.all(output[:, 640:652] == 0)
