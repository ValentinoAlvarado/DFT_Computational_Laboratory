"""Visual-quality pilot: Fourier epicycles reconstruct a closed complex contour.

The numerical example is a deterministic synthetic Fourier polynomial (S1).
This scene illustrates the construction and truncation; it does not reproduce
experimental data from any of the papers in the corpus.
"""

from __future__ import annotations

import numpy as np
from dft_visuals.composition.safe_frame import assert_within_frame, fit_to_safe_frame
from dft_visuals.fourier.epicycles import build_epicycle_chain
from dft_visuals.geometry.complex_plane import complex_curve_points
from manim import (
    BLUE,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    YELLOW,
    Arrow,
    Axes,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    Flash,
    LaggedStart,
    MathTex,
    MoveAlongPath,
    NumberPlane,
    ORIGIN,
    ReplacementTransform,
    ShowPassingFlash,
    Text,
    ThreeDScene,
    TracedPath,
    ValueTracker,
    VMobject,
    VGroup,
    Write,
    always_redraw,
    config,
    linear,
    smooth,
)

from dft_studio.visualization.fourier_curves import analyze_periodic_curve

CURVE_COEFFICIENTS = {1: 1.10, -2: 0.42, 4: 0.24, 6: 0.10}


def source_curve(parameter: np.ndarray) -> np.ndarray:
    """Closed multi-harmonic contour with known finite Fourier series."""
    return sum(
        coefficient * np.exp(2j * np.pi * harmonic * parameter)
        for harmonic, coefficient in CURVE_COEFFICIENTS.items()
    )


