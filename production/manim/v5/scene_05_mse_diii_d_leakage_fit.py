"""Scene 05 — MSE DIII-D analytical leakage correction.

A native Manim Community 3D scene. Six animated shots use exact editorial
budgets totalling 210 seconds (12,600 frames at 60 fps).
"""
from __future__ import annotations

import numpy as np

from dft_studio.experiments.scene_05_mse_diii_d_leakage_fit import (
    FS_DIIID_HZ,
    LOCK_IN_CUTOFF_HZ,
    sweep_window_length_mse,
)

from manim import (
    DEGREES, DOWN, LEFT, ORIGIN, OUT, PI, RIGHT, UP,
    Arrow, Arrow3D, Axes, Circle, Create, DashedLine, Dot, FadeIn, FadeOut,
    GrowArrow, Line, MathTex, NumberLine, ReplacementTransform, Rotate,
    Sphere, Text, ThreeDAxes, ThreeDScene, Transform, VGroup, Write,
    BLUE_D, GREY_B, GREY_C, RED, TEAL, YELLOW, config,
)

# Renderer geometry must be set before the camera is instantiated.
config.pixel_width = 1920
config.pixel_height = 1080
config.frame_rate = 60
config.background_color = "#0B101B"

BG = "#0B101B"
C1 = "#38BDF8"
C2 = "#10B981"
MIX = "#F59E0B"
FIT2 = "#60A5FA"
FIT5 = "#F43F5E"
WHITE = "#F8FAFC"

SHOT_SECONDS = (32, 40, 42, 42, 32, 22)
TOTAL_SECONDS = sum(SHOT_SECONDS)
TOTAL_FRAMES = TOTAL_SECONDS * 60


