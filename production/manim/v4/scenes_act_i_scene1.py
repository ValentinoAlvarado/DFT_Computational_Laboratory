"""Manim scenes for V4.2 shots M1.1--M1.4.

M1.1 shows the Dirichlet heat modes first, then changes domains to periodic
temporal harmonics. M1.4 separates L2 error area, the essential-L-infinity
lower bound, and the local Gibbs excess.
"""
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
    Dot,
    FadeIn,
    FadeOut,
    Line,
    MathTex,
    Polygon,
    ReplacementTransform,
    Scene,
    Text,
    Transform,
    ValueTracker,
    VGroup,
    VMobject,
    Write,
    always_redraw,
    linear,
)

from production.manim.v4.models import (
    conjugate_harmonic_pair,
    heat_modal_amplitudes,
    heat_solution,
    square_wave_gibbs_peak,
    square_wave_partial_sum,
)


def _curve(axes: Axes, xs: np.ndarray, ys: np.ndarray, color=BLUE) -> VMobject:
    points = [axes.c2p(float(x), float(y)) for x, y in zip(xs, ys, strict=True)]
    result = VMobject()
    result.set_points_as_corners(points)
    result.set_stroke(color=color, width=3)
    return result


def _title(shot_id: str, label: str) -> Text:
    return Text(f"{shot_id} | {label}", font_size=26, weight="BOLD").to_edge(np.array([0, 1, 0]))


