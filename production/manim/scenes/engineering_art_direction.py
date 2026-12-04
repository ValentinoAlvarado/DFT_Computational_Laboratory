"""Four independent camera passes for the DFT-STUDIO engineering art-direction proof.

All passes use the same 12-second normalized timeline and deterministic Fourier
objects. They are rendered separately and synchronized by frame index before
the four-view master is composed with FFmpeg.
"""

from __future__ import annotations

from collections.abc import Mapping

import numpy as np
from manim import (
    DOWN,
    LEFT,
    ORIGIN,
    UP,
    Arc,
    Arrow,
    Circle,
    DashedLine,
    Dot,
    Line,
    MathTex,
    MovingCameraScene,
    Text,
    ValueTracker,
    VGroup,
    VMobject,
    always_redraw,
    interpolate_color,
    linear,
)

from dft_studio.visualization.curve_sampling import adaptive_sample_parametric

DURATION = 12.0
FRAME_WIDTH = 14.222
SCENE_SCALE = 2.15

BG = "#07111D"
GRID = "#26384B"
AXIS = "#9AABBD"
CONSTRUCTION = "#70849A"
SIGNAL = "#E9F6FA"
POSITIVE = "#45C8DF"
NEGATIVE = "#F1A45D"
COEFFICIENT = "#E8C77A"
RESULTANT = "#FBFCFF"
RECONSTRUCTION = "#5BD6B5"
ERROR = "#F16B8B"
TRAIL_OLD = "#2C8392"
TRAIL_ACTIVE = "#A6F3EB"

COEFFICIENTS: dict[int, complex] = {
    0: 0.10 + 0.05j,
    1: 0.72 + 0.22j,
    -2: 0.34 - 0.18j,
    3: -0.20 + 0.28j,
    5: 0.13 - 0.11j,
    -6: -0.07 + 0.06j,
    8: 0.045 + 0.03j,
}
LOW_ORDER_COEFFICIENTS = {
    harmonic: value
    for harmonic, value in COEFFICIENTS.items()
    if abs(harmonic) <= 3
}
REAL_PAIR_COEFFICIENT = 0.62 * np.exp(1j * 0.52)


def evaluate_fourier(coefficients: Mapping[int, complex], parameter: float) -> complex:
    """Evaluate a finite Fourier polynomial at one normalized time."""
    if not np.isfinite(parameter):
        raise ValueError("parameter must be finite.")
    return sum(
        coefficient * np.exp(2j * np.pi * harmonic * parameter)
        for harmonic, coefficient in coefficients.items()
    )


def full_contour(parameter: float) -> complex:
    return evaluate_fourier(COEFFICIENTS, parameter)


def low_order_contour(parameter: float) -> complex:
    return evaluate_fourier(LOW_ORDER_COEFFICIENTS, parameter)


def scene_point(value: complex, *, scale: float = SCENE_SCALE) -> np.ndarray:
    return np.array([value.real * scale, value.imag * scale, 0.0], dtype=float)


def sampled_curve(
    function,
    *,
    scale: float = SCENE_SCALE,
    pixels_per_unit: float = 135.0,
) -> VMobject:
    """Build a dense polyline with an explicit screen-space error bound."""
    _parameters, values = adaptive_sample_parametric(
        function,
        pixels_per_unit=pixels_per_unit * scale,
        tolerance_px=0.30,
        max_segment_px=7.0,
    )
    points = np.asarray([scene_point(complex(value), scale=scale) for value in values])
    curve = VMobject()
    curve.set_points_as_corners(points)
    return curve


def engineering_axes(extent: float = 4.6, step: float = 1.0) -> VGroup:
    """Sparse drafting grid with major axes, ticks, origin and coordinate labels."""
    group = VGroup()
    values = np.arange(-extent, extent + 0.001, step)
    for value in values:
        if abs(value) < 1e-9:
            continue
        group.add(
            Line(
                [-extent, value, 0],
                [extent, value, 0],
                color=GRID,
                stroke_width=0.65,
            ).set_opacity(0.28),
            Line(
                [value, -extent, 0],
                [value, extent, 0],
                color=GRID,
                stroke_width=0.65,
            ).set_opacity(0.28),
        )
    group.add(
        Arrow(
            [-extent, 0, 0],
            [extent + 0.18, 0, 0],
            buff=0,
            color=AXIS,
            stroke_width=1.8,
            max_tip_length_to_length_ratio=0.018,
        ),
        Arrow(
            [0, -extent, 0],
            [0, extent + 0.18, 0],
            buff=0,
            color=AXIS,
            stroke_width=1.8,
            max_tip_length_to_length_ratio=0.018,
        ),
        Dot(ORIGIN, radius=0.045, color=RESULTANT),
        Text("Re", font_size=18, color=AXIS).move_to([extent + 0.28, -0.20, 0]),
        Text("Im", font_size=18, color=AXIS).move_to([0.25, extent + 0.28, 0]),
        Text("0", font_size=13, color=AXIS).move_to([-0.18, -0.18, 0]),
    )
    for value in (-4, -2, 2, 4):
        group.add(
            Line([value, -0.075, 0], [value, 0.075, 0], color=AXIS, stroke_width=1.1),
            Line([-0.075, value, 0], [0.075, value, 0], color=AXIS, stroke_width=1.1),
            Text(str(value), font_size=12, color=AXIS).move_to([value, -0.22, 0]),
            Text(str(value), font_size=12, color=AXIS).move_to([-0.24, value, 0]),
        )
    return group


