"""Scene 09 — Z plane, ROC, bilinear transform and LTI filters.

The animation consumes the numerical experiment module. No scientific result is
calculated inside construct; scene code only maps computed arrays to geometry.

Render target: 1920x1080, 60 FPS, exactly 210 s (12,600 frames).
"""

from __future__ import annotations

import numpy as np
from manim import (
    DOWN,
    LEFT,
    ORIGIN,
    PI,
    RIGHT,
    UP,
    WHITE,
    Arrow,
    Axes,
    Circle,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    Line,
    MathTex,
    MoveAlongPath,
    MovingCameraScene,
    Polygon,
    Rectangle,
    ReplacementTransform,
    Text,
    Transform,
    VGroup,
    VMobject,
    ValueTracker,
    Write,
    always_redraw,
    config,
)

from dft_studio.experiments.scene_09_z_plane_filters import run_scene09_experiment


BG = "#0B101B"
INK = "#F8FAFC"
CYAN_ACCENT = "#38BDF8"
AMBER_ACCENT = "#F59E0B"
GREEN_ACCENT = "#10B981"
RED_ACCENT = "#E56B78"
MUTED = "#718397"

SHOT_DURATIONS = (40.0, 42.0, 45.0, 44.0, 39.0)


def _curve_from_xy(axes: Axes, x_values: np.ndarray, y_values: np.ndarray, *, stride: int = 1) -> VMobject:
    """Create a vector curve from precomputed experiment arrays."""
    x = np.asarray(x_values)[::stride]
    y = np.asarray(y_values)[::stride]
    curve = VMobject()
    points = [axes.c2p(float(a), float(b)) for a, b in zip(x, y, strict=True)]
    curve.set_points_as_corners(points)
    return curve


def _complex_dot(axes: Axes, value: complex, color: str, radius: float = 0.065) -> Dot:
    point = axes.c2p(float(np.real(value)), float(np.imag(value)))
    return Dot(point, color=color, radius=radius)


