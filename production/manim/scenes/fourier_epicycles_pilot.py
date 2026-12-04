"""Scene-specific prototype for complex Fourier epicycles.

All visible typography is mathematical notation, a figure reference, or a
compact scalar metric. The target curve and its coefficients are synthetic S1.
"""

from __future__ import annotations

import numpy as np
from dft_visuals.composition.safe_frame import assert_within_frame
from dft_visuals.fourier.epicycles import build_epicycle_chain
from dft_visuals.geometry.complex_plane import complex_curve_points
from manim import (
    DOWN,
    LEFT,
    UL,
    UR,
    Create,
    Dot,
    FadeOut,
    MathTex,
    NumberPlane,
    ThreeDScene,
    TracedPath,
    ValueTracker,
    VMobject,
    always_redraw,
    config,
    linear,
)

from dft_studio.visualization.fourier_curves import analyze_periodic_curve

CURVE_COEFFICIENTS = {
    0: 0.12 + 0.07j,
    1: 0.94 + 0.20j,
    -2: 0.42 - 0.16j,
    4: 0.30 + 0.06j,
    6: 0.17 - 0.08j,
    11: 0.11 + 0.04j,
    19: 0.075 - 0.052j,
    26: 0.050 + 0.025j,
    32: 0.030 - 0.022j,
}
CURVE_SCALE = 1.0
CURVE_CENTER = (0.0, -0.1, 0.0)
HARMONIC_ORDERS = (1, 3, 9, 32)


def source_curve(parameter: np.ndarray) -> np.ndarray:
    """Return a deterministic, non-real, finite Fourier polynomial."""
    return sum(
        coefficient * np.exp(2j * np.pi * harmonic * parameter)
        for harmonic, coefficient in CURVE_COEFFICIENTS.items()
    )


def _metric_label(order: int, rms_error: float) -> MathTex:
    return (
        MathTex(
            rf"K={order},\quad \operatorname{{RMSE}}={rms_error:.4f}",
            color="#E8B44D",
        )
        .scale(0.58)
        .to_corner(UR, buff=0.35)
    )


def _mode_label(order: int) -> MathTex:
    """Label the harmonic group introduced at each truncation step."""
    labels = {
        1: r"k=0,\,+1",
        3: r"k=-2",
        9: r"k=+4,\,+6",
        32: r"k=+11,\,+19,\,+26,\,+32",
    }
    scale = 0.34 if order == 32 else 0.40
    return MathTex(labels[order], color="#AAB7C4").scale(scale)


