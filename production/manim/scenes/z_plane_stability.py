from manim import (
    DOWN,
    GREEN,
    RED,
    UP,
    YELLOW,
    Circle,
    ComplexPlane,
    Dot,
    MathTex,
    Scene,
    Text,
    VGroup,
)


class ZPlaneStability(Scene):
    def construct(self):
        plane = ComplexPlane(
            x_range=[-1.5, 1.5, 0.5],
            y_range=[-1.5, 1.5, 0.5],
            background_line_style={"stroke_opacity": 0.35},
        )
        circle = Circle(radius=1.0, color=YELLOW).move_to(plane.n2p(0))
        inside = Dot(plane.n2p(0.72 + 0.2j), color=GREEN)
        outside = Dot(plane.n2p(1.12 + 0.25j), color=RED)
        title = Text("Z-plane: poles and unit circle", font_size=32).to_edge(UP)
        labels = VGroup(
            MathTex(r"|p|<1").next_to(inside, DOWN),
            MathTex(r"|p|>1").next_to(outside, UP),
        )
        self.add(plane, circle, inside, outside, labels, title)
        self.wait(2)