class Scene05MSEDIIIDLeakageFit(ThreeDScene):
    """210-second, 1080p60 Manim film scene; silent picture master."""

    def construct(self) -> None:
        self.camera.background_color = BG
        self._film_seconds = 0
        self._shot_seconds = 0
        self._shot_elapsed = 0.0
        self._sweep = sweep_window_length_mse(
            fs=FS_DIIID_HZ, f1=20_000.0, f2=23_070.0, gamma_deg=3.2
        )
        self.shot_1_optical_chain(32)
        self.shot_2_exact_tophat_kernel(40)
        self.shot_3_five_peak_collision(42)
        self.shot_4_nine_bin_linear_fit(42)
        self.shot_5_bandwidth_and_conditioning(32)
        self.shot_6_stokes_to_concordia(22)
        rendered_frames = round(self._film_seconds * config.frame_rate)
        if self._film_seconds != TOTAL_SECONDS or rendered_frames != TOTAL_FRAMES:
            raise RuntimeError(
                f"Timeline mismatch: {self._film_seconds}s / {rendered_frames} frames; "
                f"expected {TOTAL_SECONDS}s / {TOTAL_FRAMES} frames."
            )

    def begin_shot(self, duration: int) -> None:
        self.clear()
        self._shot_seconds = duration
        self._shot_elapsed = 0.0

    def play_for(self, *animations, run_time: float) -> None:
        if self._shot_elapsed + run_time > self._shot_seconds + 1e-9:
            raise RuntimeError("Animation exceeds this shot's locked duration.")
        self.play(*animations, run_time=run_time)
        self._shot_elapsed += run_time

    def end_shot(self) -> None:
        remaining = self._shot_seconds - self._shot_elapsed
        if remaining < -1e-9:
            raise RuntimeError("Negative shot hold: animation exceeded its timecode.")
        if remaining:
            self.wait(remaining)
        self._film_seconds += self._shot_seconds
        self._shot_elapsed = 0.0

    def shot_1_optical_chain(self, duration: int) -> None:
        """13:36–14:08 — PEM optical path, spectral mixing and lock-in bandwidth."""
        self.begin_shot(duration)
        heading = Text("MSE POLARIMETRY · DIII-D", color=WHITE, font_size=26).to_edge(UP)

        plasma = Circle(0.60, color=GREY_B, stroke_width=2).set_fill(BLUE_D, opacity=0.10)
        plasma.move_to(LEFT * 5.1)
        plasma_name = Text("PLASMA", color=WHITE, font_size=15).move_to(plasma)
        beam = Arrow(LEFT * 4.45, LEFT * 3.65, color=WHITE, buff=0.05)
        pem1_line = Line(LEFT * 3.45 + UP * 0.48, LEFT * 3.45 + DOWN * 0.48, color=C1, stroke_width=4)
        pem2_line = Line(LEFT * 2.40 + UP * 0.48, LEFT * 2.40 + DOWN * 0.48, color=C2, stroke_width=4)
        pem2_line.rotate(PI / 4, about_point=pem2_line.get_center())
        pem1_name = Text("PEM 1", color=C1, font_size=16).next_to(pem1_line, UP, buff=0.12)
        pem2_name = Text("PEM 2", color=C2, font_size=16).next_to(pem2_line, UP, buff=0.12)
        pol = Line(LEFT * 1.35 + UP * 0.58, LEFT * 1.35 + DOWN * 0.58, color=YELLOW, stroke_width=4)
        pol_name = Text("POL", color=YELLOW, font_size=15).next_to(pol, UP, buff=0.12)
        pmt = VGroup(
            Circle(0.16, color=TEAL, stroke_width=2).move_to(LEFT * 0.15),
            Text("PMT", color=TEAL, font_size=16).next_to(LEFT * 0.15, DOWN, buff=0.20),
        )
        optical = VGroup(
            plasma, plasma_name, beam, pem1_line, pem2_line, pem1_name, pem2_name,
            pol, pol_name, pmt,
        )

        axes = Axes(
            x_range=[0, 10, 2], y_range=[0, 1.25, 0.25],
            x_length=5.0, y_length=2.7, tips=False,
            axis_config={"color": GREY_C, "stroke_width": 1},
        ).move_to(RIGHT * 3.4 + UP * 0.25)
        spectrum = axes.plot(
            lambda x: 0.04
            + 0.82 * np.exp(-((x - 3.1) / 0.18) ** 2)
            + 0.60 * np.exp(-((x - 4.2) / 0.18) ** 2)
            + 0.72 * np.exp(-((x - 5.3) / 0.18) ** 2)
            + 0.56 * np.exp(-((x - 6.5) / 0.18) ** 2)
            + 0.35 * np.exp(-((x - 7.7) / 0.18) ** 2),
            x_range=[0, 10], color=WHITE, stroke_width=2,
        )
        spectral_labels = VGroup(
            MathTex(r"3f_2-f_1", color=MIX).scale(0.42),
            MathTex(r"2f_1", color=C1).scale(0.48),
            MathTex(r"f_1+f_2", color=MIX).scale(0.42),
            MathTex(r"2f_2", color=C2).scale(0.48),
            MathTex(r"3f_1-f_2", color=MIX).scale(0.42),
        )
        for label, x in zip(spectral_labels, (3.1, 4.2, 5.3, 6.5, 7.7), strict=True):
            label.next_to(axes.c2p(x, 0.95), UP, buff=0.05)

        lockin = DashedLine(
            axes.c2p(0.8, 0), axes.c2p(0.8, 1.12), color=RED, dash_length=0.10
        )
        lockin_text = MathTex(
            rf"f_c={LOCK_IN_CUTOFF_HZ:.0f}\,\mathrm{{Hz}}", color=RED
        ).scale(0.52).next_to(lockin, RIGHT, buff=0.08)
        fs_text = MathTex(r"f_s=500\,\mathrm{kHz}", color=WHITE).scale(0.60).next_to(axes, DOWN)
        pitch = MathTex(
            r"\widehat\gamma=\frac12\arctan\!\left(\frac{A_{2f_1}}{A_{2f_2}}\right)-\frac\pi8",
            color=WHITE,
        ).scale(0.63).to_edge(DOWN, buff=0.30)
        stokes_in = MathTex(
            r"\mathbf I_{\rm in}/I_\sigma=(1,\cos2\gamma,\sin2\gamma,0)^T",
            color=C2,
        ).scale(0.50).next_to(pitch, UP, buff=0.12)

        self.play_for(Write(heading), FadeIn(optical), run_time=3)
        self.play_for(Create(axes), Create(spectrum), run_time=4)
        self.play_for(FadeIn(spectral_labels), run_time=3)
        self.play_for(Create(lockin), FadeIn(lockin_text), FadeIn(fs_text), run_time=3)
        self.play_for(Write(pitch), run_time=3)
        self.play_for(Write(stokes_in), run_time=2)
        self.play_for(
            FadeOut(VGroup(heading, optical, axes, spectrum, spectral_labels, lockin,
                          lockin_text, fs_text, pitch, stokes_in)),
            run_time=2,
        )
        self.end_shot()

    def shot_2_exact_tophat_kernel(self, duration: int) -> None:
        """14:08–14:48 — exact finite geometric sum and complex phase."""
        self.begin_shot(duration)
        axes = Axes(
            x_range=[-5, 5, 1], y_range=[-0.42, 1.05, 0.25],
            x_length=8.0, y_length=3.4, tips=False,
            axis_config={"color": GREY_C, "stroke_width": 1},
        ).shift(LEFT * 1.8 + DOWN * 0.1)
        kernel = axes.plot(
            lambda x: np.sinc(x - 0.32), x_range=[-5, 5], color=C1, stroke_width=2.5
        )
        markers = VGroup(*[
            Dot(axes.c2p(k, abs(float(np.sinc(k - 0.32)))),
                color=(WHITE if k == 0 else YELLOW), radius=0.07)
            for k in (-1, 0, 1)
        ])
        marker_labels = VGroup(
            MathTex(r"A_{k-1}", color=YELLOW),
            MathTex(r"A_k", color=WHITE),
            MathTex(r"A_{k+1}", color=YELLOW),
        )
        for label, marker, direction in zip(
            marker_labels, markers, (DOWN, UP, DOWN), strict=True
        ):
            label.scale(0.52).next_to(marker, direction, buff=0.12)

        plane = Circle(1.05, color=GREY_C, stroke_width=1.2).move_to(RIGHT * 4.35)
        real_axis = Line(plane.get_left(), plane.get_right(), color=GREY_C)
        imag_axis = Line(plane.get_bottom(), plane.get_top(), color=GREY_C)
        phasor = Arrow(
            plane.get_center(), plane.get_center() + RIGHT * 0.78 + UP * 0.48,
            color=C2, buff=0, stroke_width=3,
        )
        phase_label = MathTex(r"X[k]=\Re X[k]+i\Im X[k]", color=WHITE).scale(0.55)
        phase_label.next_to(plane, DOWN, buff=0.20)

        formula = MathTex(
            r"D_M(q)=e^{i\pi q(M-1)}\frac{\sin(\pi Mq)}{\sin(\pi q)}",
            color=MIX,
        ).scale(0.66).to_edge(UP, buff=0.35)
        finite_dft = MathTex(
            r"X[k]=\frac A2\left[e^{i\phi}D_M(\nu-k/M)"
            r"+e^{-i\phi}D_M(-\nu-k/M)\right]",
            color=WHITE,
        ).scale(0.50).next_to(formula, DOWN, buff=0.18)
        annotation = MathTex(
            r"\text{ventana rectangular finita}\quad\Rightarrow\quad"
            r"\text{núcleo exacto, no sinc aproximado}",
            color=C1,
        ).scale(0.50).to_edge(DOWN, buff=0.28)

        self.play_for(Create(axes), Create(kernel), run_time=4)
        self.play_for(FadeIn(markers), FadeIn(marker_labels), run_time=3)
        self.play_for(Write(formula), run_time=3)
        self.play_for(Write(finite_dft), run_time=3)
        self.play_for(Create(plane), Create(real_axis), Create(imag_axis), run_time=3)
        self.play_for(GrowArrow(phasor), FadeIn(phase_label), run_time=2)
        self.play_for(Rotate(phasor, angle=1.15, about_point=plane.get_center()), run_time=8)
        self.play_for(Write(annotation), run_time=2)
        self.play_for(
            FadeOut(VGroup(axes, kernel, markers, marker_labels, plane, real_axis,
                          imag_axis, phasor, phase_label, formula, finite_dft, annotation)),
            run_time=2,
        )
        self.end_shot()

    def shot_3_five_peak_collision(self, duration: int) -> None:
        """14:48–15:30 — five finite-window leakage lobes move into collision."""
        self.begin_shot(duration)
        axes = Axes(
            x_range=[-11, 11, 2], y_range=[-0.40, 1.20, 0.4],
            x_length=11.3, y_length=3.45, tips=False,
            axis_config={"color": GREY_C, "stroke_width": 1},
        ).shift(DOWN * 0.18)
        amplitudes = (0.045, 1.0, 0.039, 0.80, 0.045)
        colors = (MIX, C1, MIX, C2, MIX)
        wide_shifts = (-9.82, -4.91, 0.0, 4.91, 9.82)
        close_shifts = (-1.412, -0.706, 0.0, 0.706, 1.412)
        wide = VGroup(*[
            axes.plot(
                lambda x, a=a, s=s: a * np.sinc(x - s),
                x_range=[-11, 11], color=c, stroke_width=2,
            )
            for a, s, c in zip(amplitudes, wide_shifts, colors, strict=True)
        ])
        close = VGroup(*[
            axes.plot(
                lambda x, a=a, s=s: a * np.sinc(x - s),
                x_range=[-11, 11], color=c, stroke_width=2,
            )
            for a, s, c in zip(amplitudes, close_shifts, colors, strict=True)
        ])
        window = NumberLine(
            x_range=[0, 800, 100], length=8.5, include_numbers=False,
            color=GREY_C,
        ).to_edge(UP, buff=0.55)
        window_start = MathTex(r"M=800,\quad \Delta k\approx9.82", color=WHITE).scale(0.62)
        window_end = MathTex(r"M=115,\quad \Delta k\approx1.41", color=MIX).scale(0.68)
        window_start.next_to(window, UP, buff=0.10)
        window_end.next_to(window, UP, buff=0.10)
        bins = VGroup(*[
            Line(axes.c2p(k, -0.34), axes.c2p(k, -0.12), color=YELLOW, stroke_width=2)
            for k in range(-4, 5)
        ])
        peak_set = MathTex(
            r"f_p\in\{3f_2-f_1,\;2f_1,\;f_1+f_2,\;2f_2,\;3f_1-f_2\}",
            color=MIX,
        ).scale(0.56).to_edge(DOWN, buff=0.28)
        real = MathTex(
            r"\Re X[k]\simeq\sum_{p=1}^{5}A_p\cos\phi_{p,k}\,U_p(k)",
            color=WHITE,
        ).scale(0.54).next_to(peak_set, UP, buff=0.14)
        imaginary = MathTex(
            r"\Im X[k]\simeq-\sum_{p=1}^{5}A_p\sin\phi_{p,k}\,U_p(k)",
            color=C1,
        ).scale(0.54).next_to(real, UP, buff=0.12)

        self.play_for(Create(axes), Create(window), FadeIn(window_start), Create(wide), run_time=4)
        self.play_for(FadeIn(bins), Write(peak_set), run_time=3)
        self.play_for(Transform(wide, close), run_time=12)
        self.play_for(ReplacementTransform(window_start, window_end), run_time=2)
        self.play_for(Write(real), Write(imaginary), run_time=3)
        self.play_for(
            FadeOut(VGroup(axes, window, window_end, wide, bins, peak_set, real, imaginary)),
            run_time=2,
        )
        self.end_shot()

    def shot_4_nine_bin_linear_fit(self, duration: int) -> None:
        """15:30–16:12 — 9 complex bins become 18 real observations."""
        self.begin_shot(duration)
        results = sorted(
            (item for item in self._sweep["results"] if 80 <= item["sample_count"] <= 800),
            key=lambda item: item["sample_count"],
        )
        m = [item["sample_count"] for item in results]
        gamma2 = [item["gamma_2peak_deg"] for item in results]
        gamma5 = [item["gamma_5peak_deg"] for item in results]
        axes = Axes(
            x_range=[80, 800, 120], y_range=[2.5, 3.5, 0.25],
            x_length=7.4, y_length=3.6, tips=False,
            axis_config={"color": GREY_C, "stroke_width": 1},
        ).shift(LEFT * 2.3 + DOWN * 0.12)
        curve2 = axes.plot_line_graph(m, gamma2, line_color=FIT2, add_vertex_dots=False)
        curve5 = axes.plot_line_graph(m, gamma5, line_color=FIT5, add_vertex_dots=False)
        marker = DashedLine(
            axes.c2p(115, 2.5), axes.c2p(115, 3.5), color=YELLOW, dash_length=0.10
        )
        marker_text = MathTex(r"M\approx115", color=YELLOW).scale(0.48)
        marker_text.next_to(axes.c2p(115, 3.5), UP, buff=0.08)

        legend = VGroup(
            Line(ORIGIN, RIGHT * 0.5, color=FIT2), Text("2 picos", color=FIT2, font_size=16),
            Line(ORIGIN, RIGHT * 0.5, color=FIT5), Text("5 picos", color=FIT5, font_size=16),
        ).arrange(RIGHT, buff=0.12).next_to(axes, UP, buff=0.23)
        model = MathTex(
            r"\mathbf y=\mathbf A_{5p}\boldsymbol\theta,\qquad"
            r"\boldsymbol\theta=(A_{2f_1},A_{2f_2})^T",
            color=WHITE,
        ).scale(0.54).move_to(RIGHT * 3.8 + UP * 1.55)
        obs = MathTex(r"\mathbf y\in\mathbb R^{18}=9\Re+9\Im", color=C1).scale(0.56)
        obs.next_to(model, DOWN, buff=0.33)
        phases = MathTex(
            r"\widehat\phi_p=(2\pi f_p m_0/f_s+\phi_p)\bmod2\pi",
            color=WHITE,
        ).scale(0.46).next_to(obs, DOWN, buff=0.35)
        gamma_formula = MathTex(
            r"\widehat\gamma=\frac12\arctan\!\left(\frac{\widehat A_{2f_1}}"
            r"{\widehat A_{2f_2}}\right)-\frac\pi8",
            color=MIX,
        ).scale(0.50).next_to(phases, DOWN, buff=0.35)
        evidence = Text(
            "S1 SINTÉTICO · DIII-D #179591 / CANAL 8: CONTEXTO PUBLICADO",
            font_size=12, color=GREY_B,
        ).to_edge(DOWN, buff=0.16)

        self.play_for(Create(axes), Create(curve2), Create(curve5), run_time=4)
        self.play_for(Create(marker), FadeIn(marker_text), FadeIn(legend), run_time=2)
        self.play_for(Write(model), Write(obs), run_time=3)
        self.play_for(Write(phases), Write(gamma_formula), run_time=3)
        self.play_for(FadeIn(evidence), run_time=1)
        self.play_for(
            FadeOut(VGroup(axes, curve2, curve5, marker, marker_text, legend,
                          model, obs, phases, gamma_formula, evidence)),
            run_time=2,
        )
        self.end_shot()

    def shot_5_bandwidth_and_conditioning(self, duration: int) -> None:
        """16:12–16:44 — short-window response and distinct condition numbers."""
        self.begin_shot(duration)
        axes = Axes(
            x_range=[0, 6, 1], y_range=[0, 5.8, 1],
            x_length=6.2, y_length=3.4, tips=False,
            axis_config={"color": GREY_C, "stroke_width": 1},
        ).shift(LEFT * 2.9 + DOWN * 0.1)
        lock_bar = Line(axes.c2p(0.8, 0), axes.c2p(0.8, 0.5), color=FIT2, stroke_width=9)
        fft_bar = Line(axes.c2p(3.7, 0), axes.c2p(3.7, 4.3), color=FIT5, stroke_width=9)
        lock_value = MathTex(r"500\,\mathrm{Hz}", color=FIT2).scale(0.65).next_to(lock_bar, RIGHT)
        fft_value = MathTex(r"4.3\,\mathrm{kHz}", color=FIT5).scale(0.65).next_to(fft_bar, UP)
        headings = VGroup(
            Text("LOCK-IN ANALÓGICO", color=FIT2, font_size=14),
            Text("FFT · M=115", color=FIT5, font_size=14),
        ).arrange(DOWN, aligned_edge=LEFT).next_to(axes, DOWN, buff=0.22)
        ratio = MathTex(
            r"\frac{500\,\mathrm{kHz}}{115}\approx4.3\,\mathrm{kHz}"
            r"\qquad \frac{4.3\,\mathrm{kHz}}{500\,\mathrm{Hz}}\approx8.6",
            color=WHITE,
        ).scale(0.53).move_to(RIGHT * 3.8 + UP * 1.6)
        delta = MathTex(r"\Delta k\approx1.41\quad(M=115)", color=MIX).scale(0.58)
        delta.next_to(ratio, DOWN, buff=0.30)

        by_m = {item["sample_count"]: item for item in self._sweep["results"]}
        d115, d80 = by_m[115]["condition_number_5peak"], by_m[80]["condition_number_5peak"]
        a115 = by_m[115]["condition_number_constrained_18x2"]
        a80 = by_m[80]["condition_number_constrained_18x2"]
        dictionary = MathTex(
            rf"\kappa(D_5^{{18\times5}}): {d115:.2f}\ (115)\rightarrow {d80:.2f}\ (80)",
            color=C1,
        ).scale(0.42).next_to(delta, DOWN, buff=0.28)
        constrained = MathTex(
            rf"\kappa(A_5^{{18\times2}}): {a115:.2f}\ (115)\rightarrow {a80:.2f}\ (80)",
            color=WHITE,
        ).scale(0.42).next_to(dictionary, DOWN, buff=0.20)
        caveat = Text(
            "D5: diccionario de 5 picos. A5: ajuste restringido de 2 amplitudes.",
            font_size=13, color=GREY_B,
        ).next_to(constrained, DOWN, buff=0.22)

        self.play_for(Create(axes), Create(lock_bar), Create(fft_bar), run_time=3)
        self.play_for(FadeIn(lock_value), FadeIn(fft_value), FadeIn(headings), Write(ratio), run_time=3)
        self.play_for(Write(delta), run_time=2)
        self.play_for(Write(dictionary), Write(constrained), FadeIn(caveat), run_time=3)
        self.play_for(
            FadeOut(VGroup(axes, lock_bar, fft_bar, lock_value, fft_value, headings,
                          ratio, delta, dictionary, constrained, caveat)),
            run_time=2,
        )
        self.end_shot()

    def shot_6_stokes_to_concordia(self, duration: int) -> None:
        """16:44–17:06 — Stokes sphere, three phases and Concordia handoff."""
        self.begin_shot(duration)
        self.set_camera_orientation(phi=68 * DEGREES, theta=-42 * DEGREES, zoom=0.92)
        axes = ThreeDAxes(
            x_range=[-1.6, 1.6, 1], y_range=[-1.6, 1.6, 1], z_range=[-1.6, 1.6, 1],
            x_length=3.8, y_length=3.8, z_length=3.8,
        )
        sphere = Sphere(radius=1.35, resolution=(18, 36), color=BLUE_D, fill_opacity=0.06)
        sphere.set_stroke(color=GREY_C, width=0.8, opacity=0.75)
        gamma = np.deg2rad(3.2)
        origin = axes.c2p(0, 0, 0)
        endpoint = axes.c2p(np.cos(2 * gamma), np.sin(2 * gamma), 0)
        stokes = Arrow3D(start=origin, end=endpoint, color=C2, thickness=0.025)
        point = Dot(endpoint, radius=0.06, color=WHITE)
        hud = MathTex(
            r"\frac{1}{S_0}(S_1,S_2,S_3)=(\cos2\widehat\gamma,\sin2\widehat\gamma,0)",
            color=WHITE,
        ).scale(0.56).to_edge(UP, buff=0.30)
        phase_angles = (0, 2 * np.pi / 3, 4 * np.pi / 3)
        phase_colors = (C1, C2, MIX)
        phase_vectors = VGroup(*[
            Arrow3D(
                start=origin,
                end=axes.c2p(0.78 * np.cos(a), 0.78 * np.sin(a), 0),
                color=c, thickness=0.022,
            )
            for a, c in zip(phase_angles, phase_colors, strict=True)
        ])
        phase_names = VGroup(*[
            MathTex(label, color=c).scale(0.48).move_to(
                axes.c2p(0.98 * np.cos(a), 0.98 * np.sin(a), 0)
            )
            for a, label, c in zip(phase_angles, (r"i_a", r"i_b", r"i_c"), phase_colors, strict=True)
        ])
        concordia = MathTex(
            r"\begin{bmatrix}i_\alpha\\i_\beta\end{bmatrix}"
            r"=\sqrt{\frac23}\begin{bmatrix}1&-\frac12&-\frac12\\"
            r"0&\frac{\sqrt3}{2}&-\frac{\sqrt3}{2}\end{bmatrix}"
            r"\begin{bmatrix}i_a\\i_b\\i_c\end{bmatrix}",
            color=MIX,
        ).scale(0.40).move_to(RIGHT * 3.9 + DOWN * 0.65)
        labels = Text(
            "STOKES  →  CONCORDIA  →  SC06",
            font_size=18, color=WHITE,
        ).to_edge(DOWN, buff=0.20)

        self.play_for(Create(axes), FadeIn(sphere), run_time=3)
        self.play_for(Create(stokes), FadeIn(point), Write(hud), run_time=3)
        self.begin_ambient_camera_rotation(rate=0.10)
        self.play_for(FadeIn(phase_vectors), FadeIn(phase_names), Write(concordia), run_time=3)
        self.play_for(
            Rotate(stokes, angle=0.58, axis=UP, about_point=origin),
            Rotate(point, angle=0.58, axis=UP, about_point=origin),
            run_time=8,
        )
        self.stop_ambient_camera_rotation()
        self.play_for(Write(labels), run_time=1)
        # Final frame hold: 4 seconds, plus 1 second for the transition title.
        self.end_shot()
