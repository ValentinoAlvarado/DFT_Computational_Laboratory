import numpy as np
from manim import BLUE, DOWN, UP, Axes, Create, MathTex, Scene, Text, Write

from dft_studio.experiments.moving_average_cascade import (
    run_moving_average_cascade_experiment,
)


class MovingAverageNotches(Scene):
    def construct(self):
        result = run_moving_average_cascade_experiment()
        magnitude = 20 * np.log10(np.maximum(np.abs(result.response), 1e-8))
        axes = Axes(
            x_range=[0, np.pi, np.pi / 4],
            y_range=[-100, 5, 20],
            x_length=10,
            y_length=4.5,
            tips=False,
            x_axis_config={"numbers_to_include": [0, np.pi / 2, np.pi]},
        ).shift(DOWN * 0.3)
        graph = axes.plot_line_graph(
            x_values=result.omega_rad_per_sample,
            y_values=magnitude,
            add_vertex_dots=False,
            line_color=BLUE,
        )
        title = Text("Moving-average FIR cascade", font_size=32).to_edge(UP)
        label = MathTex(r"H(z)=H_{L_1}(z)H_{L_2}(z)\cdots").to_edge(DOWN)
        self.add(title, axes)
        self.play(Create(graph), Write(label))
        self.wait(1)
