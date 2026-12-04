import numpy as np
from manim import (
    DOWN,
    UP,
    Arrow,
    Circle,
    ComplexPlane,
    Create,
    FadeIn,
    FadeOut,
    GrowArrow,
    LaggedStart,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)


class DFTOrthogonality(Scene):
    """Short visual derivation of the roots-of-unity orthogonality identity."""

    def construct(self):
        title = Text("ORTOGONALIDAD EN LA DFT", font_size=36).to_edge(UP)
        subtitle = Text(
            "Las raíces de la unidad forman un conjunto de fasores uniformes.",
            font_size=23,
        )
        self.play(Write(title), FadeIn(subtitle), run_time=2)
        self.wait(2)
        self.play(FadeOut(subtitle))

        plane = ComplexPlane(
            x_range=[-1.5, 1.5, 0.5],
            y_range=[-1.5, 1.5, 0.5],
            background_line_style={"stroke_opacity": 0.35},
        ).scale(0.9)
        origin = plane.n2p(0)
        unit_radius = np.linalg.norm(plane.n2p(1 + 0j) - origin)
        unit_circle = Circle(radius=unit_radius, color="#E5B94B").move_to(origin)

        vectors = VGroup(
            *[
                Arrow(
                    start=origin,
                    end=plane.n2p(np.exp(2j * np.pi * n / 8)),
                    buff=0,
                    stroke_width=4,
                    max_tip_length_to_length_ratio=0.16,
                )
                for n in range(8)
            ]
        )
        note = Text("Ocho fasores, separados por 45°", font_size=22).to_edge(DOWN)
        self.play(Create(plane), Create(unit_circle), run_time=2)
        self.play(
            LaggedStart(*[GrowArrow(vector) for vector in vectors], lag_ratio=0.12),
            run_time=4,
        )
        self.play(FadeIn(note))
        self.wait(2)

        identity = (
            MathTex(
                r"\sum_{n=0}^{N-1}e^{-j2\pi mn/N}=0",
                r"\qquad m\not\equiv0\pmod N",
            )
            .scale(0.78)
            .to_edge(DOWN)
        )
        self.play(FadeOut(note), Write(identity), run_time=2)
        explanation = Text(
            "La suma vectorial se cancela: esta es la ortogonalidad de las raíces.",
            font_size=21,
        ).next_to(identity, UP, buff=0.22)
        self.play(FadeIn(explanation))
        self.wait(3)
