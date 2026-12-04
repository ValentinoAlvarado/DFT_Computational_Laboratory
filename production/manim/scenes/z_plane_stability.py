import numpy as np
from manim import (
    DOWN,
    GREEN,
    RED,
    UP,
    YELLOW,
    Circle,
    ComplexPlane,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    Write,
)


class ZPlaneStability(Scene):
    """Explain why pole locations must be interpreted together with the ROC."""

    def construct(self):
        title = Text("PLANO Z: POLOS, CÍRCULO UNIDAD Y ROC", font_size=33).to_edge(UP)
        subtitle = Text(
            "La posición de los polos se interpreta junto con la región de convergencia.",
            font_size=21,
        ).next_to(title, DOWN, buff=0.12)
        self.play(Write(title), FadeIn(subtitle), run_time=2)
        self.wait(2)
        self.play(FadeOut(subtitle))

        plane = (
            ComplexPlane(
                x_range=[-1.5, 1.5, 0.5],
                y_range=[-1.5, 1.5, 0.5],
                background_line_style={"stroke_opacity": 0.35},
            )
            .scale(0.82)
            .shift(UP * 0.1)
        )
        origin = plane.n2p(0)
        radius = np.linalg.norm(plane.n2p(1 + 0j) - origin)
        unit_circle = Circle(radius=radius, color=YELLOW).move_to(origin)
        self.play(Create(plane), Create(unit_circle), run_time=2)

        inside_value = 0.72 + 0.20j
        outside_value = 1.12 + 0.25j
        inside = Dot(plane.n2p(inside_value), color=GREEN)
        inside_label = MathTex(r"|p_1|\approx0.75<1").scale(0.68).next_to(inside, DOWN, buff=0.16)
        self.play(FadeIn(inside), FadeIn(inside_label), run_time=2)
        self.wait(2)

        outside = Dot(plane.n2p(outside_value), color=RED)
        outside_label = MathTex(r"|p_2|\approx1.15>1").scale(0.68).next_to(outside, UP, buff=0.16)
        self.play(FadeIn(outside), FadeIn(outside_label), run_time=2)
        self.wait(2)
        self.play(FadeOut(inside_label), FadeOut(outside_label))

        roc_rule = (
            MathTex(r"\text{Estabilidad BIBO: la ROC debe contener }|z|=1")
            .scale(0.72)
            .to_edge(DOWN)
            .shift(UP * 0.48)
        )
        causal_rule = (
            MathTex(r"\text{Para sistemas causales racionales: }|p_i|<1\quad\forall i")
            .scale(0.72)
            .next_to(roc_rule, UP, buff=0.22)
        )
        caveat = Text(
            "Sin especificar la ROC, los polos por sí solos no determinan la estabilidad.",
            font_size=19,
        ).to_edge(DOWN)
        self.play(Write(roc_rule), Write(causal_rule), FadeIn(caveat), run_time=3)
        self.wait(4)
