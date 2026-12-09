"""Manim scenes for V4.3 shots M2.3 and M2.5."""

from __future__ import annotations

import numpy as np
from manim import (
    BLUE,
    GREEN,
    ORANGE,
    PURPLE,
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
    Rectangle,
    Scene,
    Text,
    VGroup,
    VMobject,
    Write,
)

from production.manim.v4.models import (
    complex_harmonic_ellipse_parameters,
    complex_harmonic_pair,
    fourier_parseval_period_energy,
    resistor_period_energy_and_mean_power,
)


def _complex_curve(axes: Axes, points: np.ndarray, color) -> VMobject:
    curve = VMobject()
    mapped = [axes.c2p(float(point.real), float(point.imag)) for point in points]
    curve.set_points_as_corners(mapped)
    curve.set_stroke(color=color, width=3)
    return curve


class V4_M2_3_BesselParsevalPower(Scene):
    """Show Bessel partial sums and distinguish period energy from mean power."""

    def construct(self) -> None:
        title = Text("M2.3 | BESSEL, PARSEVAL Y POTENCIA ELÉCTRICA", font_size=25, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))

        period = 2.0
        resistance = 10.0
        coefficients = {
            -2: 0.5 + 0.0j,
            -1: 1.5 + 0.0j,
            0: 2.0 + 0.0j,
            1: 1.5 + 0.0j,
            2: 0.5 + 0.0j,
        }
        total_period_energy = fourier_parseval_period_energy(coefficients, period)
        resistor_energy, mean_power = resistor_period_energy_and_mean_power(
            coefficients, period, resistance
        )
        mean_square = total_period_energy / period

        axes = Axes(
            x_range=[-2, 2, 1],
            y_range=[0, 5.0, 1.0],
            x_length=8.0,
            y_length=2.4,
            tips=False,
            axis_config={"include_numbers": True, "font_size": 15},
        ).move_to(np.array([-0.7, 0.65, 0]))

        frequencies = [-2, -1, 0, 1, 2]
        heights = [abs(coefficients[k]) ** 2 for k in frequencies]
        bars = VGroup()
        labels = VGroup()
        cumulative = 0.0
        cumulative_points = []
        for harmonic, height in zip(frequencies, heights, strict=True):
            left = axes.c2p(harmonic - 0.28, 0)
            right = axes.c2p(harmonic + 0.28, height)
            bar = Rectangle(
                width=right[0] - left[0],
                height=right[1] - left[1],
                stroke_color=WHITE,
                stroke_width=1,
                fill_color=TEAL if harmonic else YELLOW,
                fill_opacity=0.85,
            ).move_to((left + right) / 2)
            bars.add(bar)
            labels.add(
                MathTex(fr"|c_{{{harmonic}}}|^2").scale(0.36).next_to(bar, np.array([0, 1, 0]), buff=0.06)
            )
            cumulative += height
            cumulative_points.append(cumulative)

        bessel_progress = MathTex(
            r"N=0:\ 4.00",
            r"\quad N=1:\ 8.50",
            r"\quad N=2:\ 9.00",
            r"\quad\leq\ 9.00"
        ).scale(0.54).move_to(np.array([0, -1.28, 0]))
        partial_formula = MathTex(
            r"\sum_{|n|\leq N}|c_n|^2"
            r"\leq\frac{1}{T_0}\int_0^{T_0}|x(t)|^2\,dt"
        ).scale(0.55).move_to(np.array([0, -1.92, 0]))
        parseval_formula = MathTex(
            r"E_{T_0}=T_0\sum_{n\in\mathbb Z}|c_n|^2"
            r"\qquad P_x=\sum_{n\in\mathbb Z}|c_n|^2"
        ).scale(0.52).move_to(np.array([0, -2.42, 0]))

        resistor_box = Rectangle(
            width=1.0, height=0.55, color=ORANGE, fill_opacity=0.08
        ).move_to(np.array([-4.1, -2.85, 0]))
        resistor_label = MathTex("R=10\\,\\Omega").scale(0.50).next_to(
            resistor_box, np.array([0, -1, 0]), buff=0.08
        )
        source_line = Line(
            np.array([-5.0, -2.85, 0]),
            np.array([-4.6, -2.85, 0]),
            color=ORANGE,
            stroke_width=3,
        )
        load_line = Line(
            np.array([-3.6, -2.85, 0]),
            np.array([-3.0, -2.85, 0]),
            color=ORANGE,
            stroke_width=3,
        )
        electrical_energy = MathTex(
            rf"E_R(T_0)=\frac{{1}}{{R}}\int_0^{{T_0}}|v(t)|^2dt"
            rf"=\frac{{T_0}}{{R}}\sum|c_n|^2={resistor_energy:.2f}\,\mathrm{{J}}"
        ).scale(0.52).move_to(np.array([1.4, -2.55, 0]))
        electrical_power = MathTex(
            rf"P_R=\frac{{E_R(T_0)}}{{T_0}}"
            rf"=\frac{{1}}{{R}}\sum|c_n|^2={mean_power:.2f}\,\mathrm{{W}}"
        ).scale(0.56).move_to(np.array([1.4, -3.25, 0]))
        note = Text(
            "Energía por período [J] ≠ potencia media [W]",
            color=YELLOW,
            font_size=16,
        ).move_to(np.array([1.4, -3.75, 0]))

        self.play(Write(title), Create(axes), run_time=0.9)
        self.play(
            *[Create(bar) for bar in bars],
            *[FadeIn(label) for label in labels],
            run_time=1.3,
        )
        self.play(Write(bessel_progress), Write(partial_formula), Write(parseval_formula), run_time=1.2)
        self.play(
            FadeIn(bessel_progress), Write(partial_formula), Write(parseval_formula),
            Create(source_line), Create(resistor_box), Create(load_line),
            FadeIn(resistor_label), Write(electrical_energy),
            Write(electrical_power), FadeIn(note),
            run_time=1.5,
        )
        self.wait(0.8)


