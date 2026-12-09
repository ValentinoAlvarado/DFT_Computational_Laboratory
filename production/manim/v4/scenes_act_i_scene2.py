"""Manim scenes for V4.2 shots M2.1 and M2.2."""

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
    Arrow,
    Axes,
    ComplexPlane,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    Line,
    MathTex,
    ParametricFunction,
    Polygon,
    Scene,
    Text,
    ValueTracker,
    VGroup,
    VMobject,
    Write,
    always_redraw,
    linear,
)

from production.manim.v4.models import (
    causal_exponential_inner_product,
    causal_exponential_norms,
    fourier_phasor_chain_points,
    sinc_squared_integral,
)


def _curve(axes: Axes, xs: np.ndarray, ys: np.ndarray, color=BLUE) -> VMobject:
    points = [axes.c2p(float(x), float(y)) for x, y in zip(xs, ys, strict=True)]
    curve = VMobject()
    curve.set_points_as_corners(points)
    curve.set_stroke(color=color, width=2.6)
    return curve


def _area(axes: Axes, xs: np.ndarray, ys: np.ndarray, color) -> Polygon:
    points = [axes.c2p(float(xs[0]), 0.0)]
    points.extend(
        axes.c2p(float(x), float(y)) for x, y in zip(xs, ys, strict=True)
    )
    points.append(axes.c2p(float(xs[-1]), 0.0))
    return Polygon(*points, stroke_opacity=0, fill_color=color, fill_opacity=0.13)


class V4_M2_1_L1_L2Spaces(Scene):
    """Compare absolute and squared magnitudes, then state exact norm classes."""

    def construct(self) -> None:
        title = Text("M2.1 | ESPACIOS L¹ Y L²", font_size=27, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))
        xs = np.linspace(-5.0, 5.0, 600)
        panels = [
            ("Exponencial causal", np.where(xs >= 0, np.exp(-xs), 0.0)),
            ("sinc(t) = sen(t)/t", np.sinc(xs / np.pi)),
            ("Coseno eterno", np.cos(xs)),
        ]
        positions = [-4.35, 0.0, 4.35]
        axes_group = VGroup()
        curves_group = VGroup()
        panel_labels = VGroup()
        norm_labels = VGroup()

        for (name, signal), x_pos in zip(panels, positions, strict=True):
            heading = Text(name, font_size=18, weight="BOLD")
            heading.move_to(np.array([x_pos, 2.05, 0]))
            axes = Axes(
                x_range=[-5, 5, 5],
                y_range=[0, 1.15, 0.5],
                x_length=3.6,
                y_length=1.55,
                tips=False,
                axis_config={"include_numbers": False, "stroke_width": 1.4},
            ).move_to(np.array([x_pos, 0.72, 0]))
            absolute_signal = np.abs(signal)
            squared_signal = absolute_signal**2
            magnitude_area = _area(axes, xs, absolute_signal, BLUE)
            squared_area = _area(axes, xs, squared_signal, GREEN)
            magnitude = _curve(axes, xs, absolute_signal, BLUE)
            magnitude_squared = _curve(axes, xs, squared_signal, GREEN)
            heading_legend = VGroup(
                Line(
                    np.array([x_pos - 1.35, -0.32, 0]),
                    np.array([x_pos - 0.95, -0.32, 0]),
                    color=BLUE,
                    stroke_width=3,
                ),
                Text("|x(t)|", font_size=13).move_to(np.array([x_pos - 0.62, -0.32, 0])),
                Line(
                    np.array([x_pos + 0.12, -0.32, 0]),
                    np.array([x_pos + 0.52, -0.32, 0]),
                    color=GREEN,
                    stroke_width=3,
                ),
                Text("|x(t)|²", font_size=13).move_to(np.array([x_pos + 0.88, -0.32, 0])),
            )
            panel_labels.add(heading)
            axes_group.add(axes)
            curves_group.add(
                VGroup(
                    magnitude_area, squared_area, magnitude,
                    magnitude_squared, heading_legend,
                )
            )

        exp_l1, exp_l2_squared = causal_exponential_norms(1.0)
        inner_product = causal_exponential_inner_product(1.0, 2.0)
        sinc_l2_squared = sinc_squared_integral()

        norm_labels.add(
            MathTex(
                rf"\|e^{{-t}}u(t)\|_1={exp_l1:.1f},"
                rf"\quad\|e^{{-t}}u(t)\|_2^2={exp_l2_squared:.1f}"
            ).scale(0.49).move_to(np.array([-4.25, -1.18, 0])),
            MathTex(
                r"\mathrm{sinc}\in L^2,\quad\mathrm{sinc}\notin L^1"
            ).scale(0.48).move_to(np.array([0, -1.18, 0])),
            MathTex(
                r"\cos(\omega_0t)\notin L^1,\quad\cos(\omega_0t)\notin L^2"
            ).scale(0.44).move_to(np.array([4.25, -1.18, 0])),
        )
        hilbert = MathTex(
            r"\langle x,y\rangle=\int_{\mathbb R}x(t)\overline{y(t)}\,dt,"
            r"\qquad |\langle x,y\rangle|\leq\|x\|_2\|y\|_2"
        ).scale(0.57).move_to(np.array([0, -2.18, 0]))
        exact_note = MathTex(
            rf"\|\mathrm{{sinc}}\|_2^2=\pi\approx{sinc_l2_squared:.3f},"
            rf"\quad\langle e^{{-t}}u,e^{{-2t}}u\rangle={inner_product:.3f}"
        ).scale(0.56).move_to(np.array([0, -2.86, 0]))
        l1_l2_note = Text(
            "L¹: integrabilidad absoluta     |     L²: energía finita y estructura de Hilbert",
            font_size=16,
            color=YELLOW,
        ).move_to(np.array([0, -3.48, 0]))

        self.play(Write(title), run_time=0.6)
        self.play(FadeIn(panel_labels), Create(axes_group), run_time=1.1)
        self.play(
            *[FadeIn(group[0]) for group in curves_group],
            *[FadeIn(group[1]) for group in curves_group],
            *[Create(group[2]) for group in curves_group],
            *[Create(group[3]) for group in curves_group],
            *[FadeIn(group[4]) for group in curves_group],
            run_time=2.2,
        )
        self.play(
            *[Write(label) for label in norm_labels],
            Write(hilbert),
            Write(exact_note),
            FadeIn(l1_l2_note),
            run_time=1.5,
        )
        self.wait(0.8)