class V4_M1_1_HeatEquation(Scene):
    """Two phases: dissipative spatial heat modes, then periodic time harmonics."""

    def construct(self) -> None:
        title = _title("M1.1", "EL PROBLEMA DEL CALOR")
        pde = (
            MathTex(r"\partial_tu=\alpha\partial_{xx}u")
            .scale(0.78)
            .next_to(title, np.array([0, -1, 0]))
        )
        axes = Axes(
            x_range=[0, 1, 0.25], y_range=[0, 1.2, 0.4],
            x_length=5.7, y_length=3.0, tips=False,
            axis_config={"include_numbers": True, "font_size": 16},
        ).move_to(np.array([-3.15, -0.72, 0]))
        labels = VGroup(
            axes.get_x_axis_label(MathTex("x")),
            axes.get_y_axis_label(MathTex("u(x,t)")),
        )
        xs = np.linspace(0, 1, 240)
        tau = ValueTracker(0.0001)
        thermal = always_redraw(
            lambda: _curve(axes, xs, heat_solution(xs, tau.get_value(), 81), BLUE)
        )
        initial = VGroup(
            Line(axes.c2p(0, 0), axes.c2p(0.25, 0), color=YELLOW),
            Line(axes.c2p(0.25, 0), axes.c2p(0.25, 1), color=YELLOW),
            Line(axes.c2p(0.25, 1), axes.c2p(0.75, 1), color=YELLOW),
            Line(axes.c2p(0.75, 1), axes.c2p(0.75, 0), color=YELLOW),
            Line(axes.c2p(0.75, 0), axes.c2p(1, 0), color=YELLOW),
        )
        modal_formula = MathTex(
            r"u(x,t)=\sum_{n\geq1}b_ne^{-\alpha(n\pi/L)^2t}\sin(n\pi x/L)"
        ).scale(0.49).move_to(np.array([3.12, 1.05, 0]))
        boundary = (
            MathTex(r"u(0,t)=u(L,t)=0")
            .scale(0.62)
            .next_to(modal_formula, np.array([0, -1, 0]))
        )
        caption = Text("Los modos espaciales altos decaen primero", font_size=17, color=YELLOW)
        caption.move_to(np.array([3.0, 0.05, 0]))
        max_amp = max(abs(v) for v in heat_modal_amplitudes(0, 7))
        modal_rows = VGroup()
        for row, n in enumerate((1, 3, 5, 7)):
            y = -0.6 - 0.48 * row
            bar = always_redraw(
                lambda n=n, y=y: Line(
                    np.array([2.0, y, 0]),
                    np.array(
                        [
                            2.0
                            + 2.0 * abs(heat_modal_amplitudes(tau.get_value(), 7)[n - 1]) / max_amp,
                            y,
                            0,
                        ]
                    ),
                    color=TEAL if n == 1 else PURPLE, stroke_width=9,
                )
            )
            modal_label = MathTex(fr"n={n}").scale(0.5).move_to(np.array([1.45, y, 0]))
            modal_rows.add(VGroup(modal_label, bar))
        tau_label = always_redraw(
            lambda: Text(
                f"tau={tau.get_value():.3f}", font_size=17
            ).move_to(np.array([3.1, -2.55, 0]))
        )
        heat_group = VGroup(
            title, pde, axes, labels, thermal, initial, modal_formula,
            boundary, caption, modal_rows, tau_label,
        )

        self.play(
            Write(title), FadeIn(pde), Create(axes), FadeIn(labels),
            Create(initial), run_time=1.5,
        )
        self.play(
            Create(thermal), FadeIn(modal_formula), FadeIn(boundary),
            FadeIn(caption), FadeIn(modal_rows), run_time=1.4,
        )
        self.play(FadeOut(initial), tau.animate.set_value(0.12), run_time=7.0, rate_func=linear)
        self.play(tau.animate.set_value(0.28), run_time=4.0, rate_func=linear)
        self.play(FadeOut(heat_group), run_time=0.7)

        time_title = _title("M1.1", "ARMÓNICOS TEMPORALES EN UN PERÍODO")
        time_axes = Axes(
            x_range=[0, 2*np.pi, np.pi/2], y_range=[-0.2, 2.0, 0.5],
            x_length=9.6, y_length=3.0, tips=False,
        ).move_to(np.array([0, -0.45, 0]))
        t = np.linspace(0, 2*np.pi, 600)
        signal = 1 + 0.55*np.cos(t) + 0.25*np.cos(2*t)
        signal_curve = _curve(time_axes, t, signal, BLUE)
        harmonic_eq = MathTex(
            r"\phi_n(t)=e^{in\omega_0t},\quad"
            r"\langle\phi_n,\phi_m\rangle=T_0\delta_{nm}"
        ).scale(0.63).move_to(np.array([0, 2.12, 0]))
        parseval = MathTex(
            r"\|x\|_{L^2(0,T_0)}^2=T_0\sum_{n\in\mathbb Z}|c_n|^2"
        ).scale(0.68).move_to(np.array([0, -2.55, 0]))
        energy = MathTex(
            r"E_R=\frac{1}{R}\int_0^{T_0}|v(t)|^2dt,\quad P_R=E_R/T_0"
        ).scale(0.60).move_to(np.array([0, -3.18, 0]))
        time_interval = MathTex(r"t\in[0,T_0],\quad\omega_0=2\pi/T_0").scale(0.58)
        time_interval.next_to(time_axes, np.array([0, -1, 0]), buff=0.10)
        self.play(Write(time_title), Create(time_axes), Create(signal_curve), run_time=1.7)
        self.play(
            FadeIn(harmonic_eq), FadeIn(time_interval),
            Write(parseval), Write(energy), run_time=1.2,
        )
        self.wait(0.8)


class V4_M1_2_ConjugateHarmonics(Scene):
    """Illustrate the conjugate +/-k pair for a real periodic signal."""

    def construct(self) -> None:
        title = _title("M1.2", "ARMÓNICOS CONJUGADOS")
        plane = ComplexPlane(
            x_range=[-2, 2, 1], y_range=[-1.5, 1.5, 1],
            background_line_style={"stroke_opacity": 0.35},
            axis_config={"include_numbers": True},
        ).scale(1.0).move_to(np.array([0, -0.3, 0]))
        origin = plane.n2p(0)
        tracker = ValueTracker(0)
        coefficient = 0.72*np.exp(0.48j)

        def pair():
            return conjugate_harmonic_pair(coefficient, 2, tracker.get_value(), 1.0)

        plus = always_redraw(lambda: Arrow(origin, plane.n2p(pair()[0]), buff=0, color=BLUE))
        minus = always_redraw(lambda: Arrow(origin, plane.n2p(pair()[1]), buff=0, color=ORANGE))
        endpoint = always_redraw(lambda: Dot(plane.n2p(pair()[2]), color=YELLOW, radius=0.07))
        formula = MathTex(
            r"c_{-k}=\overline{c_k}", r"\qquad"
            r"c_ke^{ik\omega_0t}+c_{-k}e^{-ik\omega_0t}\in\mathbb R"
        ).scale(0.67).to_edge(np.array([0, -1, 0]))
        self.play(
            Write(title), Create(plane), FadeIn(plus),
            FadeIn(minus), FadeIn(endpoint), run_time=1.8,
        )
        self.play(
            Write(formula), tracker.animate.set_value(2 * np.pi),
            run_time=9.0, rate_func=linear,
        )
        self.wait(0.8)