def endpoint_glow(point: np.ndarray, color: str, radius: float = 0.08) -> VGroup:
    """Separate soft halo rings from the sharp geometric endpoint."""
    return VGroup(
        Circle(radius=radius * 3.0, color=color, stroke_width=2.0)
        .move_to(point)
        .set_stroke(opacity=0.13),
        Circle(radius=radius * 1.8, color=color, stroke_width=2.0)
        .move_to(point)
        .set_stroke(opacity=0.30),
        Dot(point, radius=radius, color=RESULTANT),
    )


class CameraPassBase(MovingCameraScene):
    """Each subclass is rendered into its own independent camera stream."""

    def prepare_camera(self) -> None:
        self.camera.background_color = BG
        self.camera.frame.set(width=FRAME_WIDTH)
        self.camera.frame.move_to(ORIGIN)


class ArtDirectionCoefficientCamera(CameraPassBase):
    """Complex plane, coefficient, modulus, argument and orthogonal projections."""

    def construct(self) -> None:
        self.prepare_camera()
        axes = engineering_axes()
        coefficient = COEFFICIENTS[3]
        tip = scene_point(coefficient, scale=4.0)
        foot = np.array([tip[0], 0.0, 0.0])
        radius = abs(coefficient) * 4.0
        angle = float(np.angle(coefficient))

        reference_circle = Circle(radius=radius, color=CONSTRUCTION, stroke_width=1.2)
        reference_circle.set_stroke(opacity=0.48)
        radial = Arrow(
            ORIGIN,
            tip,
            buff=0,
            color=COEFFICIENT,
            stroke_width=5.0,
            max_tip_length_to_length_ratio=0.12,
        )
        real_projection = DashedLine(
            ORIGIN,
            foot,
            color=POSITIVE,
            stroke_width=2.1,
            dash_length=0.10,
        ).set_opacity(0.92)
        imag_projection = DashedLine(
            foot,
            tip,
            color=NEGATIVE,
            stroke_width=2.1,
            dash_length=0.10,
        ).set_opacity(0.92)
        right_angle = VMobject()
        right_angle.set_points_as_corners(
            [
                foot,
                foot + np.array([0.18, 0.0, 0.0]),
                foot + np.array([0.18, 0.18, 0.0]),
                foot + np.array([0.0, 0.18, 0.0]),
            ]
        )
        right_angle.set_stroke(color=RESULTANT, width=1.3, opacity=0.85)
        angle_arc = Arc(
            radius=0.58,
            start_angle=0.0,
            angle=angle,
            color=COEFFICIENT,
            stroke_width=3.0,
        ).move_to(ORIGIN)
        marker = endpoint_glow(tip, COEFFICIENT, radius=0.07)
        labels = VGroup(
            MathTex(r"c_3", color=COEFFICIENT).scale(0.74).next_to(tip, UP, buff=0.16),
            MathTex(r"|c_3|=0.344", color=COEFFICIENT)
            .scale(0.55)
            .move_to([0.65, -1.05, 0]),
            MathTex(r"\arg(c_3)=2.191\ \mathrm{rad}", color=COEFFICIENT)
            .scale(0.52)
            .move_to([1.65, 1.95, 0]),
            MathTex(r"\operatorname{Re}(c_3)", color=POSITIVE)
            .scale(0.48)
            .next_to(foot, DOWN, buff=0.18),
            MathTex(r"\operatorname{Im}(c_3)", color=NEGATIVE)
            .scale(0.48)
            .next_to(foot, LEFT, buff=0.18),
        )
        self.add(axes, reference_circle, real_projection, imag_projection, right_angle)
        self.add(radial, angle_arc, marker, labels)
        self.wait(4.0)
        self.play(
            self.camera.frame.animate.set(width=7.2).move_to(tip),
            run_time=3.0,
            rate_func=linear,
        )
        self.wait(2.0)
        self.play(
            self.camera.frame.animate.set(width=FRAME_WIDTH).move_to(ORIGIN),
            run_time=3.0,
            rate_func=linear,
        )