class FourierEpicyclesPilot(ThreeDScene):
    """Signed harmonics, endpoint tracing, order refinement and Parseval error."""

    def construct(self) -> None:
        analysis = analyze_periodic_curve(
            source_curve,
            max_harmonic=32,
            sample_count=4096,
        )
        metrics = {
            order: analysis.truncation_rms_parseval(order)
            for order in HARMONIC_ORDERS
        }
        measured = {
            order: analysis.truncation_rms(order)
            for order in HARMONIC_ORDERS
        }
        for order in HARMONIC_ORDERS:
            if not np.isclose(metrics[order], measured[order], atol=1e-11):
                raise RuntimeError("Parseval prediction and sampled RMSE disagree.")

        closure = abs(
            source_curve(np.asarray([0.0]))[0]
            - source_curve(np.asarray([1.0]))[0]
        )
        if closure > 1e-12:
            raise RuntimeError(f"Fourier contour does not close: {closure:.3e}")

        self.set_camera_orientation(phi=0, theta=-90, zoom=1.0)
        self.camera.background_color = "#05070C"

        plane = NumberPlane(
            x_range=[-3.5, 3.5, 1],
            y_range=[-2.5, 2.5, 1],
            x_length=10.5,
            y_length=7.5,
            background_line_style={
                "stroke_opacity": 0.13,
                "stroke_color": "#526274",
            },
            axis_config={
                "stroke_opacity": 0.42,
                "stroke_color": "#9AA8B8",
            },
        )

        source_points = complex_curve_points(
            analysis.samples[::4],
            scale=CURVE_SCALE,
            center=CURVE_CENTER,
        )
        source_points.append(source_points[0])
        source = VMobject()
        source.set_points_smoothly(source_points)
        source.set_stroke("#657487", width=2.0, opacity=0.48)

        full_chain, _ = build_epicycle_chain(
            analysis.coefficients,
            0.0,
            scale=CURVE_SCALE,
            center=CURVE_CENTER,
            max_order=32,
        )
        assert_within_frame(
            plane,
            frame_width=config.frame_width,
            frame_height=config.frame_height,
            margin=0.2,
            name="complex plane",
        )
        assert_within_frame(
            source,
            frame_width=config.frame_width,
            frame_height=config.frame_height,
            margin=0.25,
            name="target contour",
        )
        assert_within_frame(
            full_chain,
            frame_width=config.frame_width,
            frame_height=config.frame_height,
            margin=0.25,
            name="full epicycle chain",
        )

        figure_label = MathTex(r"\text{[2.a]}", color="#F4F1E8").scale(0.68)
        figure_label.to_corner(UL, buff=0.35)
        formula = MathTex(
            r"z_K(t)=\sum_{|k|\leq K}c_ke^{j2\pi kt}",
            color="#F4F1E8",
        ).scale(0.60)
        formula.to_edge(DOWN, buff=0.30)
        metric = _metric_label(1, metrics[1])
        mode_label = _mode_label(1).next_to(
            figure_label, DOWN, buff=0.16, aligned_edge=LEFT
        )

        for item, name in (
            (figure_label, "figure reference"),
            (formula, "series equation"),
            (metric, "RMSE metric"),
            (mode_label, "signed harmonic labels"),
        ):
            assert_within_frame(
                item,
                frame_width=config.frame_width,
                frame_height=config.frame_height,
                margin=0.25,
                name=name,
            )
            self.add_fixed_in_frame_mobjects(item)

        parameter = ValueTracker(0.0)
        order_tracker = ValueTracker(1.0)

        chain = always_redraw(
            lambda: build_epicycle_chain(
                analysis.coefficients,
                parameter.get_value(),
                scale=CURVE_SCALE,
                center=CURVE_CENTER,
                max_order=int(order_tracker.get_value()),
                show_radii=True,
                show_vectors=True,
            )[0]
        )
        endpoint = always_redraw(
            lambda: Dot(
                build_epicycle_chain(
                    analysis.coefficients,
                    parameter.get_value(),
                    scale=CURVE_SCALE,
                    center=CURVE_CENTER,
                    max_order=int(order_tracker.get_value()),
                    show_radii=False,
                    show_vectors=False,
                )[1],
                radius=0.06,
                color="#FFFFFF",
            )
        )

        self.play(Create(plane), run_time=1.0)
        self.play(Create(source), run_time=1.2)
        self.add(chain, endpoint)

        trace = None
        for index, order in enumerate(HARMONIC_ORDERS):
            if index:
                self.play(
                    FadeOut(trace),
                    order_tracker.animate.set_value(float(order)),
                    parameter.animate.set_value(0.0),
                    run_time=0.9,
                )
                new_figure = r"\text{[2.b]}" if order == 3 else r"\text{[2.c]}"
                figure_label.become(
                    MathTex(new_figure, color="#F4F1E8")
                    .scale(0.68)
                    .to_corner(UL, buff=0.35)
                )
                metric.become(_metric_label(order, metrics[order]))
                mode_label.become(
                    _mode_label(order).next_to(
                        figure_label, DOWN, buff=0.16, aligned_edge=LEFT
                    )
                )

            trace = TracedPath(
                lambda: endpoint.get_center(),
                stroke_color="#59C3C3" if index < 3 else "#83C77B",
                stroke_width=4.0,
            )
            self.add(trace)
            self.play(
                parameter.animate.set_value(1.0),
                run_time=3.0,
                rate_func=linear,
            )

        self.wait(0.35)
        self.move_camera(
            phi=62 * np.pi / 180,
            theta=-58 * np.pi / 180,
            run_time=1.8,
        )
        self.wait(0.5)
        self.move_camera(phi=0, theta=-90, run_time=1.3)
        self.wait(0.35)
        self.play(
            FadeOut(trace),
            FadeOut(chain),
            FadeOut(endpoint),
            FadeOut(source),
            FadeOut(plane),
            run_time=0.7,
        )
