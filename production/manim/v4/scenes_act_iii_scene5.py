"""Manim scenes for V4.2 shots M5.1 and M5.2: ideal sampling and aliasing."""

from __future__ import annotations

import numpy as np
from manim import (
    BLUE,
    GREEN,
    ORANGE,
    TEAL,
    WHITE,
    YELLOW,
    Axes,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    Line,
    MathTex,
    Polygon,
    Scene,
    Text,
    VGroup,
    VMobject,
    Write,
)

from production.manim.v4.models import (
    alias_frequency,
    sampled_cosine,
    spectral_replica_frequencies,
)


def _curve(axes: Axes, xs: np.ndarray, ys: np.ndarray, color=BLUE) -> VMobject:
    points = [axes.c2p(float(x), float(y)) for x, y in zip(xs, ys, strict=True)]
    curve = VMobject()
    curve.set_points_as_corners(points)
    curve.set_stroke(color=color, width=2.8)
    return curve


class V4_M5_1_DiracSamplingComb(Scene):
    """Show weighted impulse samples in time and periodic spectral replicas."""

    def construct(self) -> None:
        title = Text("M5.1 | PEINE DE DIRAC Y REPLICACIÓN ESPECTRAL", font_size=24, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))

        fs = 4.0
        ts = 1.0 / fs
        time_values = np.linspace(-1.5, 1.5, 1200)
        signal = (
            np.cos(2 * np.pi * 0.7 * time_values)
            + 0.5 * np.cos(2 * np.pi * 1.2 * time_values)
        )
        time_axes = Axes(
            x_range=[-1.5, 1.5, 0.5],
            y_range=[-1.7, 1.7, 1],
            x_length=10.2,
            y_length=2.0,
            tips=False,
            axis_config={"include_numbers": False},
        ).move_to(np.array([0, 1.08, 0]))
        time_curve = _curve(time_axes, time_values, signal, BLUE)
        sample_indices = np.arange(-6, 7)
        sample_times = sample_indices * ts
        sample_values = sampled_cosine(sample_indices, 0.7, fs) + 0.5 * sampled_cosine(
            sample_indices, 1.2, fs
        )
        sample_stems = VGroup(
            *[
                Line(
                    time_axes.c2p(float(t), 0),
                    time_axes.c2p(float(t), float(value)),
                    color=YELLOW,
                    stroke_width=2,
                )
                for t, value in zip(sample_times, sample_values, strict=True)
            ]
        )
        sample_dots = VGroup(
            *[
                Dot(time_axes.c2p(float(t), float(value)), color=YELLOW, radius=0.045)
                for t, value in zip(sample_times, sample_values, strict=True)
            ]
        )
        time_label = Text(
            f"Señal continua y muestras ponderadas; Tₛ = {ts:.2f} s, fₛ = {fs:.1f} Hz",
            font_size=16,
        ).move_to(np.array([0, -0.14, 0]))

        frequency_axes = Axes(
            x_range=[-10, 10, 2],
            y_range=[0, 2.2, 1],
            x_length=10.2,
            y_length=1.75,
            tips=False,
            axis_config={"include_numbers": False},
        ).move_to(np.array([0, -1.52, 0]))
        base_frequencies = np.array([-1.2, -0.7, 0.7, 1.2])
        amplitudes = np.array([0.25, 0.5, 0.5, 0.25])
        replicas = spectral_replica_frequencies(
            base_frequencies, fs, np.arange(-2, 3)
        )
        frequency_stems = VGroup()
        frequency_dots = VGroup()
        for replica_index, row in enumerate(replicas):
            for frequency, amplitude in zip(row, amplitudes, strict=True):
                height = float(amplitude / ts)
                frequency_stems.add(
                    Line(
                        frequency_axes.c2p(float(frequency), 0),
                        frequency_axes.c2p(float(frequency), height),
                        color=TEAL if replica_index == 2 else GREEN,
                        stroke_width=2,
                    )
                )
                frequency_dots.add(
                    Dot(
                        frequency_axes.c2p(float(frequency), height),
                        color=TEAL if replica_index == 2 else GREEN,
                        radius=0.035,
                    )
                )
        frequency_label = Text(
            "Réplicas espectrales en f (Hz), separadas por fₛ",
            font_size=16,
            color=TEAL,
        ).move_to(np.array([0, -2.62, 0]))
        formulas = MathTex(
            r"s(t)=\sum_{n\in\mathbb Z}\delta(t-nT_s),"
            r"\quad\mathcal F\{s\}(\omega)=\frac{2\pi}{T_s}"
            r"\sum_{k\in\mathbb Z}\delta(\omega-k\omega_s)"
        ).scale(0.48).move_to(np.array([0, -3.12, 0]))
        replicas_formula = MathTex(
            r"X_s(\omega)=\frac{1}{T_s}\sum_{k\in\mathbb Z}X(\omega-k\omega_s)"
        ).scale(0.54).move_to(np.array([0, -3.48, 0]))

        self.play(Write(title), Create(time_axes), Create(time_curve), run_time=1.4)
        self.play(
            Create(sample_stems), FadeIn(sample_dots), FadeIn(time_label),
            run_time=1.1,
        )
        self.play(
            Create(frequency_axes), Create(frequency_stems), FadeIn(frequency_dots),
            FadeIn(frequency_label), run_time=1.8,
        )
        self.play(Write(formulas), Write(replicas_formula), run_time=1.0)
        self.wait(0.8)


