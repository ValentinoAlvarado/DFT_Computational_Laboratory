"""Scene 05: analytical leakage correction in MSE polarimetry (DIII-D).

The scientific model is implemented in dft_studio.experiments.scene_05_mse_diii_d_leakage_fit.
This scene contains six explicitly timed Manim shots; narration is a separate audio deliverable.
"""
from __future__ import annotations

import numpy as np
from manim import (
    DOWN, LEFT, ORIGIN, RIGHT, UP, Arrow, Axes, Circle, Create, FadeIn,
    FadeOut, Line, MathTex, Sphere, Text, ThreeDAxes, ThreeDScene, VGroup, Write,
    BLUE, GREEN, GREY_B, GREY_C, RED, TEAL, YELLOW, config,
)
from dft_studio.experiments.scene_05_mse_diii_d_leakage_fit import (
    FS_DIIID_HZ, LOCK_IN_CUTOFF_HZ, sweep_window_length_mse,
)

BG = "#0B101B"
CYAN = "#38BDF8"
EMERALD = "#10B981"
AMBER = "#F59E0B"
BLUE_FIT = "#60A5FA"
RED_FIT = "#F43F5E"
IVORY = "#F8FAFC"


class Scene05MSEDIIIDLeakageFit(ThreeDScene):
    """210-second feature scene; shot budgets sum to exactly 12,600 frames at 60 FPS."""

    SHOTS = (32.0, 40.0, 42.0, 42.0, 32.0, 22.0)

    def construct(self) -> None:
        config.pixel_width = 1920
        config.pixel_height = 1080
        config.frame_rate = 60
        self.camera.background_color = BG
        self.sweep = sweep_window_length_mse(
            fs=FS_DIIID_HZ, f1=20_000.0, f2=23_070.0, gamma_deg=3.2
        )
        self._shot_1()
        self._shot_2()
        self._shot_3()
        self._shot_4()
        self._shot_5()
        self._shot_6()

    def _play_shot(self, duration: float, animations: list, active_seconds: float) -> None:
        if active_seconds >= duration:
            raise ValueError("Shot animation must leave a positive observation hold.")
        if animations:
            self.play(*animations, run_time=active_seconds)
        self.wait(duration - active_seconds)
        self.clear()

    def _shot_1(self) -> None:
        # E5.1 — Optical chain, two PEM carriers, five spectral components and lock-in limit.
        title = Text("MSE POLARIMETRY · DIII-D", color=IVORY, font_size=28).to_edge(UP)
        plasma = Circle(radius=0.72, color=GREY_B).set_fill(BLUE, opacity=0.12)
        plasma.move_to(LEFT * 4.4)
        beam = Arrow(LEFT * 5.8, LEFT * 3.7, color=IVORY)
        pem1 = Line(LEFT * 2.9 + UP * 0.7, LEFT * 2.9 + DOWN * 0.7, color=CYAN, stroke_width=4)
        pem2 = Line(LEFT * 1.8 + UP * 0.7, LEFT * 1.8 + DOWN * 0.7, color=EMERALD, stroke_width=4)
        pol = Line(LEFT * 0.45 + UP * 0.7, LEFT * 0.45 + DOWN * 0.7, color=YELLOW, stroke_width=4)
        pmt = Text("PMT · 500 kHz", color=TEAL, font_size=20).move_to(RIGHT * 1.1)
        optical = VGroup(plasma, beam, pem1, pem2, pol, pmt)
        axes = Axes(x_range=[0, 10, 2], y_range=[0, 1.3, 0.5], x_length=5.0, y_length=2.6, tips=False)
        axes.move_to(RIGHT * 3.6 + UP * 0.3)
        spectrum = axes.plot(
            lambda x: 0.08 + 0.8*np.exp(-((x-3.8)/0.17)**2)
            + 0.66*np.exp(-((x-6.0)/0.17)**2)
            + 0.16*np.exp(-((x-2.8)/0.3)**2)
            + 0.14*np.exp(-((x-5.0)/0.3)**2)
            + 0.14*np.exp(-((x-7.0)/0.3)**2),
            color=IVORY,
        )
        cutoff = Line(axes.c2p(0.5, 0), axes.c2p(0.5, 1.15), color=RED, stroke_width=3)
        equation = MathTex(
            r"A_{2f_1},A_{2f_2}\longrightarrow\gamma"
            r"=\frac12\arctan\!\left(\frac{A_{2f_1}}{A_{2f_2}}\right)-\frac\pi8",
            color=IVORY,
        ).scale(0.68).to_edge(DOWN)
        note = MathTex(r"f_s=500\,\mathrm{kHz}\qquad f_c\approx500\,\mathrm{Hz}", color=AMBER).scale(0.7)
        note.next_to(axes, DOWN)
        self._play_shot(self.SHOTS[0], [Write(title), Create(optical), Create(axes), Create(spectrum),
                                        Create(cutoff), Write(equation), FadeIn(note)], 8.0)

    def _shot_2(self) -> None:
        # E5.2 — Exact finite rectangular-window kernel and complex-bin phase.
        axes = Axes(x_range=[-5, 5, 1], y_range=[-0.4, 1.05, 0.25], x_length=8.0, y_length=3.5, tips=False)
        axes.shift(LEFT * 1.9 + DOWN * 0.1)
        kernel = axes.plot(lambda x: np.sinc(x-0.32), color=CYAN)
        bins = VGroup(*[
            Line(axes.c2p(float(k), 0), axes.c2p(float(k), float(np.sinc(k-0.32))),
                 color=YELLOW, stroke_width=3)
            for k in (-1, 0, 1)
        ])
        phase_plane = Circle(radius=1.05, color=GREY_C).move_to(RIGHT*4 + DOWN*0.2)
        real_axis = Line(phase_plane.get_left(), phase_plane.get_right(), color=GREY_C)
        imag_axis = Line(phase_plane.get_bottom(), phase_plane.get_top(), color=GREY_C)
        phase_vector = Arrow(ORIGIN, RIGHT*0.75+UP*0.45, color=EMERALD, buff=0).move_to(phase_plane.get_center()+RIGHT*0.4+UP*0.23)
        equation = MathTex(
            r"X[k]=\frac{A}{2}\left[e^{i\phi}D_M(\nu-k)"
            r"+e^{-i\phi}D_M(-\nu-k)\right]",
            color=IVORY,
        ).scale(0.58).to_edge(UP)
        labels = MathTex(r"D_M(q)=e^{i\pi q(M-1)}\frac{\sin(\pi Mq)}{\sin(\pi q)}",
                         color=AMBER).scale(0.62).to_edge(DOWN)
        self._play_shot(self.SHOTS[1], [Create(axes), Create(kernel), Create(bins), Create(phase_plane),
                                        Create(real_axis), Create(imag_axis), Create(phase_vector),
                                        Write(equation), Write(labels)], 8.0)

    def _shot_3(self) -> None:
        # E5.3 — Five shifted Dirichlet/sinc lobes collide as M decreases.
        axes = Axes(x_range=[-11, 11, 2], y_range=[-0.4, 1.2, 0.4], x_length=11, y_length=3.7, tips=False)
        axes.shift(DOWN*0.2)
        offsets = (-9.82, -4.91, 0.0, 4.91, 9.82)
        amps = (0.045, 1.0, 0.039, 0.8, 0.045)
        colors = (AMBER, CYAN, AMBER, EMERALD, AMBER)
        curves = VGroup(*[
            axes.plot(lambda x, a=a, s=s: a*np.sinc(x-s), x_range=[-11, 11], color=c, stroke_width=2)
            for a, s, c in zip(amps, offsets, colors, strict=True)
        ])
        window = MathTex(r"M:800\;\longrightarrow\;115", color=IVORY).to_edge(UP)
        bins = VGroup(*[
            Line(axes.c2p(k, -0.28), axes.c2p(k, -0.12), color=YELLOW)
            for k in range(-4, 5)
        ])
        equation = MathTex(r"X[k]=\sum_{p=1}^{5}A_p e^{i\phi_p}D_M(\nu_p-k)", color=IVORY).to_edge(DOWN)
        self._play_shot(self.SHOTS[2], [Create(axes), Create(curves), FadeIn(window), Create(bins), Write(equation)], 9.0)

    def _shot_4(self) -> None:
        # E5.4 — Two-unknown constrained fit using nine complex bins (18 real values).
        data = sorted(self.sweep["results"], key=lambda item: item["sample_count"])
        m = [item["sample_count"] for item in data if 115 <= item["sample_count"] <= 800]
        g2 = [item["gamma_2peak_deg"] for item in data if 115 <= item["sample_count"] <= 800]
        g5 = [item["gamma_5peak_deg"] for item in data if 115 <= item["sample_count"] <= 800]
        axes = Axes(x_range=[80, 800, 120], y_range=[2.5, 3.6, 0.25], x_length=8.2, y_length=3.7, tips=False)
        axes.shift(LEFT*1.7 + DOWN*0.1)
        fit2 = axes.plot_line_graph(m, g2, line_color=BLUE_FIT, add_vertex_dots=False)
        fit5 = axes.plot_line_graph(m, g5, line_color=RED_FIT, add_vertex_dots=False)
        labels = VGroup(
            Text("2 picos · modelo reducido", color=BLUE_FIT, font_size=19),
            Text("5 picos · mezcla modelada", color=RED_FIT, font_size=19),
        ).arrange(DOWN, aligned_edge=LEFT).to_edge(RIGHT)
        equation = MathTex(r"\mathbf y\in\mathbb R^{18},\quad"
                           r"\boldsymbol\theta=(A_{2f_1},A_{2f_2})^T",
                           color=IVORY).to_edge(UP)
        context = Text("DIII-D #179591 · Channel 8 · contexto del artículo; curvas S1 sintéticas",
                       color=AMBER, font_size=15).to_edge(DOWN)
        self._play_shot(self.SHOTS[3], [Create(axes), Create(fit2), Create(fit5), FadeIn(labels),
                                        Write(equation), FadeIn(context)], 9.0)

    def _shot_5(self) -> None:
        # E5.5 — Published bandwidth context; keep S1 condition diagnostics explicit.
        axes = Axes(x_range=[0, 6, 1], y_range=[0, 5.8, 1], x_length=7, y_length=3.4, tips=False)
        axes.shift(LEFT*2.7 + DOWN*0.1)
        bars = VGroup(
            Line(axes.c2p(0.8,0), axes.c2p(0.8,0.5), color=BLUE_FIT, stroke_width=12),
            Line(axes.c2p(3.8,0), axes.c2p(3.8,4.3), color=RED_FIT, stroke_width=12),
        )
        title = MathTex(r"500\,\mathrm{Hz}\quad\longrightarrow\quad4.3\,\mathrm{kHz}",
                        color=IVORY).to_edge(UP)
        threshold = MathTex(r"M_{\min}\approx115,\quad\delta k\approx1.4",
                            color=AMBER).next_to(axes, DOWN)
        caveat = Text("El condicionamiento mostrado es el del diccionario de resolución S1; "
                      "no se atribuye el salto a la matriz restringida 18×2.",
                      font_size=14, color=GREY_B).next_to(threshold, DOWN)
        self._play_shot(self.SHOTS[4], [Write(title), Create(axes), Create(bars), Write(threshold),
                                        FadeIn(caveat)], 6.0)

    def _shot_6(self) -> None:
        # E5.6 — Stokes vector rotates on the sphere and hands off to Concordia.
        self.set_camera_orientation(phi=68*0.0174533, theta=-42*0.0174533, zoom=0.9)
        axes = ThreeDAxes(x_range=[-1.6,1.6,1], y_range=[-1.6,1.6,1], z_range=[-1.6,1.6,1])
        sphere = Sphere(radius=1.25, resolution=(16, 32), color=BLUE, fill_opacity=0.08)
        sphere.set_stroke(color=GREY_C, opacity=0.65, width=0.8)
        vector = Arrow(ORIGIN, RIGHT*0.8+UP*0.4, color=EMERALD, buff=0)
        stokes = MathTex(r"(S_0,S_1,S_2,S_3)\quad\longrightarrow\quad\mathrm{Stokes}", color=IVORY).to_edge(UP)
        handoff = Text("EJE DE FASE  →  BASE DE CONCORDIA  →  ESCENA 6", color=AMBER, font_size=18).to_edge(DOWN)
        self._play_shot(self.SHOTS[5], [Create(axes), FadeIn(sphere), GrowArrow(vector), Write(stokes), FadeIn(handoff)], 8.0)