class Scene09ZPlaneROCFilters(MovingCameraScene):
    """Five continuous mathematical shots with a frame-locked 210 s budget."""

    duration_s = 210.0
    fps = 60

    def construct(self) -> None:
        config.background_color = BG
        self.camera.background_color = BG
        self.result = run_scene09_experiment()

        self._shot_e9_1_mobius_map()
        self._shot_e9_2_roc_causality_stability()
        self._shot_e9_3_poles_zeros_fir_iir()
        self._shot_e9_4_maf_cascade()
        self._shot_e9_5_microgrid_handoff()

        expected_frames = int(self.duration_s * self.fps)
        actual_frames = round(self.time * self.fps)
        if actual_frames != expected_frames:
            raise RuntimeError(
                f"Scene 09 frame budget mismatch: {actual_frames} != {expected_frames} "
                f"(time={self.time:.9f}s; frame_clock={self.time * self.fps:.9f})"
            )

    def _shot_start(self) -> float:
        return float(self.time)

    def _close_shot(self, start: float, duration: float, drift: np.ndarray | None = None) -> None:
        """Close each shot on an integer frame boundary to prevent cumulative drift."""
        target_frame = round((start + duration) * self.fps)
        elapsed_frame = int(np.floor(float(self.time) * self.fps + 1e-7))
        remaining_frames = target_frame - elapsed_frame
        if remaining_frames < 0:
            raise RuntimeError(
                f"Shot exceeded its {duration:.3f}s frame budget by {-remaining_frames} frames "
                f"(elapsed={self.time * self.fps:.9f} frames)"
            )
        if remaining_frames:
            remaining = remaining_frames / self.fps
            if drift is None:
                self.wait(remaining)
            else:
                self.play(
                    self.camera.frame.animate.shift(drift),
                    run_time=remaining,
                    rate_func=lambda alpha: alpha,
                )
        print(
            f"[Scene09 frame-lock] target={target_frame} "
            f"elapsed={self.time * self.fps:.9f} frames"
        )

    def _shot_e9_1_mobius_map(self) -> None:
        start = self._shot_start()
        s_axes = Axes(
            x_range=[-2_000, 0, 500], y_range=[-3_000, 3_000, 1_000],
            x_length=4.55, y_length=4.25,
            axis_config={"color": MUTED, "stroke_width": 1.0, "include_numbers": False},
        ).shift(LEFT * 3.45 + DOWN * 0.25)
        z_axes = Axes(
            x_range=[-1.5, 1.5, 0.5], y_range=[-1.5, 1.5, 0.5],
            x_length=4.4, y_length=4.25,
            axis_config={"color": MUTED, "stroke_width": 1.0, "include_numbers": False},
        ).shift(RIGHT * 3.35 + DOWN * 0.25)
        s_label = MathTex(r"s=\sigma+j\omega", color=INK).scale(0.62).next_to(s_axes, UP, buff=0.15)
        z_label = MathTex(r"z=re^{j\Omega}", color=CYAN_ACCENT).scale(0.68).next_to(z_axes, UP, buff=0.15)
        lhp = Polygon(
            s_axes.c2p(-2_000, -2_850), s_axes.c2p(0, -2_850),
            s_axes.c2p(0, 2_850), s_axes.c2p(-2_000, 2_850),
            stroke_width=0, fill_color=CYAN_ACCENT, fill_opacity=0.12,
        )
        imaginary_axis = Line(s_axes.c2p(0, -2_800), s_axes.c2p(0, 2_800), color=WHITE, stroke_width=1.5)
        unit_circle = Circle(
            radius=np.linalg.norm(z_axes.c2p(1, 0) - z_axes.c2p(0, 0)),
            color=CYAN_ACCENT, stroke_width=2.2,
        ).move_to(z_axes.c2p(0, 0))
        disk = Circle(
            radius=np.linalg.norm(z_axes.c2p(1, 0) - z_axes.c2p(0, 0)),
            color=CYAN_ACCENT, stroke_opacity=0, fill_color=CYAN_ACCENT, fill_opacity=0.09,
        ).move_to(z_axes.c2p(0, 0))
        exponential_map = MathTex(r"z=e^{sT_s}", color=CYAN_ACCENT).scale(0.68).move_to(ORIGIN + UP * 3.12)
        mapping = MathTex(
            r"s=\frac{2}{T_s}\frac{z-1}{z+1}"
            r"\quad{}\Longleftrightarrow\quad{}z=\frac{1+\frac{T_s}{2}s}{1-\frac{T_s}{2}s}",
            color=AMBER_ACCENT,
        ).scale(0.62).move_to(ORIGIN + UP * 2.55)
        axis_map = MathTex(r"\Re(s)<0\;\longrightarrow\;|z|<1", color=GREEN_ACCENT).scale(0.68).move_to(ORIGIN + DOWN * 2.78)

        self.play(Create(s_axes), Create(z_axes), run_time=2.4)
        self.play(FadeIn(lhp), Create(imaginary_axis), Create(unit_circle), FadeIn(disk), run_time=3.0)
        self.play(Write(s_label), Write(z_label), Write(exponential_map), Write(mapping), run_time=2.6)

        sigma = 700.0
        source_points = [-2_400j, -1_200j, 0j, 1_200j, 2_400j]
        moving_dots = VGroup()
        mapped_dots = VGroup()
        for point in source_points:
            source = -sigma + point
            mapped = (1.0 + 0.5 * self.result.sample_period_s * source) / (1.0 - 0.5 * self.result.sample_period_s * source)
            moving_dots.add(Dot(s_axes.c2p(source.real, source.imag), color=AMBER_ACCENT, radius=0.055))
            mapped_dots.add(_complex_dot(z_axes, mapped, GREEN_ACCENT, radius=0.055))
        self.play(FadeIn(moving_dots), run_time=1.0)
        self.play(*[Transform(source, target) for source, target in zip(moving_dots, mapped_dots, strict=True)], run_time=5.0)
        self.play(Write(axis_map), run_time=1.5)

        pole_transfer_marks = VGroup()
        for analog_pole, digital_pole in zip(self.result.butterworth_analog_poles, self.result.butterworth_digital_poles, strict=True):
            analog_dot = Dot(s_axes.c2p(float(analog_pole.real), float(analog_pole.imag)), color=RED_ACCENT, radius=0.075)
            digital_dot = Dot(z_axes.c2p(float(digital_pole.real), float(digital_pole.imag)), color=GREEN_ACCENT, radius=0.075)
            pole_transfer_marks.add(analog_dot)
            self.play(FadeIn(analog_dot), run_time=0.45)
            self.play(Transform(analog_dot, digital_dot), run_time=1.4)

        omega = np.linspace(-3_000.0, 3_000.0, 401)
        s_boundary = 1j * omega
        z_boundary = (1.0 + 0.5 * self.result.sample_period_s * s_boundary) / (1.0 - 0.5 * self.result.sample_period_s * s_boundary)
        boundary = VMobject(color=AMBER_ACCENT, stroke_width=2.1)
        boundary.set_points_as_corners([z_axes.c2p(float(value.real), float(value.imag)) for value in z_boundary])
        self.play(Create(boundary), run_time=4.2)
        self.play(
            FadeOut(
                VGroup(
                    s_axes, z_axes, lhp, imaginary_axis, unit_circle, disk,
                    moving_dots, pole_transfer_marks, boundary,
                )
            ),
            run_time=1.5,
        )
        self.play(FadeOut(VGroup(s_label, z_label, exponential_map, mapping, axis_map)), run_time=0.8)
        self._close_shot(start, SHOT_DURATIONS[0], drift=LEFT * 0.25)

    def _shot_e9_2_roc_causality_stability(self) -> None:
        start = self._shot_start()
        plane = Axes(
            x_range=[-1.6, 1.6, 0.5], y_range=[-1.35, 1.35, 0.5],
            x_length=6.6, y_length=5.2,
            axis_config={"color": MUTED, "stroke_width": 1.0, "include_numbers": False},
        ).shift(LEFT * 1.85 + DOWN * 0.15)
        circle = Circle(radius=np.linalg.norm(plane.c2p(1, 0) - plane.c2p(0, 0)), color=CYAN_ACCENT, stroke_width=2.0).move_to(plane.c2p(0, 0))
        pole_a, pole_b = 0.62, 1.18
        pole_dots = VGroup(_complex_dot(plane, pole_a, RED_ACCENT), _complex_dot(plane, pole_b, RED_ACCENT))
        roc_outside = Circle(radius=1.42 * np.linalg.norm(plane.c2p(1, 0) - plane.c2p(0, 0)), color=GREEN_ACCENT, stroke_width=1.0).move_to(plane.c2p(0, 0))
        roc_inside = Circle(radius=0.48 * np.linalg.norm(plane.c2p(1, 0) - plane.c2p(0, 0)), color=AMBER_ACCENT, stroke_width=1.0).move_to(plane.c2p(0, 0))
        formula = MathTex(
            r"X(z)=\frac{1}{1-az^{-1}},\quad a\ne0",
            color=INK,
        ).scale(0.8).to_edge(UP, buff=0.35)
        right_causal = MathTex(r"a^n u[n]\;\Longleftrightarrow\;|z|>|a|", color=GREEN_ACCENT).scale(0.7).move_to(RIGHT * 3.1 + UP * 1.5)
        left_anticausal = MathTex(r"-a^n u[-n-1]\;\Longleftrightarrow\;|z|<|a|", color=AMBER_ACCENT).scale(0.7).move_to(RIGHT * 3.1 + UP * 0.1)
        stable = MathTex(r"\{z:|z|=1\}\subseteq\mathrm{ROC}", color=CYAN_ACCENT).scale(0.72).move_to(RIGHT * 3.1 + DOWN * 1.2)
        labels = VGroup(right_causal, left_anticausal, stable)
        self.play(Create(plane), Create(circle), run_time=2.3)
        self.play(Write(formula), run_time=1.2)
        self.play(FadeIn(pole_dots), Create(roc_outside), run_time=2.0)
        self.play(Write(right_causal), run_time=1.8)
        self.play(Transform(roc_outside, roc_inside), run_time=3.0)
        self.play(Write(left_anticausal), run_time=1.8)
        unit_circle_reference = DashedLine(
            plane.c2p(-1.4, 0), plane.c2p(1.4, 0), color=WHITE
        )
        self.play(Create(unit_circle_reference), run_time=1.0)
        self.play(Write(stable), run_time=2.0)
        condition = MathTex(r"\text{Causal rational: }|p_i|<1", color=GREEN_ACCENT).scale(0.75).to_edge(DOWN, buff=0.3)
        self.play(Write(condition), run_time=1.5)
        self.play(
            FadeOut(
                VGroup(
                    plane, circle, pole_dots, roc_outside, formula, labels,
                    condition, unit_circle_reference,
                )
            ),
            run_time=1.4,
        )
        self._close_shot(start, SHOT_DURATIONS[1], drift=RIGHT * 0.25)

    def _shot_e9_3_poles_zeros_fir_iir(self) -> None:
        start = self._shot_start()
        z_axes = Axes(
            x_range=[-1.5, 1.5, 0.5], y_range=[-1.5, 1.5, 0.5],
            x_length=4.0, y_length=3.4,
            axis_config={"color": MUTED, "stroke_width": 0.9, "include_numbers": False},
        ).shift(LEFT * 4.0 + UP * 0.2)
        unit = Circle(radius=np.linalg.norm(z_axes.c2p(1, 0) - z_axes.c2p(0, 0)), color=CYAN_ACCENT, stroke_width=1.6).move_to(z_axes.c2p(0, 0))
        zeros = VGroup(*[_complex_dot(z_axes, value, CYAN_ACCENT, 0.055) for value in self.result.fir_zeros])
        poles = VGroup(*[_complex_dot(z_axes, value, RED_ACCENT, 0.07) for value in self.result.iir_poles])
        zero_key = MathTex(r"\circ\;\mathrm{cero}\qquad\times\;\mathrm{polo}", color=INK).scale(0.62).move_to(LEFT * 4 + DOWN * 2.1)

        mag_axes = Axes(
            x_range=[0, np.pi, np.pi / 2], y_range=[-80, 6, 20],
            x_length=4.5, y_length=2.5,
            axis_config={"color": MUTED, "stroke_width": 0.9, "include_numbers": False},
        ).shift(RIGHT * 0.25 + UP * 1.0)
        phase_axes = Axes(
            x_range=[0, np.pi, np.pi / 2], y_range=[-4, 4, 2],
            x_length=4.5, y_length=2.25,
            axis_config={"color": MUTED, "stroke_width": 0.9, "include_numbers": False},
        ).shift(RIGHT * 0.25 + DOWN * 1.65)
        mag_iir = _curve_from_xy(mag_axes, self.result.omega_rad_per_sample, 20 * np.log10(np.maximum(self.result.iir_magnitude, 1e-9)), stride=4).set_stroke(RED_ACCENT, 2.3)
        mag_fir = _curve_from_xy(mag_axes, self.result.omega_rad_per_sample, 20 * np.log10(np.maximum(self.result.fir_magnitude, 1e-9)), stride=4).set_stroke(CYAN_ACCENT, 2.3)
        phase_iir = _curve_from_xy(phase_axes, self.result.omega_rad_per_sample, self.result.iir_phase_rad, stride=4).set_stroke(RED_ACCENT, 2.0)
        phase_fir = _curve_from_xy(phase_axes, self.result.omega_rad_per_sample, self.result.fir_phase_rad, stride=4).set_stroke(CYAN_ACCENT, 2.0)

        formulas = VGroup(
            MathTex(r"H_{\mathrm{FIR}}(z)=\sum_{k=0}^{M}b_kz^{-k}", color=CYAN_ACCENT),
            MathTex(r"H_{\mathrm{IIR}}(z)=\frac{B(z)}{A(z)}", color=RED_ACCENT),
            MathTex(r"H(z)=C(zI-A)^{-1}B+D", color=INK),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25).scale(0.62).move_to(RIGHT * 3.0 + DOWN * 0.1)
        self.play(Create(z_axes), Create(unit), run_time=2.0)
        self.play(FadeIn(zeros), FadeIn(poles), Write(zero_key), run_time=2.0)
        self.play(Create(mag_axes), Create(phase_axes), run_time=1.6)
        self.play(Create(mag_iir), Create(phase_iir), run_time=3.0)
        self.play(Create(mag_fir), Create(phase_fir), run_time=3.0)
        self.play(FadeIn(formulas), run_time=2.4)
        self.play(self.camera.frame.animate.scale(1.05).shift(RIGHT * 0.15), run_time=2.0)
        self.play(FadeOut(VGroup(z_axes, unit, zeros, poles, zero_key, mag_axes, phase_axes, mag_iir, mag_fir, phase_iir, phase_fir, formulas)), run_time=1.5)
        self._close_shot(start, SHOT_DURATIONS[2])

    def _shot_e9_4_maf_cascade(self) -> None:
        start = self._shot_start()
        title = MathTex(r"H_L(z)=\frac{1}{L}\frac{1-z^{-L}}{1-z^{-1}},\quad H_L(1)=1", color=INK).scale(0.86).to_edge(UP, buff=0.4)
        freq_axes = Axes(
            x_range=[0, 250, 50], y_range=[-100, 4, 20],
            x_length=9.3, y_length=4.3,
            axis_config={"color": MUTED, "stroke_width": 1.0, "include_numbers": False},
        ).shift(DOWN * 0.5)
        one = _curve_from_xy(freq_axes, self.result.maf_frequency_hz, self.result.maf_single_magnitude_db, stride=3).set_stroke(AMBER_ACCENT, 2.0)
        two = _curve_from_xy(freq_axes, self.result.maf_frequency_hz, self.result.maf_double_magnitude_db, stride=3).set_stroke(CYAN_ACCENT, 2.0)
        three = _curve_from_xy(freq_axes, self.result.maf_frequency_hz, self.result.maf_magnitude_db, stride=3).set_stroke(GREEN_ACCENT, 2.3)
        legend = VGroup(
            Text("1 MAF", font_size=22, color=AMBER_ACCENT),
            Text("2 MAF", font_size=22, color=CYAN_ACCENT),
            Text("3 MAF", font_size=22, color=GREEN_ACCENT),
        ).arrange(RIGHT, buff=0.5).to_edge(DOWN, buff=0.25)
        comparison = MathTex(r"5\,\mathrm{ms}\rightarrow10\,\mathrm{ms}\rightarrow5\,\mathrm{ms}", color=INK).scale(0.7).next_to(title, DOWN, buff=0.18)
        self.play(Write(title), Create(freq_axes), run_time=2.2)
        self.play(Write(comparison), run_time=1.2)
        self.play(Create(one), run_time=3.0)
        self.play(Create(two), run_time=3.0)
        self.play(Create(three), FadeIn(legend), run_time=4.0)
        classical = _curve_from_xy(freq_axes, self.result.maf_frequency_hz, self.result.maf_classical_lp_magnitude_db, stride=3).set_stroke(WHITE, 1.5)
        note = Text("RC S1 · referencia sintética", font_size=17, color=MUTED).to_edge(LEFT).shift(DOWN * 2.9)
        self.play(Create(classical), FadeIn(note), run_time=2.0)
        self.play(FadeOut(VGroup(title, freq_axes, one, two, three, classical, legend, comparison, note)), run_time=1.5)
        self._close_shot(start, SHOT_DURATIONS[3], drift=LEFT * 0.2)

    def _shot_e9_5_microgrid_handoff(self) -> None:
        start = self._shot_start()
        axes = Axes(
            x_range=[0, 0.6, 0.1], y_range=[-1.5, 1.5, 0.5],
            x_length=10.5, y_length=4.5,
            axis_config={"color": MUTED, "stroke_width": 0.9, "include_numbers": False},
        ).shift(DOWN * 0.25)
        time = self.result.microgrid.time_s
        signal = self.result.microgrid.signal
        curve = _curve_from_xy(axes, time, signal, stride=2).set_stroke(CYAN_ACCENT, 2.0)
        freq_axes = Axes(
            x_range=[40, 80, 10], y_range=[0, 1.2, 0.2],
            x_length=10.5, y_length=2.6,
            axis_config={"color": MUTED, "stroke_width": 0.9, "include_numbers": False},
        ).shift(DOWN * 1.8)
        spectrum = _curve_from_xy(freq_axes, self.result.microgrid.spectrum_frequency_hz, self.result.microgrid.spectrum_magnitude, stride=1).set_stroke(AMBER_ACCENT, 2.0)
        title = MathTex(r"f_0(t):60\;\longrightarrow\;64\;\mathrm{Hz}", color=INK).scale(1.0).to_edge(UP)
        self.play(Write(title), Create(axes), run_time=2.0)
        self.play(Create(curve), run_time=5.0)
        self.play(Transform(curve, spectrum), run_time=5.0)
        self.play(self.camera.frame.animate.scale(0.82), run_time=2.0)
        self.play(FadeOut(axes), run_time=0.8)
        self.add(freq_axes, curve)
        self.play(Create(spectrum), run_time=3.0)
        label = Text("L-TPAS · lazo abierto", font_size=19, color=GREEN_ACCENT).to_edge(DOWN)
        self.play(FadeIn(label), run_time=1.0)
        self._close_shot(start, SHOT_DURATIONS[4], drift=RIGHT * 0.18)


def validate_scene09_frame_budget() -> int:
    """Return the contractual frame budget without rendering."""
    frames = round(sum(SHOT_DURATIONS) * 60)
    if len(SHOT_DURATIONS) != 5 or sum(SHOT_DURATIONS) != 210.0 or frames != 12_600:
        raise RuntimeError("Scene 09 does not satisfy its exact frame budget")
    return frames