class ArtDirectionRotationCamera(CameraPassBase):
    """Two equal-frequency conjugate vectors rotating in opposite directions."""

    def construct(self) -> None:
        self.prepare_camera()
        phase = ValueTracker(0.0)
        radius = abs(REAL_PAIR_COEFFICIENT) * 1.65
        positive_center = np.array([-2.25, 0.0, 0.0])
        negative_center = np.array([2.25, 0.0, 0.0])
        positive_orbit = Circle(radius=radius, color=POSITIVE, stroke_width=1.3)
        positive_orbit.move_to(positive_center).set_stroke(opacity=0.40)
        negative_orbit = Circle(radius=radius, color=NEGATIVE, stroke_width=1.3)
        negative_orbit.move_to(negative_center).set_stroke(opacity=0.40)

        def make_vector(center: np.ndarray, harmonic: int, color: str) -> VGroup:
            coefficient = (
                REAL_PAIR_COEFFICIENT
                if harmonic > 0
                else np.conjugate(REAL_PAIR_COEFFICIENT)
            )
            value = coefficient * np.exp(2j * np.pi * harmonic * phase.get_value())
            tip = center + np.array([value.real, value.imag, 0.0]) * 1.65
            return VGroup(
                Arrow(
                    center,
                    tip,
                    buff=0,
                    color=color,
                    stroke_width=5.0,
                    max_tip_length_to_length_ratio=0.15,
                ),
                endpoint_glow(tip, color, radius=0.07),
            )

        positive_vector = always_redraw(
            lambda: make_vector(positive_center, 1, POSITIVE)
        )
        negative_vector = always_redraw(
            lambda: make_vector(negative_center, -1, NEGATIVE)
        )
        positive_arc = always_redraw(
            lambda: Arc(
                radius=0.44,
                start_angle=0.0,
                angle=max(0.025, 2.0 * np.pi * phase.get_value()),
                color=POSITIVE,
                stroke_width=2.1,
            ).move_to(positive_center)
        )
        negative_arc = always_redraw(
            lambda: Arc(
                radius=0.44,
                start_angle=0.0,
                angle=min(-0.025, -2.0 * np.pi * phase.get_value()),
                color=NEGATIVE,
                stroke_width=2.1,
            ).move_to(negative_center)
        )
        labels = VGroup(
            MathTex(r"k=+1,\quad \omega=+\omega_0", color=POSITIVE)
            .scale(0.55)
            .move_to([-2.25, -2.05, 0]),
            MathTex(r"k=-1,\quad \omega=-\omega_0", color=NEGATIVE)
            .scale(0.55)
            .move_to([2.25, -2.05, 0]),
            MathTex(r"v_k(t)=c_ke^{jk\omega_0t}", color=SIGNAL)
            .scale(0.60)
            .to_edge(UP, buff=0.28),
        )
        self.add(
            positive_orbit,
            negative_orbit,
            positive_arc,
            negative_arc,
            positive_vector,
            negative_vector,
            labels,
        )
        self.play(phase.animate.set_value(0.5), run_time=6.0, rate_func=linear)
        self.play(
            phase.animate.set_value(0.75),
            self.camera.frame.animate.set(width=7.6).move_to(positive_center),
            run_time=3.0,
            rate_func=linear,
        )
        self.play(
            phase.animate.set_value(1.0),
            self.camera.frame.animate.set(width=FRAME_WIDTH).move_to(ORIGIN),
            run_time=3.0,
            rate_func=linear,
        )