class V4_M2_2_OrthogonalProjection(Scene):
    """Show best approximation as the orthogonal projection onto V_N."""

    def construct(self) -> None:
        title = Text("M2.2 | PROYECCIÓN ORTOGONAL ÓPTIMA", font_size=26, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))

        origin = np.array([-2.7, -1.15, 0])
        foot = np.array([1.1, -1.15, 0])
        signal_point = np.array([1.1, 1.35, 0])
        subspace = Line(
            np.array([-3.7, -1.15, 0]),
            np.array([3.7, -1.15, 0]),
            color=TEAL,
            stroke_width=5,
        )
        x_vector = Arrow(origin, signal_point, buff=0, color=BLUE, stroke_width=5)
        projection = Arrow(origin, foot, buff=0, color=GREEN, stroke_width=5)
        residual = Arrow(foot, signal_point, buff=0, color=ORANGE, stroke_width=5)
        x_dot = Dot(signal_point, color=BLUE, radius=0.08)
        foot_dot = Dot(foot, color=GREEN, radius=0.08)
        origin_dot = Dot(origin, color=WHITE, radius=0.06)
        corner = VGroup(
            Line(
                foot + np.array([-0.22, 0, 0]),
                foot + np.array([-0.22, 0.22, 0]),
                color=ORANGE,
                stroke_width=2,
            ),
            Line(
                foot + np.array([-0.22, 0.22, 0]),
                foot + np.array([0, 0.22, 0]),
                color=ORANGE,
                stroke_width=2,
            ),
        )

        tracker = ValueTracker(-1.2)
        candidate_dot = always_redraw(
            lambda: Dot(np.array([tracker.get_value(), -1.15, 0]), color=PURPLE, radius=0.075)
        )
        candidate_line = always_redraw(
            lambda: DashedLine(
                signal_point,
                np.array([tracker.get_value(), -1.15, 0]),
                color=PURPLE,
                stroke_width=2.5,
                dash_length=0.10,
            )
        )
        candidate_label = always_redraw(
            lambda: MathTex(r"v\in V_N").scale(0.58).next_to(
                candidate_dot, np.array([0, -1, 0])
            )
        )
        distance_label = always_redraw(
            lambda: Text(
                f"||x-v|| = {np.sqrt((1.1 - tracker.get_value())**2 + 2.5**2):.3f}",
                font_size=18,
                color=PURPLE,
            ).move_to(np.array([2.3, 2.05, 0]))
        )

        labels = VGroup(
            MathTex(r"V_N").scale(0.7).move_to(np.array([3.35, -0.78, 0])),
            MathTex(r"x").scale(0.75).next_to(x_dot, np.array([0.35, 0.25, 0])),
            MathTex(r"S_N=P_{V_N}x").scale(0.58).next_to(foot_dot, np.array([0, -1, 0])),
            MathTex(r"r_N=x-S_N\perp V_N").scale(0.60).next_to(residual, np.array([1, 0, 0])),
            MathTex(r"\langle r_N,\phi_m\rangle=0").scale(0.62).move_to(np.array([-2.8, 2.05, 0])),
        )
        pythagoras = MathTex(
            r"\|x-v\|_2^2=\|r_N\|_2^2+\|S_N-v\|_2^2"
            r"\geq\|r_N\|_2^2"
        ).scale(0.63).move_to(np.array([0, -2.45, 0]))
        coefficient = MathTex(
            r"c_n=\frac{\langle x,\phi_n\rangle}{\|\phi_n\|_2^2},"
            r"\qquad S_N=\sum_{n=-N}^{N}c_n\phi_n"
        ).scale(0.60).move_to(np.array([0, -3.18, 0]))

        self.play(
            Write(title),
            Create(subspace),
            FadeIn(origin_dot),
            Create(x_vector),
            Create(projection),
            Create(residual),
            FadeIn(x_dot),
            FadeIn(foot_dot),
            Create(corner),
            run_time=1.6,
        )
        self.play(
            FadeIn(labels), FadeIn(candidate_dot), Create(candidate_line),
            FadeIn(candidate_label), FadeIn(distance_label), run_time=0.9,
        )
        self.play(tracker.animate.set_value(1.1), run_time=5.0, rate_func=linear)
        self.play(Write(pythagoras), Write(coefficient), run_time=1.2)
        self.wait(0.8)



