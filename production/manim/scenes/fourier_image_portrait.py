"""20-second Fourier line-portrait pilot with independent main/detail cameras."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from manim import (
    Arrow,
    Circle,
    Dot,
    FadeIn,
    FadeOut,
    Line,
    MathTex,
    MovingCameraScene,
    Text,
    TracedPath,
    ValueTracker,
    VGroup,
    VMobject,
    always_redraw,
    linear,
)

from dft_studio.visualization.fourier_image import (
    FourierTrace,
    VectorContour,
    build_fourier_trace,
    evaluate_fourier,
    load_svg_contours,
)

ROOT = Path(__file__).resolve().parents[3]
REFERENCE = ROOT / "assets" / "illustrations" / "portrait_line_art.svg"
SAMPLES = 320
MAX_HARMONIC = 40
FRAME_WIDTH = 14.222
BG = "#07111D"
GRID = "#223448"
SIGNAL = "#EAF2F6"
POSITIVE = "#45C8DF"
NEGATIVE = "#F0A56B"
ZERO = "#E9C77B"
ACTIVE = "#F9FCFF"
TRAIL = "#7CF1D8"
ERROR = "#F18AA4"


def load_traces() -> tuple[list[FourierTrace], tuple[float, float, float, float]]:
    contours, view_box = load_svg_contours(REFERENCE)
    x0, y0, width, height = view_box
    scale = 7.0 / height
    cx, cy = x0 + width / 2.0, y0 + height / 2.0
    traces: list[FourierTrace] = []
    for item in contours:
        points = np.asarray(item.points, dtype=float).copy()
        # Center and flip SVG's downward-positive y axis into the complex plane.
        points[:, 0] = (points[:, 0] - cx) * scale
        points[:, 1] = (cy - points[:, 1]) * scale
        transformed = VectorContour(
            contour_id=item.contour_id,
            points=points,
            closed=item.closed,
            category=item.category,
            color=item.color,
        )
        traces.append(
            build_fourier_trace(
                transformed,
                sample_count=SAMPLES,
                max_harmonic=MAX_HARMONIC,
            )
        )
    return traces, view_box


def point(value: complex) -> np.ndarray:
    return np.array([float(np.real(value)), float(np.imag(value)), 0.0])


def target_path(trace: FourierTrace, *, color: str, opacity: float = 0.24) -> VMobject:
    source = trace.points[: trace.sample_count] if not trace.closed else trace.points
    values = np.asarray([point(complex(value)) for value in source])
    if trace.closed:
        values = np.vstack((values, values[0]))
    path = VMobject()
    path.set_points_as_corners(values)
    path.set_stroke(color=color, width=1.1, opacity=opacity)
    return path


def category_order(traces: list[FourierTrace]) -> list[str]:
    order = ["silhouette", "detail", "feature"]
    return [name for name in order if any(item.category == name for item in traces)]


def active_coefficients(trace: FourierTrace, order: float) -> dict[int, complex]:
    """Continuously activate harmonics with a shared spectral-order tracker."""
    return {
        harmonic: coefficient * float(np.clip(order + 1.0 - abs(harmonic), 0.0, 1.0))
        for harmonic, coefficient in trace.coefficients.items()
        if order + 1.0 - abs(harmonic) > 1e-3
    }


def make_endpoint(
    trace: FourierTrace,
    tracker: ValueTracker,
    order_tracker: ValueTracker,
) -> Dot:
    initial = complex(evaluate_fourier(trace.coefficients, 0.0))
    marker = Dot(point(initial), radius=0.045, color=ACTIVE)

    def move(mobject: Dot) -> None:
        coefficients = active_coefficients(trace, order_tracker.get_value())
        value = complex(evaluate_fourier(coefficients, tracker.get_value()))
        mobject.move_to(point(value))

    marker.add_updater(move)
    return marker


class FourierPortraitMainCamera(MovingCameraScene):
    """The actual portrait appears only as the independent Fourier strokes are traced."""

    def construct(self) -> None:
        self.camera.background_color = BG
        self.camera.frame.set(width=FRAME_WIDTH).move_to([0, 0, 0])
        traces, _ = load_traces()
        axes = VGroup(
            Line([-3.8, 0, 0], [3.8, 0, 0], color=GRID, stroke_width=0.7).set_opacity(0.35),
            Line([0, -3.55, 0], [0, 3.55, 0], color=GRID, stroke_width=0.7).set_opacity(0.35),
        )
        heading = Text("FOURIER IMAGE SYNTHESIS", font_size=22, color=SIGNAL)
        heading.to_corner(np.array([-1.0, 1.0, 0.0]), buff=0.28)
        formula = MathTex(r"z_K(t)=\sum_{|k|\leq K}c_ke^{j2\pi kt}", color=SIGNAL).scale(0.58)
        formula.to_edge(np.array([1.0, -1.0, 0.0]), buff=0.28)
        self.add(axes, heading, formula)

        total_trace_count = len(traces)
        stage_times = {"silhouette": 4.6, "detail": 3.3, "feature": 6.7}
        for category in category_order(traces):
            selected = [item for item in traces if item.category == category]
            trackers: list[ValueTracker] = []
            markers: list[Dot] = []
            order_tracker = ValueTracker(0.0)
            for trace in selected:
                tracker = ValueTracker(0.0)
                marker = make_endpoint(trace, tracker, order_tracker)
                trackers.append(tracker)
                markers.append(marker)
                self.add(marker)
            label = Text(
                f"{category.upper()}  /  {len(selected):02d} INDEPENDENT TRACES",
                font_size=15,
                color="#93A9BC",
            ).to_corner(np.array([-1.0, 1.0, 0.0]), buff=0.28)
            self.add(label)
            trails = [
                TracedPath(
                    marker.get_center,
                    stroke_color=trace.color,
                    stroke_width=2.7 if category == "silhouette" else 2.2,
                    stroke_opacity=[0.12, 0.98],
                )
                for marker, trace in zip(markers, selected, strict=True)
            ]
            self.add(*trails)
            animations = [
                tracker.animate.set_value(trace.draw_end)
                for tracker, trace in zip(trackers, selected, strict=True)
            ]
            animations.append(order_tracker.animate.set_value(MAX_HARMONIC))
            if category == "detail":
                animations.append(
                    self.camera.frame.animate.set(width=8.5).move_to([0.0, 0.65, 0.0])
                )
            if category == "feature":
                animations.append(
                    self.camera.frame.animate.set(width=7.4).move_to([0.0, 0.05, 0.0])
                )
            self.play(
                *animations,
                run_time=stage_times[category],
                rate_func=linear,
            )
            self.remove(*markers, label)
            for marker in markers:
                marker.clear_updaters()
            if category == "feature":
                self.play(FadeOut(formula), run_time=0.3)

        self.wait(0.4)
        target = VGroup(*(target_path(item, color=SIGNAL, opacity=0.27) for item in traces))
        comparison = Text(
            "TARGET / RECONSTRUCTION  |  "
            f"{total_trace_count} TRACES  |  K = {MAX_HARMONIC}",
            font_size=14,
            color="#A9BAC8",
        ).to_edge(np.array([0.0, -1.0, 0.0]), buff=0.24)
        self.play(
            FadeIn(target),
            FadeIn(comparison),
            self.camera.frame.animate.set(width=FRAME_WIDTH).move_to([0, 0, 0]),
            run_time=3.7,
            rate_func=linear,
        )
        self.wait(1.0)


class FourierPortraitEpicycleCamera(MovingCameraScene):
    """A synchronized close-up exposes the head-to-tail vector sum of one contour."""

    def chain_geometry(self, trace: FourierTrace, phase: float, order: float) -> VGroup:
        group = VGroup()
        position = 0j
        ordered = sorted(trace.coefficients, key=lambda k: (abs(k), k < 0))
        for harmonic in ordered:
            activation = float(np.clip(order + 1.0 - abs(harmonic), 0.0, 1.0))
            if activation <= 1e-3:
                continue
            coefficient = trace.coefficients[harmonic]
            vector = coefficient * activation * np.exp(
                2j * np.pi * harmonic * phase
            )
            start, end = position, position + vector
            color = ZERO if harmonic == 0 else (POSITIVE if harmonic > 0 else NEGATIVE)
            radius = abs(coefficient) * activation
            if radius > 0.015:
                circle = Circle(radius=radius, color=color, stroke_width=0.75)
                circle.move_to(point(start))
                circle.set_stroke(opacity=0.22)
                group.add(circle)
            if abs(vector) > 0.004:
                arrow = Arrow(
                    point(start),
                    point(end),
                    buff=0,
                    color=color,
                    stroke_width=1.9 if radius > 0.025 else 1.0,
                    max_tip_length_to_length_ratio=0.24,
                )
                group.add(arrow)
            group.add(Dot(point(end), radius=0.018 if radius > 0.025 else 0.010, color=color))
            position = end
        group.add(Dot(point(position), radius=0.075, color=ACTIVE))
        return group

    def construct(self) -> None:
        self.camera.background_color = BG
        self.camera.frame.set(width=FRAME_WIDTH).move_to([0, 0, 0])
        traces, _ = load_traces()
        trace = next(item for item in traces if item.contour_id == "hair-silhouette")
        phase = ValueTracker(0.0)
        order = ValueTracker(0.0)

        axes = VGroup(
            Arrow([-5.7, 0, 0], [5.6, 0, 0], buff=0, color="#60778D", stroke_width=1.0),
            Arrow([0, -3.3, 0], [0, 3.3, 0], buff=0, color="#60778D", stroke_width=1.0),
            Text("Re", font_size=14, color="#9DB0C1").move_to([5.3, -0.22, 0]),
            Text("Im", font_size=14, color="#9DB0C1").move_to([0.22, 3.05, 0]),
        )
        title = Text(
            "VECTOR SYNTHESIS / ACTIVE CONTOUR",
            font_size=18,
            color=SIGNAL,
        ).to_edge(np.array([0.0, 1.0, 0.0]), buff=0.26)
        equation = MathTex(
            r"v_k(t)=c_ke^{j2\pi kt}",
            r"\qquad z_K(t)=\boldsymbol{\phi}(t)^T\mathbf c",
            color=SIGNAL,
        ).scale(0.52)
        equation.move_to([-3.95, 2.45, 0])
        build_label = always_redraw(
            lambda: MathTex(
                rf"\kappa={order.get_value():.1f}", color=ZERO
            ).scale(0.70).move_to([4.7, 2.45, 0])
        )
        chain = always_redraw(
            lambda: self.chain_geometry(trace, phase.get_value(), order.get_value())
        )
        endpoint = always_redraw(
            lambda: Dot(
                point(
                    complex(
                        evaluate_fourier(
                            active_coefficients(trace, order.get_value()),
                            phase.get_value(),
                        )
                    )
                ),
                radius=0.085,
                color=TRAIL,
            )
        )
        trail = TracedPath(
            endpoint.get_center,
            stroke_color=TRAIL,
            stroke_width=2.8,
            dissipating_time=2.8,
            stroke_opacity=[0.0, 0.95],
        )
        coefficient = trace.coefficients[1]
        coefficient_label = MathTex(
            rf"k=+1,\quad |c_1|={abs(coefficient):.3f},\quad "
            rf"\arg(c_1)={np.angle(coefficient):.2f},\quad \omega_1=2\pi",
            color=POSITIVE,
        ).scale(0.43).to_edge(np.array([0.0, -1.0, 0.0]), buff=0.22)
        self.add(axes, title, equation, build_label, chain, endpoint, trail, coefficient_label)
        self.play(order.animate.set_value(MAX_HARMONIC), run_time=4.0, rate_func=linear)
        self.play(
            phase.animate.set_value(0.52),
            self.camera.frame.animate.set(width=8.3).move_to([0.0, 0.35, 0.0]),
            run_time=8.0,
            rate_func=linear,
        )
        self.play(
            phase.animate.set_value(1.0),
            self.camera.frame.animate.set(width=FRAME_WIDTH).move_to([0.0, 0.0, 0.0]),
            run_time=6.0,
            rate_func=linear,
        )
        self.wait(2.0)