class V4_M5_2_AliasingAndReconstruction(Scene):
    """Show 7 kHz and 3 kHz cosines sharing samples at a 10 kHz rate."""

    def construct(self) -> None:
        title = Text("M5.2 | ALIASING Y RECONSTRUCCIÓN", font_size=25, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))

        fs = 10_000.0
        input_frequency = 7_000.0
        alias = alias_frequency(input_frequency, fs)
        sample_indices = np.arange(0, 11)
        sample_times_ms = sample_indices * 1000.0 / fs
        sample_values = sampled_cosine(sample_indices, input_frequency, fs)

        time_axis = Axes(
            x_range=[0, 1, 0.2],
            y_range=[-1.25, 1.25, 1],
            x_length=10.1,
            y_length=2.3,
            tips=False,
            axis_config={"include_numbers": False},
        ).move_to(np.array([0, 0.95, 0]))
        dense_ms = np.linspace(0, 1, 1200)
        dense_s = dense_ms / 1000.0
        original = np.cos(2 * np.pi * input_frequency * dense_s)
        alias_curve = np.cos(2 * np.pi * alias * dense_s)
        original_curve = _curve(time_axis, dense_ms, original, BLUE)
        alias_time_curve = _curve(time_axis, dense_ms, alias_curve, ORANGE)
        sample_stems = VGroup(
            *[
                Line(
                    time_axis.c2p(float(t), 0),
                    time_axis.c2p(float(t), float(value)),
                    color=YELLOW,
                    stroke_width=1.8,
                )
                for t, value in zip(sample_times_ms, sample_values, strict=True)
            ]
        )
        sample_dots = VGroup(
            *[
                Dot(time_axis.c2p(float(t), float(value)), color=YELLOW, radius=0.05)
                for t, value in zip(sample_times_ms, sample_values, strict=True)
            ]
        )
        time_note = Text(
            "Las muestras discretas coinciden exactamente para ambos tonos",
            font_size=16,
            color=YELLOW,
        ).move_to(np.array([0, -0.48, 0]))

        frequency_axes = Axes(
            x_range=[0, 10, 2],
            y_range=[0, 1.3, 0.5],
            x_length=10.1,
            y_length=1.65,
            tips=False,
            axis_config={"include_numbers": False},
        ).move_to(np.array([0, -1.95, 0]))
        passband = Polygon(
            frequency_axes.c2p(0, 0),
            frequency_axes.c2p(5, 0),
            frequency_axes.c2p(5, 1.22),
            frequency_axes.c2p(0, 1.22),
            stroke_opacity=0,
            fill_color=TEAL,
            fill_opacity=0.12,
        )
        alias_stem = Line(
            frequency_axes.c2p(alias / 1000.0, 0),
            frequency_axes.c2p(alias / 1000.0, 1),
            color=ORANGE,
            stroke_width=5,
        )
        original_stem = Line(
            frequency_axes.c2p(input_frequency / 1000.0, 0),
            frequency_axes.c2p(input_frequency / 1000.0, 1),
            color=BLUE,
            stroke_width=5,
        )
        nyquist_line = DashedLine(
            frequency_axes.c2p(5, 0),
            frequency_axes.c2p(5, 1.2),
            color=YELLOW,
            dash_length=0.10,
        )
        frequency_note = Text(
            "Nyquist: 5 kHz  |  filtro analógico anti-alias antes del ADC",
            font_size=16,
        ).move_to(np.array([0, -2.72, 0]))

        alias_formula = MathTex(
            r"f_a=|f_0-f_s|=|7-10|=3\;\mathrm{kHz},"
            r"\qquad f_s=10\;\mathrm{kHz}<2f_0"
        ).scale(0.56).move_to(np.array([0, -3.12, 0]))
        sinc_formula = MathTex(
            r"x_{\mathrm{rec}}(t)=\sum_{n\in\mathbb Z}x[n]"
            r"\,\mathrm{sinc}\!\left(\frac{t-nT_s}{T_s}\right)"
        ).scale(0.52).move_to(np.array([0, -3.54, 0]))

        self.play(
            Write(title), Create(time_axis), Create(original_curve),
            Create(alias_time_curve), run_time=1.4,
        )
        self.play(
            Create(sample_stems), FadeIn(sample_dots), FadeIn(time_note),
            run_time=1.0,
        )
        self.play(
            Create(frequency_axes), FadeIn(passband), Create(alias_stem),
            Create(original_stem), Create(nyquist_line), FadeIn(frequency_note),
            run_time=1.4,
        )
        self.play(Write(alias_formula), Write(sinc_formula), run_time=1.0)
        self.wait(0.8)