class V4_M1_3_GibbsConvergence(Scene):
    """Show convergence to the midpoint and the persistent local Gibbs overshoot."""

    def construct(self) -> None:
        title = _title("M1.3", "DIRICHLET Y FENÓMENO DE GIBBS")
        axes = Axes(
            x_range=[-np.pi, np.pi, np.pi/2], y_range=[-1.35, 1.35, 0.5],
            x_length=10.6, y_length=4.0, tips=False,
        ).move_to(np.array([0, -0.45, 0]))
        xs = np.linspace(-np.pi, np.pi, 1100)
        reference = VGroup(
            Line(axes.c2p(-np.pi, -1), axes.c2p(0, -1), color=WHITE, stroke_width=2),
            Line(axes.c2p(0, 1), axes.c2p(np.pi, 1), color=WHITE, stroke_width=2),
            Dot(axes.c2p(0, 0), color=WHITE, radius=0.05),
        )
        formula = MathTex(r"S_N(x)=\frac4\pi\sum_{n=1,3,5,\ldots}^{N}\frac{\sin(nx)}n")
        formula.scale(0.66).to_edge(np.array([0, -1, 0]))
        label = Text("N = 5", font_size=22, color=BLUE).move_to(np.array([0, 2.18, 0]))
        self.play(
            Write(title), Create(axes), FadeIn(reference),
            Write(formula), Write(label), run_time=1.6,
        )
        old = None
        for n, color in ((5, BLUE), (25, ORANGE), (125, GREEN)):
            current = _curve(axes, xs, square_wave_partial_sum(xs, n), color)
            new_label = Text(f"N = {n}", font_size=22, color=color).move_to(label.get_center())
            if old is None:
                self.play(Create(current), run_time=1.1)
            else:
                self.play(
                    ReplacementTransform(old, current),
                    Transform(label, new_label), run_time=1.4,
                )
            old = current
        peak_x, peak_y = square_wave_gibbs_peak(125)
        peak = Dot(axes.c2p(peak_x, peak_y), color=YELLOW, radius=0.07)
        note = Text("Sobrepico local → 8.95% del salto", font_size=18, color=YELLOW)
        note.move_to(np.array([0, 1.75, 0]))
        self.play(FadeIn(peak), FadeIn(note), run_time=0.7)
        self.wait(0.8)


