"""Manim scenes for V4.2 shots M5.1 and M5.2: ideal sampling and aliasing."""

from __future__ import annotations

import numpy as np
from manim import (
    BLUE,
    GREEN,
    ORANGE,
    PURPLE,
    TEAL,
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
    full_scale_sinusoid_sqnr_db,
    ideal_uniform_quantization_noise_power,
    quantization_step,
    sampled_cosine,
    spectral_replica_frequencies,
    uniform_midrise_quantize,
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



class V4_M5_3_QuantizationSQNRAndDTFTL2(Scene):
    """Show the SQNR model and distinguish continuous ℓ1 DTFT from ℓ2 classes."""

    def construct(self) -> None:
        title = Text("M5.3 | CUANTIZACIÓN, SQNR Y DTFT EN ℓ²", font_size=25, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))

        bits = 4
        full_scale = 2.0
        step = quantization_step(full_scale, bits)
        noise_power = ideal_uniform_quantization_noise_power(full_scale, bits)
        sqnr = full_scale_sinusoid_sqnr_db(bits)
        sampling_frequency = 40.0
        sample_indices = np.arange(0, 41)
        sample_times = sample_indices / sampling_frequency
        analogue = 0.5 * full_scale * np.sin(2 * np.pi * 5.0 * sample_times)
        quantized, _ = uniform_midrise_quantize(
            analogue, full_scale, bits
        )

        time_axes = Axes(
            x_range=[0, 1, 0.2],
            y_range=[-1.2, 1.2, 0.6],
            x_length=6.2,
            y_length=2.1,
            tips=False,
            axis_config={"include_numbers": False, "stroke_width": 1.2},
        ).move_to(np.array([-3.5, 1.05, 0]))
        dense_times = np.linspace(0, 1, 900)
        dense_values = 0.5 * full_scale * np.sin(2 * np.pi * 5.0 * dense_times)
        analogue_curve = _curve(time_axes, dense_times, dense_values, BLUE)
        quantized_stairs = VMobject()
        stair_points = []
        for index in range(len(sample_times) - 1):
            stair_points.extend(
                [
                    time_axes.c2p(float(sample_times[index]), float(quantized[index])),
                    time_axes.c2p(float(sample_times[index + 1]), float(quantized[index])),
                ]
            )
        quantized_stairs.set_points_as_corners(stair_points)
        quantized_stairs.set_stroke(ORANGE, width=2.5)
        sample_dots = VGroup(
            *[
                Dot(
                    time_axes.c2p(float(t), float(value)),
                    color=YELLOW,
                    radius=0.035,
                )
                for t, value in zip(sample_times, quantized, strict=True)
            ]
        )
        time_label = Text(
            f"{bits} bits · Δ={step:.4f} V · fₛ={sampling_frequency:.0f} Hz",
            font_size=15,
        ).move_to(np.array([-3.5, -0.35, 0]))

        l1_axes = Axes(
            x_range=[-np.pi, np.pi, np.pi],
            y_range=[0, 6.0, 1],
            x_length=5.7,
            y_length=1.8,
            tips=False,
            axis_config={"include_numbers": False, "stroke_width": 1.1},
        ).move_to(np.array([3.1, 1.0, 0]))
        l1_sequence = 0.7 ** np.abs(np.arange(-32, 33))
        l1_freq = np.linspace(-np.pi, np.pi, 450)
        l1_spectrum = np.array(
            [
                np.abs(
                    np.sum(
                        l1_sequence
                        * np.exp(-1j * l1_freq_value * np.arange(-32, 33))
                    )
                )
                for l1_freq_value in l1_freq
            ]
        )
        l1_curve = _curve(l1_axes, l1_freq, l1_spectrum, GREEN)
        l1_label = Text("ℓ¹: DTFT continua", font_size=15, color=GREEN)
        l1_label.move_to(np.array([3.1, 2.2, 0]))

        l2_axes = Axes(
            x_range=[0, 2 * np.pi, np.pi],
            y_range=[0, 25, 5],
            x_length=5.7,
            y_length=1.8,
            tips=False,
            axis_config={"include_numbers": False, "stroke_width": 1.1},
        ).move_to(np.array([3.1, -1.55, 0]))
        l2_frequency = np.linspace(0, 2 * np.pi, 500)
        l2_curves = VGroup()
        for count, color in [(32, TEAL), (256, ORANGE), (1024, PURPLE)]:
            indices = np.arange(count)
            sequence = 1.0 / (indices + 1.0) ** 0.75
            spectrum = np.array(
                [
                    np.abs(np.sum(sequence * np.exp(-1j * omega * indices)))
                    for omega in l2_frequency
                ]
            )
            l2_curves.add(_curve(l2_axes, l2_frequency, spectrum, color))
        l2_label = Text(
            "ℓ² \\ ℓ¹: sumas parciales; no implican continuidad puntual",
            font_size=13,
            color=ORANGE,
        ).move_to(np.array([3.1, -0.30, 0]))

        noise_power = ideal_uniform_quantization_noise_power(full_scale, bits)
        quantization_formula = MathTex(
            rf"\Delta=\frac{{V_{{\mathrm{{FSR}}}}}}{{2^B}}={step:.3f}\,\mathrm{{V}},"
            rf"\quad\sigma_e^2=\frac{{\Delta^2}}{{12}}={noise_power:.5f}\,\mathrm{{V}}^2"
        ).scale(0.48).move_to(np.array([-3.5, -1.25, 0]))
        sqnr_formula = MathTex(
            rf"\mathrm{{SQNR}}\approx6.02B+1.76={sqnr:.2f}\,\mathrm{{dB}}"
        ).scale(0.58).move_to(np.array([-3.5, -1.90, 0]))
        assumptions = Text(
            "Aproximación: seno a escala completa, sin sobrecarga",
            font_size=13,
            color=YELLOW,
        ).move_to(np.array([-3.5, -2.35, 0]))
        dtft_formula = MathTex(
            r"x\in\ell^1(\mathbb Z)\Rightarrow X(e^{i\Omega})\ \mathrm{continua}"
        ).scale(0.51).move_to(np.array([0, -2.92, 0]))
        l2_formula = MathTex(
            r"x\in\ell^2(\mathbb Z)\Rightarrow X\in L^2([-\pi,\pi]),"
            r"\quad\text{no necesariamente continua}"
        ).scale(0.51).move_to(np.array([0, -3.48, 0]))
        periodic_note = Text(
            "Una secuencia periódica no nula no pertenece a ℓ²(ℤ)",
            font_size=14,
            color=YELLOW,
        ).move_to(np.array([0, -3.90, 0]))

        self.play(Write(title), Create(time_axes), Create(analogue_curve), run_time=1.2)
        self.play(Create(quantized_stairs), FadeIn(sample_dots), FadeIn(time_label), run_time=1.2)
        self.play(
            Create(l1_axes), Create(l1_curve), FadeIn(l1_label),
            Create(l2_axes), Create(l2_curves), FadeIn(l2_label),
            run_time=1.8,
        )
        self.play(
            Write(quantization_formula), Write(sqnr_formula),
            FadeIn(assumptions), Write(dtft_formula), Write(l2_formula),
            FadeIn(periodic_note), run_time=1.5,
        )
        self.wait(0.8)
