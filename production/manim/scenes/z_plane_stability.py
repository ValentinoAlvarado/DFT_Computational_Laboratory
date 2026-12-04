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
    VGroup,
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
        inside_label = MathTex(r"|p_1|\approx0.75<1").scale(0.68).next_to(
            inside, DOWN, buff=0.16
        )
        self.play(FadeIn(inside), FadeIn(inside_label), run_time=2)
        self.wait(2)

        outside = Dot(plane.n2p(outside_value), color=RED)
        outside_label = MathTex(r"|p_2|\approx1.15>1").scale(0.68).next_to(
            outside, UP, buff=0.16
        )
        self.play(FadeIn(outside), FadeIn(outside_label), run_time=2)
        self.wait(2)

        self.play(
            FadeOut(
                VGroup(
                    plane,
                    unit_circle,
                    inside,
                    outside,
                    inside_label,
                    outside_label,
                    title,
                )
            ),
            run_time=1.5,
        )

        end_card = VGroup(
            Text("ESTABILIDAD BIBO", font_size=36, color=YELLOW),
            Text("La ROC debe contener el círculo unidad:", font_size=24),
            MathTex(r"\{z:|z|=1\}\subseteq\mathrm{ROC}").scale(0.95),
            Text("Para sistemas causales racionales:", font_size=23),
            MathTex(r"|p_i|<1\quad\forall i").scale(0.95),
            Text("Sin especificar la ROC, los polos no bastan.", font_size=21),
        ).arrange(DOWN, buff=0.20)
        end_card.scale_to_fit_width(12.2)
        self.play(FadeIn(end_card), run_time=2)
        self.wait(5)