class V4_M2_5_ComplexEllipsePairs(Scene):
    """Contrast a proper ellipse, a rotated segment and a Hermitian real pair."""

    def construct(self) -> None:
        title = Text("M2.5 | PARES ARMÓNICOS Y ELIPSES EN ℂ", font_size=26, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))

        phase_plus = np.deg2rad(30.0)
        phase_minus = np.deg2rad(-10.0)
        proper_positive = 2.0 * np.exp(1j * phase_plus)
        proper_negative = 0.8 * np.exp(1j * phase_minus)
        segment_positive = 1.4 * np.exp(1j * np.deg2rad(55.0))
        segment_negative = 1.4 * np.exp(1j * np.deg2rad(-5.0))
        hermitian_positive = 1.2 * np.exp(1j * np.deg2rad(35.0))
        hermitian_negative = np.conjugate(hermitian_positive)

        pairs = [
            (
                "Elipse no degenerada",
                proper_positive,
                proper_negative,
                BLUE,
                "a=2.8, b=1.2; giro antihorario",
            ),
            (
                "Magnitudes iguales",
                segment_positive,
                segment_negative,
                ORANGE,
                "a=2.8, b=0; segmento rotado",
            ),
            (
                "Simetría hermítica",
                hermitian_positive,
                hermitian_negative,
                GREEN,
                "c_{-1}=\\overline{c_1}; eje real",
            ),
        ]
        panels = VGroup()
        formulas = VGroup()
        times = np.linspace(0.0, 2 * np.pi, 700)
        for index, (label, c_plus, c_minus, color, note_text) in enumerate(pairs):
            center_x = -4.15 + index * 4.15
            axes = Axes(
                x_range=[-3.2, 3.2, 2],
                y_range=[-3.0, 3.0, 2],
                x_length=3.55,
                y_length=2.25,
                tips=False,
                axis_config={"include_numbers": False, "stroke_width": 1.1},
            ).move_to(np.array([center_x, 0.1, 0]))
            values = complex_harmonic_pair(times, c_plus, c_minus)
            curve = _complex_curve(axes, values, color)
            a, b, theta, _direction = complex_harmonic_ellipse_parameters(c_plus, c_minus)
            heading = Text(label, font_size=16, weight="BOLD", color=color)
            heading.move_to(np.array([center_x, 1.65, 0]))
            detail = Text(note_text, font_size=13, color=WHITE)
            detail.move_to(np.array([center_x, -1.55, 0]))
            orientation = MathTex(
                rf"a={a:.1f},\quad b={b:.1f},\quad\theta={np.rad2deg(theta):.1f}^\circ"
            ).scale(0.40).move_to(np.array([center_x, -2.05, 0]))
            panels.add(VGroup(axes, curve, heading, detail))
            formulas.add(orientation)

        general_formula = MathTex(
            r"\gamma_k(t)=c_{+k}e^{ik\omega_0t}+c_{-k}e^{-ik\omega_0t},"
            r"\quad a_k=|c_{+k}|+|c_{-k}|,"
            r"\quad b_k=\big||c_{+k}|-|c_{-k}|\big|"
        ).scale(0.53).move_to(np.array([0, -2.85, 0]))
        angle_formula = MathTex(
            r"\theta_k=\frac{\arg(c_{+k})+\arg(c_{-k})}{2}"
        ).scale(0.60).move_to(np.array([0, -3.50, 0]))

        self.play(Write(title), run_time=0.7)
        for panel in panels:
            self.play(Create(panel[0]), Create(panel[1]), FadeIn(panel[2]), FadeIn(panel[3]), run_time=1.0)
        self.play(*[Write(item) for item in formulas], run_time=0.8)
        self.play(Write(general_formula), Write(angle_formula), run_time=1.1)
        self.wait(0.8)