class V4_M1_4_FunctionalNorms(Scene):
    """Separate the squared-error area, L-infinity jump bound and Gibbs peak."""

    def construct(self) -> None:
        title = _title("M1.4", "L², L∞ ESENCIAL Y GIBBS")
        left = Axes(
            x_range=[-np.pi, np.pi, np.pi], y_range=[0, 1.15, 0.25],
            x_length=5.45, y_length=3.15, tips=False,
        ).move_to(np.array([-3.1, -0.45, 0]))
        right = Axes(
            x_range=[-0.42, 0.42, 0.21], y_range=[-1.25, 1.35, 0.5],
            x_length=5.45, y_length=3.15, tips=False,
        ).move_to(np.array([3.1, -0.45, 0]))
        left_title = Text(
            "Área de |x(t)-S_N(t)|²", font_size=17, color=BLUE
        ).move_to(np.array([-3.1, 1.55, 0]))
        right_title = Text(
            "Zoom de la discontinuidad", font_size=17, color=ORANGE
        ).move_to(np.array([3.1, 1.55, 0]))
        left_formula = MathTex(
            r"\|x-S_N\|_{L^2(0,T_0)}^2\to0"
        ).scale(0.62).move_to(np.array([-3.1, -2.55, 0]))
        right_formula = MathTex(
            r"\|x-S_N\|_{L^\infty}\geq|\Delta|/2"
        ).scale(0.58).move_to(np.array([3.1, -2.55, 0]))
        gibbs_formula = MathTex(r"\text{Gibbs local: }0.08949|\Delta|,\quad\text{ancho }O(1/N)")
        gibbs_formula.scale(0.58).move_to(np.array([0, -3.22, 0]))
        n_label = Text("N = 5", font_size=21, color=BLUE).move_to(np.array([-3.1, 2.0, 0]))
        xs = np.linspace(-np.pi, np.pi, 1400)
        xz = np.linspace(-0.42, 0.42, 1600)
        self.play(
            Write(title), Create(left), Create(right), FadeIn(left_title), FadeIn(right_title),
            run_time=1.4,
        )
        old_left = None
        old_right = None
        for n, color in ((5, BLUE), (25, ORANGE), (125, GREEN), (500, PURPLE)):
            partial = square_wave_partial_sum(xs, n)
            sine_values = np.sin(xs)
            step = np.where(
                np.abs(sine_values) <= 1e-12, 0.0, np.sign(sine_values)
            )
            error_sq = (step - partial) ** 2
            graph = _curve(left, xs, error_sq, color)
            pts = [left.c2p(float(xs[0]), 0)]
            pts += [left.c2p(float(x), float(y)) for x, y in zip(xs, error_sq, strict=True)]
            pts += [left.c2p(float(xs[-1]), 0)]
            area = Polygon(*pts, stroke_opacity=0, fill_color=color, fill_opacity=0.12)
            local_partial = square_wave_partial_sum(xz, n)
            local_graph = _curve(right, xz, local_partial, color)
            plateau = VGroup(
                Line(right.c2p(-0.42, -1), right.c2p(0, -1), color=WHITE, stroke_width=2),
                Line(right.c2p(0, 1), right.c2p(0.42, 1), color=WHITE, stroke_width=2),
            )
            mid_bound = VGroup(
                Line(right.c2p(0, 0), right.c2p(0, 1), color=ORANGE, stroke_width=5),
                Line(right.c2p(0, 0), right.c2p(0, -1), color=ORANGE, stroke_width=5),
            )
            bound_label = MathTex(r"|\\Delta|/2=1", color=ORANGE).scale(0.45)
            bound_label.next_to(mid_bound, np.array([1, 0, 0]), buff=0.05)
            peak_x, _ = square_wave_gibbs_peak(n, samples=18_000)
            peak_y = float(square_wave_partial_sum(np.array([peak_x]), n)[0])
            peak_dot = Dot(right.c2p(peak_x, peak_y), color=YELLOW, radius=0.05)
            peak_line = Line(
                right.c2p(peak_x, 1), right.c2p(peak_x, peak_y),
                color=YELLOW, stroke_width=4,
            )
            right_group = VGroup(local_graph, plateau, mid_bound, bound_label, peak_dot, peak_line)
            left_group = VGroup(area, graph)
            new_label = Text(f"N = {n}", font_size=21, color=color).move_to(n_label.get_center())
            if old_left is None:
                self.play(
                    FadeIn(area), Create(graph), FadeIn(right_group),
                    Write(n_label), run_time=1.1,
                )
            else:
                self.play(
                    ReplacementTransform(old_left, left_group),
                    ReplacementTransform(old_right, right_group),
                    Transform(n_label, new_label),
                    run_time=1.0,
                )
            old_left, old_right = left_group, right_group
        self.play(Write(left_formula), Write(right_formula), FadeIn(gibbs_formula), run_time=0.9)
        self.wait(0.8)
