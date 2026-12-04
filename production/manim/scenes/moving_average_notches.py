import numpy as np
from manim import (
    BLUE,
    DOWN,
    UP,
    YELLOW,
    Axes,
    Create,
    DashedLine,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)

from dft_studio.experiments.moving_average_cascade import (
    run_moving_average_cascade_experiment,
)


class MovingAverageNotches(Scene):
    """Show the response and unit-circle notches of a generic FIR cascade."""

    def construct(self):
        result = run_moving_average_cascade_experiment()
        title = Text("FIR DE PROMEDIO MÓVIL EN CASCADA", font_size=34).to_edge(UP)
        definition = (
            MathTex(
                r"H_L(z)=\frac{1}{L}\sum_{n=0}^{L-1}z^{-n}"
                r"=\frac{1}{L}\frac{1-z^{-L}}{1-z^{-1}}"
            )
            .scale(0.76)
            .next_to(title, DOWN, buff=0.22)
        )
        self.play(Write(title), Write(definition), run_time=3)
        self.wait(3)
        self.play(FadeOut(definition))

        lengths = ", ".join(str(length) for length in result.stage_lengths)
        cascade = (
            MathTex(
                rf"H(z)=H_{{{result.stage_lengths[0]}}}(z)"
                rf"H_{{{result.stage_lengths[1]}}}(z)"
                rf"H_{{{result.stage_lengths[2]}}}(z)"
            )
            .scale(0.85)
            .next_to(title, DOWN, buff=0.22)
        )
        stage_note = Text(
            f"Longitudes de etapa: {lengths}",
            font_size=21,
        ).next_to(cascade, DOWN, buff=0.12)
        self.play(Write(cascade), FadeIn(stage_note))
        self.wait(2)
        self.play(FadeOut(cascade), FadeOut(stage_note))

        magnitude_db = 20 * np.log10(np.maximum(np.abs(result.response), 1e-8))
        axes = Axes(
            x_range=[0, np.pi, np.pi / 4],
            y_range=[-100, 5, 20],
            x_length=10.8,
            y_length=4.2,
            tips=False,
            x_axis_config={"include_numbers": True},
        ).shift(DOWN * 0.25)
        response_graph = axes.plot_line_graph(
            x_values=result.omega_rad_per_sample,
            y_values=magnitude_db,
            add_vertex_dots=False,
            line_color=BLUE,
        )
        self.play(Create(axes), Create(response_graph), run_time=4)

        notch_frequencies = [np.pi / 4, np.pi / 2, 3 * np.pi / 4, np.pi]
        markers = VGroup()
        for omega in notch_frequencies:
            marker = DashedLine(
                axes.c2p(omega, -98),
                axes.c2p(omega, -8),
                dash_length=0.08,
                color=YELLOW,
            )
            markers.add(marker)
        self.play(Create(markers), run_time=2)

        explanation = (
            Text(
                "Los ceros sobre el círculo unidad producen muescas en la respuesta.",
                font_size=20,
            )
            .to_edge(DOWN)
            .shift(UP * 0.28)
        )
        scope = Text(
            "Demostración sintética S1: no es el estimador adaptativo L-TPAS.",
            font_size=18,
        ).to_edge(DOWN)
        self.play(FadeIn(explanation), FadeIn(scope))
        self.wait(4)
