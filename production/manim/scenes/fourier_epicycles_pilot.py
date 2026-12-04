"""Visual-quality pilot: a closed curve reconstructed by complex epicycles.

All plotted values are deterministic synthetic geometry (evidence class S1).
No experimental dataset or publication-specific result is represented.
"""

from __future__ import annotations

import numpy as np
from manim import (
    DEGREES,
    DOWN,
    UP,
    UR,
    Dot,
    FadeIn,
    FadeOut,
    MathTex,
    NumberPlane,
    Text,
    ThreeDScene,
    TracedPath,
    ValueTracker,
    VMobject,
    Write,
    always_redraw,
    config,
    linear,
)

from dft_studio.visualization.fourier_curves import analyze_periodic_curve
from dft_visuals.composition.safe_frame import assert_within_frame
from dft_visuals.fourier.epicycles import build_epicycle_chain
from dft_visuals.geometry.complex_plane import complex_curve_points

CURVE_COEFFICIENTS = {
    1: 1.10,
    -2: 0.42,
    4: 0.24,
    6: 0.10,
}


def source_curve(parameter: np.ndarray) -> np.ndarray:
    """A closed multi-harmonic contour with a known finite Fourier series."""
    return sum(
        coefficient * np.exp(2j * np.pi * harmonic * parameter)
        for harmonic, coefficient in CURVE_COEFFICIENTS.items()
    )


class FourierEpicyclesPilot(ThreeDScene):
    """Animate a complex Fourier series, its epicycles and truncation error."""

    def construct(self) -> None:
        analysis = analyze_periodic_curve(
            source_curve,
            max_harmonic=6,
            sample_count=2048,
        )
        scale = 1.28
        center = (0.0, -0.08, 0.0)
        error_k2 = analysis.relative_truncation_rms(2)
        error_k6 = analysis.relative_truncation_rms(6)

        self.set_camera_orientation(
            phi=74 * DEGREES,
            theta=-72 * DEGREES,
            zoom=0.93,
        )

        title = Text(
            "EPICICLOS: UNA CURVA COMO SUMA DE ARMÓNICOS",
            font_size=27,
            weight="BOLD",
        ).to_edge(UP, buff=0.22)
        coefficient_formula = MathTex(
            r"c_k=\frac{1}{T}\int_0^T z(t)e^{-jk\omega_0t}\,dt,"
            r"\qquad \omega_0=\frac{2\pi}{T}"
        ).scale(0.66)
        coefficient_formula.next_to(title, DOWN, buff=0.12)
        reconstruction_formula = MathTex(
            r"z_K(t)=\sum_{k=-K}^{K}c_ke^{jk\omega_0t},"
            r"\qquad "
            r"\varepsilon_K=\frac{\|z-z_K\|_{L^2}}{\|z\|_{L^2}}"
        ).scale(0.60)
        reconstruction_formula.to_edge(DOWN, buff=0.25)

        status = Text(
            f"TRUNCACIÓN K=2    ·    ERROR RELATIVO = {error_k2:.3f}",
            font_size=18,
            color="#E8B44D",
        ).to_corner(UR, buff=0.32).shift(DOWN * 0.76)

        for label, mobject in (
            ("title", title),
            ("coefficient formula", coefficient_formula),
            ("reconstruction formula", reconstruction_formula),
            ("status", status),
        ):
            assert_within_frame(
                mobject,
                frame_width=config.frame_width,
                frame_height=config.frame_height,
                margin=0.24,
                name=label,
            )

        self.add_fixed_in_frame_mobjects(
            title,
            coefficient_formula,
            reconstruction_formula,
            status,
        )
        self.play(Write(title), run_time=1.2)
        self.play(Write(coefficient_formula), run_time=1.8)

        plane = NumberPlane(
            x_range=[-3, 3, 1],
            y_range=[-3, 3, 1],
            background_line_style={"stroke_opacity": 0.16},
            axis_config={"stroke_opacity": 0.38},
        )
        plane.shift(DOWN * 0.08)
        self.play(FadeIn(plane), run_time=1.0)

        reference = VMobject()
        reference_points = complex_curve_points(
            analysis.samples[::4],
            scale=scale,
            center=center,
        )
        reference_points.append(reference_points[0])
        reference.set_points_smoothly(reference_points)
        reference.set_stroke("#64748B", width=2.0, opacity=0.48)
        self.play(FadeIn(reference), run_time=1.0)

        parameter = ValueTracker(0.0)
        higher_harmonic_gain = ValueTracker(0.0)

        def current_chain():
            return build_epicycle_chain(
                analysis.coefficients,
                parameter.get_value(),
                scale=scale,
                center=center,
                low_order=2,
                higher_gain=higher_harmonic_gain.get_value(),
            )

        chain = always_redraw(lambda: current_chain()[0])
        endpoint = always_redraw(
            lambda: Dot(
                current_chain()[1],
                radius=0.055,
                color="#F4D35E",
            )
        )
        self.add(chain, endpoint)

        partial_trace = TracedPath(
            lambda: endpoint.get_center(),
            stroke_color="#59C3C3",
            stroke_width=3.2,
            dissipating_time=None,
        )
        self.add(partial_trace)
        self.begin_ambient_camera_rotation(rate=0.025)
        self.play(
            parameter.animate.set_value(1.0),
            run_time=8.0,
            rate_func=linear,
        )
        self.wait(0.7)

        self.play(FadeOut(partial_trace), run_time=0.6)
        parameter.set_value(0.0)
        self.play(
            higher_harmonic_gain.animate.set_value(1.0),
            run_time=2.4,
            rate_func=linear,
        )
        full_status = Text(
            f"SERIE COMPLETA K=6    ·    ERROR RELATIVO = {error_k6:.3f}",
            font_size=18,
            color="#83C77B",
        ).to_corner(UR, buff=0.32).shift(DOWN * 0.76)
        assert_within_frame(
            full_status,
            frame_width=config.frame_width,
            frame_height=config.frame_height,
            margin=0.24,
            name="full-series status",
        )
        self.add_fixed_in_frame_mobjects(full_status)
        self.play(FadeOut(status), FadeIn(full_status), run_time=0.8)

        full_trace = TracedPath(
            lambda: endpoint.get_center(),
            stroke_color="#83C77B",
            stroke_width=3.4,
            dissipating_time=None,
        )
        self.add(full_trace)
        self.play(
            parameter.animate.set_value(1.0),
            run_time=8.0,
            rate_func=linear,
        )
        self.wait(1.5)
        self.stop_ambient_camera_rotation()
