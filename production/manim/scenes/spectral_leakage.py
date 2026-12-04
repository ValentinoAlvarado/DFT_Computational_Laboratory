import numpy as np
from manim import (
    BLUE,
    DOWN,
    GREEN,
    UP,
    YELLOW,
    Axes,
    Create,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)

from dft_studio.experiments.spectral_leakage import run_spectral_leakage_experiment


class SpectralLeakage(Scene):
    """Explain off-bin leakage, window comparison and zero-padding."""

    def construct(self):
        result = run_spectral_leakage_experiment()
        title = Text("FUGA ESPECTRAL Y ZERO-PADDING", font_size=34).to_edge(UP)
        self.play(Write(title))

        time_axes = Axes(
            x_range=[0, result.observation_time_s, result.observation_time_s / 5],
            y_range=[-1.2, 1.2, 0.6],
            x_length=10.8,
            y_length=3.2,
            tips=False,
        ).shift(DOWN * 0.25)
        time_graph = time_axes.plot_line_graph(
            x_values=result.time_s,
            y_values=result.signal,
            add_vertex_dots=False,
            line_color=BLUE,
        )
        time_note = Text(
            f"Registro sintético: N={result.sample_count}, "
            f"fs={result.sample_rate_hz:.0f} Hz, "
            f"Tobs={result.observation_time_s:.3f} s",
            font_size=21,
        ).to_edge(DOWN)
        self.play(Create(time_axes), Create(time_graph), FadeIn(time_note), run_time=3)
        self.wait(2)
        self.play(FadeOut(VGroup(time_axes, time_graph, time_note)))

        visible_bins = result.boxcar_frequency_hz <= 200.0
        visible_padded = result.padded_frequency_hz <= 200.0
        y_max = float(np.max(result.boxcar_magnitude[visible_bins])) * 1.15
        freq_axes = Axes(
            x_range=[0, 200, 25],
            y_range=[0, y_max, y_max / 4],
            x_length=10.8,
            y_length=4.0,
            tips=False,
            x_axis_config={"include_numbers": True},
        ).shift(DOWN * 0.15)

        rectangular = freq_axes.plot_line_graph(
            x_values=result.boxcar_frequency_hz[visible_bins],
            y_values=result.boxcar_magnitude[visible_bins],
            add_vertex_dots=True,
            line_color=BLUE,
        )
        hann = freq_axes.plot_line_graph(
            x_values=result.hann_frequency_hz[visible_bins],
            y_values=result.hann_magnitude[visible_bins],
            add_vertex_dots=True,
            line_color=GREEN,
        )
        legend = Text(
            "Rectangular: azul     Hann: verde",
            font_size=20,
        ).next_to(freq_axes, UP, buff=0.08)
        self.play(Create(freq_axes), Create(rectangular), FadeIn(legend), run_time=3)
        self.play(Create(hann), run_time=2)
        self.wait(2)

        padded = freq_axes.plot_line_graph(
            x_values=result.padded_frequency_hz[visible_padded][::4],
            y_values=result.padded_magnitude[visible_padded][::4],
            add_vertex_dots=False,
            line_color=YELLOW,
        )
        self.play(Create(padded), run_time=3)
        grid_note = (
            Text(
                f"Δf original = {result.original_bin_spacing_hz:.0f} Hz   |   "
                f"Δf con padding = {result.zero_padded_bin_spacing_hz:.0f} Hz",
                font_size=21,
            )
            .to_edge(DOWN)
            .shift(UP * 0.35)
        )
        interpretation = Text(
            "El padding densifica la malla; no aumenta Tobs ni la resolución física.",
            font_size=19,
        ).to_edge(DOWN)
        tone_note = (
            MathTex(rf"f_0={result.tone_frequency_hz:.0f}\,\mathrm{{Hz}}")
            .scale(0.7)
            .next_to(title, DOWN, buff=0.08)
        )
        self.play(FadeIn(tone_note), FadeIn(grid_note), FadeIn(interpretation))
        self.wait(4)