class FourierEpicyclesPilot(ThreeDScene):
    """Pilot with deliberate stages: modal assembly, tracing, then brief 3D reveal."""

    def construct(self) -> None:
        analysis = analyze_periodic_curve(source_curve, max_harmonic=6, sample_count=2048)
        error_k2 = analysis.relative_truncation_rms(2)
        error_k6 = analysis.relative_truncation_rms(6)

        # Keep the mathematics legible: the main construction is planar and
        # orthographic. A short camera movement later reveals depth without
        # tilting the mathematical plane during the explanation.
        self.set_camera_orientation(phi=0, theta=-90, zoom=1.0)
        self.camera.background_color = "#05070C"

        title = Text("UNA CURVA ES LA SUMA DE ARMÓNICOS", font_size=29, weight="BOLD")
        title.to_edge(UP, buff=0.26)
        subtitle = Text("Serie de Fourier compleja · construcción geométrica", font_size=19, color="#AAB7C4")
        subtitle.next_to(title, DOWN, buff=0.10)
        assert_within_frame(title, frame_width=config.frame_width, frame_height=config.frame_height, margin=0.25, name="title")
        assert_within_frame(subtitle, frame_width=config.frame_width, frame_height=config.frame_height, margin=0.25, name="subtitle")

        formula = MathTex(
            r"z_K(t)=\sum_{k=-K}^{K}c_ke^{jk\omega_0t}",
            color="#F4F1E8",
        ).scale(0.78)
        formula.to_edge(DOWN, buff=0.30)
        assert_within_frame(formula, frame_width=config.frame_width, frame_height=config.frame_height, margin=0.25, name="series formula")

        plane = NumberPlane(
            x_range=[-3.5, 3.5, 1], y_range=[-2.8, 2.8, 1],
            x_length=10.7, y_length=5.0,
            background_line_style={"stroke_opacity": 0.13, "stroke_color": "#526274"},
            axis_config={"stroke_opacity": 0.42, "stroke_color": "#9AA8B8"},
        ).shift(DOWN * 0.12)

        source = VMobject()
        source_points = complex_curve_points(analysis.samples[::3], scale=1.28, center=(0, -0.1, 0))
        source_points.append(source_points[0])
        source.set_points_smoothly(source_points)
        source.set_stroke("#657487", width=2.0, opacity=0.65)

        # Persistent overlay is split into non-overlapping zones.
        state = Text(f"K = 2   ·   error L² relativo = {error_k2:.3f}", font_size=19, color="#E8B44D")
        state.to_corner(UR, buff=0.30).shift(DOWN * 0.48)
        assert_within_frame(state, frame_width=config.frame_width, frame_height=config.frame_height, margin=0.25, name="truncation state")
        self.add_fixed_in_frame_mobjects(title, subtitle, formula, state)

        self.play(Write(title), FadeIn(subtitle), run_time=1.4)
        self.play(Write(formula), run_time=1.2)
        self.play(Create(plane), run_time=0.9)
        self.play(Create(source), run_time=1.2)

        # First isolate the two low-order modes. Each is a visibly distinct
        # vector-and-circle pair, with signed rotation retained in the model.
        parameter = ValueTracker(0.0)
        chain = always_redraw(lambda: build_epicycle_chain(
            analysis.coefficients, parameter.get_value(), scale=1.28,
            center=(0.0, -0.1, 0.0), low_order=2, higher_gain=0.0,
            show_radii=True, show_vectors=True,
        )[0])
        endpoint = always_redraw(lambda: Dot(
            build_epicycle_chain(
                analysis.coefficients, parameter.get_value(), scale=1.28,
                center=(0.0, -0.1, 0.0), low_order=2, higher_gain=0.0,
                show_radii=False, show_vectors=False,
            )[1], radius=0.075, color="#FFFFFF",
        ))
        self.add(chain, endpoint)

        trace = TracedPath(lambda: endpoint.get_center(), stroke_color="#59C3C3", stroke_width=4.2)
        self.add(trace)
        self.play(parameter.animate.set_value(1.0), run_time=7.0, rate_func=linear)
        self.wait(0.35)

        # Grow omitted modes continuously, showing how additional coefficients
        # alter the orbit rather than merely replacing one static graph.
        self.play(FadeOut(trace), run_time=0.35)
        parameter.set_value(0.0)
        gain = ValueTracker(0.0)
        full_chain = always_redraw(lambda: build_epicycle_chain(
            analysis.coefficients, parameter.get_value(), scale=1.28,
            center=(0.0, -0.1, 0.0), low_order=2, higher_gain=gain.get_value(),
            show_radii=True, show_vectors=True,
        )[0])
        full_endpoint = always_redraw(lambda: Dot(
            build_epicycle_chain(
                analysis.coefficients, parameter.get_value(), scale=1.28,
                center=(0.0, -0.1, 0.0), low_order=2, higher_gain=gain.get_value(),
                show_radii=False, show_vectors=False,
            )[1], radius=0.075, color="#FFFFFF",
        ))
        self.play(FadeOut(chain), FadeOut(endpoint), FadeIn(full_chain), FadeIn(full_endpoint), run_time=0.8)
        self.play(gain.animate.set_value(1.0), run_time=2.8, rate_func=smooth)

        full_state = Text(f"K = 6   ·   error L² relativo = {error_k6:.3f}", font_size=19, color="#83C77B")
        full_state.to_corner(UR, buff=0.30).shift(DOWN * 0.48)
        assert_within_frame(full_state, frame_width=config.frame_width, frame_height=config.frame_height, margin=0.25, name="full-series state")
        self.add_fixed_in_frame_mobjects(full_state)
        self.play(FadeOut(state), FadeIn(full_state), run_time=0.6)

        full_trace = TracedPath(lambda: full_endpoint.get_center(), stroke_color="#83C77B", stroke_width=4.5)
        self.add(full_trace)
        self.play(parameter.animate.set_value(1.0), run_time=7.0, rate_func=linear)
        self.wait(0.6)

        # A brief spatial reveal: the flat mathematical plane tilts only after
        # the construction is understood. Fixed overlays remain camera-facing.
        self.move_camera(phi=62 * np.pi / 180, theta=-58 * np.pi / 180, run_time=2.4, added_anims=[Flash(full_endpoint, color=YELLOW)])
        self.wait(0.8)
        self.move_camera(phi=0, theta=-90, run_time=1.8)
        self.wait(0.4)
        self.play(FadeOut(full_trace), FadeOut(full_chain), FadeOut(full_endpoint), FadeOut(source), FadeOut(plane), run_time=0.8)
        closing = Text("LA CURVA APARECE: NO SE DIBUJA, SE COMPONE.", font_size=27, weight="BOLD", color="#59C3C3")
        closing.move_to(ORIGIN)
        fit_to_safe_frame(closing, frame_width=config.frame_width, frame_height=config.frame_height, margin=0.4)
        assert_within_frame(closing, frame_width=config.frame_width, frame_height=config.frame_height, margin=0.25, name="closing title")
        self.play(ReplacementTransform(title, closing), FadeOut(subtitle), FadeOut(formula), FadeOut(full_state), run_time=1.3)
        self.play(ShowPassingFlash(Arrow(LEFT * 4.4, RIGHT * 4.4, color=YELLOW).set_stroke(width=5), time_width=0.7), run_time=1.0)
        self.wait(0.5)