class V4_M2_4_PhasorChain(Scene):
    """Animate a finite complex Fourier sum as a head-to-tail phasor chain."""

    def construct(self) -> None:
        title = Text("M2.4 | CADENA DE FASORES COMPLEJOS", font_size=25, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))
        plane = ComplexPlane(
            x_range=[-2.5, 2.5, 1],
            y_range=[-2.2, 2.2, 1],
            background_line_style={"stroke_opacity": 0.32},
            axis_config={"include_numbers": True, "font_size": 16},
        ).move_to(np.array([0, -0.25, 0]))
        coefficients = {
            -3: 0.15 * np.exp(0.3j),
            -2: 0.24 * np.exp(-0.8j),
            -1: 0.36 * np.exp(0.6j),
            0: 0.18 * np.exp(1.1j),
            1: 0.85 * np.exp(0.2j),
            2: 0.30 * np.exp(-0.7j),
            3: 0.17 * np.exp(0.9j),
        }
        modes = sorted(coefficients)
        tracker = ValueTracker(0.0)

        def chain_at(time: float) -> np.ndarray:
            return fourier_phasor_chain_points(coefficients, time, 1.0)

        trajectory = ParametricFunction(
            lambda time: plane.n2p(chain_at(time)[-1]),
            t_range=[0, 2 * np.pi],
            color=WHITE,
            stroke_width=2,
        ).set_stroke(opacity=0.34)

        vectors = VGroup()
        for index, harmonic in enumerate(modes):
            color = GREEN if harmonic == 0 else (ORANGE if harmonic < 0 else BLUE)

            def arrow_at(index=index, color=color):
                points = chain_at(tracker.get_value())
                return Arrow(
                    plane.n2p(points[index]),
                    plane.n2p(points[index + 1]),
                    buff=0,
                    color=color,
                    stroke_width=4,
                    tip_length=0.07,
                )

            vectors.add(always_redraw(arrow_at))

        endpoint = always_redraw(
            lambda: Dot(plane.n2p(chain_at(tracker.get_value())[-1]), color=YELLOW, radius=0.07)
        )
        formula = MathTex(
            r"z_K(t)=\sum_{k=-K}^{K}c_ke^{ik\omega_0t}"
        ).scale(0.68).move_to(np.array([0, -3.0, 0]))
        interpretation = Text(
            "Radio: |c_k|     Fase inicial: arg(c_k)     Velocidad: kω₀",
            font_size=17,
        ).move_to(np.array([0, -3.55, 0]))
        time_label = always_redraw(
            lambda: Text(
                f"ω₀t = {tracker.get_value():.2f} rad",
                font_size=17,
                color=YELLOW,
            ).move_to(np.array([4.3, 2.1, 0]))
        )

        self.play(Write(title), Create(plane), Create(trajectory), run_time=1.5)
        self.play(
            FadeIn(vectors), FadeIn(endpoint), Write(formula),
            FadeIn(interpretation), FadeIn(time_label), run_time=1.4,
        )
        self.play(tracker.animate.set_value(2 * np.pi), run_time=12.0, rate_func=linear)
        self.wait(0.8)
