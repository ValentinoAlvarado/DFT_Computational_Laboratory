import numpy as np
from manim import (
    DOWN,
    UP,
    Arrow,
    ComplexPlane,
    Create,
    LaggedStart,
    MathTex,
    Scene,
    TAU,
    Text,
    VGroup,
    Write,
)


class DFTOrthogonality(Scene):
    def construct(self):
        plane = ComplexPlane(
            x_range=[-1.5, 1.5, 0.5],
            y_range=[-1.5, 1.5, 0.5],
            background_line_style={"stroke_opacity": 0.35},
        )
        self.add(plane, Text("DFT roots of unity", font_size=34).to_edge(UP))
        vectors = VGroup()
        for n in range(8):
            endpoint = plane.n2p(np.exp(1j * TAU * n / 8))
            vectors.add(Arrow(plane.n2p(0), endpoint, buff=0, stroke_width=4))
        self.play(LaggedStart(*[Create(vector) for vector in vectors], lag_ratio=0.12))
        equation = MathTex(
            r"\sum_{n=0}^{N-1} e^{-j2\pi mn/N}=0,\quad m\not\equiv0\pmod N"
        ).to_edge(DOWN)
        self.play(Write(equation))
        self.wait(1)