class ArtDirectionTrajectoryCamera(CameraPassBase):
    """Adaptive Fourier contour, temporal gradient, active endpoint and decay."""

    def construct(self) -> None:
        self.prepare_camera()
        full_curve = sampled_curve(full_contour)
        full_curve.set_stroke(color=SIGNAL, width=1.7, opacity=0.28)
        tracker = ValueTracker(0.0)
        trail_duration = 3.0
        trail_window = trail_duration / DURATION
        segment_count = 240
        decay_rate = 0.82
        trail = VGroup()

        for index in range(segment_count):
            segment = Line(ORIGIN, ORIGIN, stroke_width=3.0).set_opacity(0.0)

            def update_segment(mobject, _dt, segment_index=index) -> None:
                current = tracker.get_value()
                interval = trail_window / segment_count
                start = current - trail_window + segment_index * interval
                end = start + interval
                if start < 0.0 or end > current + 1e-12:
                    mobject.set_opacity(0.0)
                    return
                midpoint = 0.5 * (start + end)
                age_seconds = max(0.0, (current - midpoint) * DURATION)
                opacity = float(np.exp(-decay_rate * age_seconds))
                p0 = scene_point(full_contour(start))
                p1 = scene_point(full_contour(end))
                mobject.put_start_and_end_on(p0, p1)
                gradient_position = segment_index / max(segment_count - 1, 1)
                color = interpolate_color(TRAIL_OLD, TRAIL_ACTIVE, gradient_position)
                mobject.set_stroke(color=color, width=3.25, opacity=opacity)

            segment.add_updater(update_segment)
            trail.add(segment)

        endpoint = always_redraw(
            lambda: endpoint_glow(
                scene_point(full_contour(tracker.get_value())),
                TRAIL_ACTIVE,
                radius=0.09,
            )
        )
        label = MathTex(
            r"z(t)=\sum_k c_ke^{jk\omega_0t}",
            color=SIGNAL,
        ).scale(0.66).to_edge(UP, buff=0.30)
        self.add(full_curve, trail, endpoint, label)
        self.play(tracker.animate.set_value(0.5), run_time=6.0, rate_func=linear)
        focus = scene_point(full_contour(0.5))
        self.play(
            tracker.animate.set_value(0.75),
            self.camera.frame.animate.set(width=8.4).move_to(focus),
            run_time=3.0,
            rate_func=linear,
        )
        self.play(
            tracker.animate.set_value(1.0),
            self.camera.frame.animate.set(width=FRAME_WIDTH).move_to(ORIGIN),
            run_time=3.0,
            rate_func=linear,
        )


class ArtDirectionReconstructionCamera(CameraPassBase):
    """Original and truncated curves with a live geometric residual."""

    def construct(self) -> None:
        self.prepare_camera()
        original_curve = sampled_curve(full_contour)
        original_curve.set_stroke(color=SIGNAL, width=2.2, opacity=0.82)
        reconstructed_curve = sampled_curve(low_order_contour)
        reconstructed_curve.set_stroke(color=RECONSTRUCTION, width=3.2, opacity=0.98)

        tracker = ValueTracker(0.0)

        def active_points() -> tuple[np.ndarray, np.ndarray]:
            time_value = tracker.get_value()
            target = scene_point(full_contour(time_value))
            reconstruction = scene_point(low_order_contour(time_value))
            return target, reconstruction

        residual = always_redraw(
            lambda: DashedLine(
                active_points()[1],
                active_points()[0],
                color=ERROR,
                stroke_width=3.0,
                dash_length=0.09,
            )
        )
        target_marker = always_redraw(
            lambda: endpoint_glow(active_points()[0], SIGNAL, radius=0.075)
        )
        reconstruction_marker = always_redraw(
            lambda: endpoint_glow(active_points()[1], RECONSTRUCTION, radius=0.075)
        )
        projection = always_redraw(
            lambda: DashedLine(
                active_points()[0],
                np.array([active_points()[0][0], 0.0, 0.0]),
                color=CONSTRUCTION,
                stroke_width=1.5,
                dash_length=0.08,
            )
        )
        labels = VGroup(
            MathTex(r"z(t)", color=SIGNAL).scale(0.65).move_to([-3.55, 2.75, 0]),
            MathTex(r"z_3(t)", color=RECONSTRUCTION).scale(0.65).move_to([3.55, 2.75, 0]),
            MathTex(r"\Delta z(t)", color=ERROR).scale(0.60).move_to([0.0, -3.15, 0]),
        )
        self.add(
            engineering_axes(),
            original_curve,
            reconstructed_curve,
            projection,
            residual,
            target_marker,
            reconstruction_marker,
            labels,
        )
        self.play(tracker.animate.set_value(0.5), run_time=6.0, rate_func=linear)
        midpoint_target, midpoint_approx = active_points()
        focus = 0.5 * (midpoint_target + midpoint_approx)
        self.play(
            tracker.animate.set_value(0.75),
            self.camera.frame.animate.set(width=7.8).move_to(focus),
            run_time=3.0,
            rate_func=linear,
        )
        self.play(
            tracker.animate.set_value(1.0),
            self.camera.frame.animate.set(width=FRAME_WIDTH).move_to(ORIGIN),
            run_time=3.0,
            rate_func=linear,
        )
