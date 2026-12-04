"""Cinematic Fourier-epicycle pilot.

Continuous harmonic motion, layered luminous trails and restrained depth.
Only mathematical notation, figure IDs and computed metrics appear on screen.
The signal is a deterministic synthetic S1 complex Fourier polynomial.
"""

from __future__ import annotations

import numpy as np
from dft_visuals.composition.safe_frame import assert_within_frame
from dft_visuals.fourier.epicycles import build_epicycle_chain
from dft_visuals.geometry.complex_plane import complex_curve_points
from manim import (
    DEGREES,
    DOWN,
    LEFT,
    UL,
    UR,
    Arc,
    Circle,
    Create,
    Dot,
    FadeIn,
    MathTex,
    ThreeDScene,
    TracedPath,
    Transform,
    ValueTracker,
    VGroup,
    VMobject,
    always_redraw,
    config,
    linear,
    smooth,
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
CURVE_SCALE = 1.28
CURVE_CENTER = (-0.66, 0.0, 0.0)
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
            color="#FFC477",
        )
        .scale(0.58)
        .to_corner(UR, buff=0.36)
    )


def _figure_label(figure: str) -> MathTex:
    return MathTex(rf"\text{{{figure}}}", color="#F3F5FA").scale(0.70).to_corner(
        UL, buff=0.36
    )


def _mode_label(order: int) -> MathTex:
    labels = {
        1: r"k\in\{0,+1\}",
        3: r"k=-2",
        9: r"k\in\{+4,+6\}",
        32: r"k\in\{+11,+19,+26,+32\}",
    }
    label = MathTex(labels[order], color="#AFC5D9").scale(0.39)
    label.next_to(_figure_label("[2.a]"), direction=DOWN, buff=0.16)
    label.align_to(_figure_label("[2.a]"), LEFT)
    return label


class FourierEpicyclesPilot(ThreeDScene):
    """Signed harmonic rotation, progressive morphing and dissipating endpoint."""

    def _ambient_field(self) -> VGroup:
        """Create a restrained atmospheric field with slow parallax particles."""
        atmosphere = VGroup()
        for radius, color, opacity in (
            (4.7, "#102039", 0.045),
            (3.7, "#14304A", 0.052),
            (2.7, "#193C55", 0.060),
        ):
            disc = Circle(radius=radius)
            disc.set_fill(color, opacity=opacity)
            disc.set_stroke(color=color, opacity=0.0, width=0.0)
            disc.set_z_index(-20)
            atmosphere.add(disc)

        rng = np.random.default_rng(23)
        particles = VGroup()
        for index in range(82):
            x = rng.uniform(-7.0, 7.0)
            y = rng.uniform(-3.9, 3.9)
            z = rng.uniform(-2.8, -1.8)
            radius = float(rng.uniform(0.008, 0.022))
            opacity = float(rng.uniform(0.12, 0.42))
            color = "#9BCDE1" if index % 5 else "#C6A9FF"
            particle = Dot(
                np.array([x, y, z]),
                radius=radius,
                color=color,
            ).set_opacity(opacity)
            velocity = np.array(
                [rng.uniform(-0.012, 0.012), rng.uniform(0.006, 0.020), 0.0]
            )
            particle.add_updater(
                lambda mob, dt, drift=velocity: mob.shift(drift * dt)
            )
            particles.add(particle)
        atmosphere.add(particles)
        atmosphere.set_z_index(-20)
        return atmosphere

    def _directional_guides(self) -> VGroup:
        """Sparse curved filaments replace the Cartesian instrument grid."""
        guides = VGroup(
            Arc(radius=3.18, start_angle=0.18, angle=1.42, color="#355A7B"),
            Arc(radius=3.18, start_angle=3.38, angle=1.18, color="#355A7B"),
            Arc(radius=3.72, start_angle=4.08, angle=1.35, color="#2A4968"),
            Arc(radius=3.72, start_angle=1.18, angle=0.92, color="#2A4968"),
        )
        for guide in guides:
            guide.set_stroke(width=0.85, opacity=0.38)
        guides.set_z_index(-5)
        return guides

    @staticmethod
    def _endpoint_marker(point: np.ndarray) -> VGroup:
        """Layered point of light with a soft aura and a crisp luminous core."""
        return VGroup(
            Dot(point, radius=0.19, color="#50DDF4").set_opacity(0.10),
            Dot(point, radius=0.105, color="#65E6F4").set_opacity(0.28),
            Dot(point, radius=0.046, color="#FFFFFF").set_opacity(1.0),
        )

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

        self.set_camera_orientation(
            phi=2.0 * DEGREES,
            theta=-88.0 * DEGREES,
            zoom=1.0,
        )
        self.camera.background_color = "#050914"

        atmosphere = self._ambient_field()
        guides = self._directional_guides()

        source_points = complex_curve_points(
            analysis.samples[::3],
            scale=CURVE_SCALE,
            center=CURVE_CENTER,
        )
        source_points.append(source_points[0])
        source = VMobject()
        source.set_points_smoothly(source_points)
        source.set_stroke("#4C789D", width=2.3, opacity=0.42)
        source.set_z_index(-1)

        source_glow = source.copy()
        source_glow.set_stroke("#4DD9ED", width=17.0, opacity=0.045)
        source_glow.set_z_index(-2)

        full_chain, _ = build_epicycle_chain(
            analysis.coefficients,
            0.0,
            scale=CURVE_SCALE,
            center=CURVE_CENTER,
            max_order=32,
        )
        assert_within_frame(
            source,
            frame_width=config.frame_width,
            frame_height=config.frame_height,
            margin=0.32,
            name="target contour",
        )
        assert_within_frame(
            full_chain,
            frame_width=config.frame_width,
            frame_height=config.frame_height,
            margin=0.32,
            name="full epicycle chain",
        )

        figure_label = _figure_label("[2.a]")
        mode_label = _mode_label(1)
        metric = _metric_label(1, metrics[1])
        formula = MathTex(
            r"z_K(t)=\sum_{|k|\leq K}c_ke^{j2\pi kt}",
            color="#EDF4FA",
        ).scale(0.59)
        formula.to_edge(DOWN, buff=0.34)
        for item, name in (
            (figure_label, "figure reference"),
            (mode_label, "signed harmonic label"),
            (metric, "RMSE metric"),
            (formula, "Fourier equation"),
        ):
            assert_within_frame(
                item,
                frame_width=config.frame_width,
                frame_height=config.frame_height,
                margin=0.28,
                name=name,
            )
            self.add_fixed_in_frame_mobjects(item)

        parameter = ValueTracker(0.0)
        order_tracker = ValueTracker(1.0)
        pulse = ValueTracker(0.0)

        orbital_bloom = always_redraw(
            lambda: Circle(
                radius=2.55 + 0.12 * np.sin(2.0 * np.pi * pulse.get_value()),
                color="#4CCCE7",
            )
            .set_stroke(
                width=1.1,
                opacity=0.10 + 0.045 * np.sin(2.0 * np.pi * pulse.get_value()),
            )
            .move_to(CURVE_CENTER)
            .set_z_index(-4)
        )

        chain = always_redraw(
            lambda: build_epicycle_chain(
                analysis.coefficients,
                parameter.get_value(),
                scale=CURVE_SCALE,
                center=CURVE_CENTER,
                max_order=order_tracker.get_value(),
                show_radii=True,
                show_vectors=True,
            )[0]
        )
        endpoint = always_redraw(
            lambda: self._endpoint_marker(
                build_epicycle_chain(
                    analysis.coefficients,
                    parameter.get_value(),
                    scale=CURVE_SCALE,
                    center=CURVE_CENTER,
                    max_order=order_tracker.get_value(),
                    show_radii=False,
                    show_vectors=False,
                )[1]
            )
        )

        trace_halo = TracedPath(
            lambda: endpoint.get_center(),
            stroke_color="#47CFE8",
            stroke_width=13.0,
            dissipating_time=3.7,
            stroke_opacity=[0.0, 0.18],
        )
        trace_core = TracedPath(
            lambda: endpoint.get_center(),
            stroke_color="#EAFBFF",
            stroke_width=3.6,
            dissipating_time=2.55,
            stroke_opacity=[0.0, 0.96],
        )

        self.add(atmosphere, guides, orbital_bloom)
        self.play(FadeIn(atmosphere, run_time=1.25), run_time=1.25)
        self.play(
            Create(source_glow),
            Create(source),
            run_time=2.0,
            rate_func=smooth,
        )
        self.add(chain, trace_halo, trace_core, endpoint)

        self.play(
            parameter.animate.set_value(1.0),
            pulse.animate.set_value(1.0),
            run_time=3.8,
            rate_func=linear,
        )

        stages = (
            (3, "[2.b]", 2.0, 3.8),
            (9, "[2.c]", 3.0, 4.2),
            (32, "[2.c]", 5.0, 5.6),
        )
        for order, figure, end_parameter, duration in stages:
            next_figure = _figure_label(figure)
            next_mode = _mode_label(order)
            next_metric = _metric_label(order, metrics[order])

            self.play(
                FadeOut(figure_label),
                FadeOut(mode_label),
                FadeOut(metric),
                order_tracker.animate.set_value(float(order)),
                run_time=0.32,
                rate_func=smooth,
            )
            self.add_fixed_in_frame_mobjects(next_figure, next_mode, next_metric)
            self.play(
                FadeIn(next_figure),
                FadeIn(next_mode),
                FadeIn(next_metric),
                run_time=0.42,
                rate_func=smooth,
            )
            figure_label, mode_label, metric = next_figure, next_mode, next_metric

            self.play(
                parameter.animate.set_value(end_parameter),
                pulse.animate.increment_value(1.0),
                run_time=duration,
                rate_func=linear,
            )

        self.move_camera(
            phi=7.0 * DEGREES,
            theta=-83.0 * DEGREES,
            run_time=2.6,
        )
        self.play(
            parameter.animate.set_value(6.0),
            pulse.animate.increment_value(1.0),
            run_time=3.0,
            rate_func=linear,
        )
        self.move_camera(
            phi=2.0 * DEGREES,
            theta=-88.0 * DEGREES,
            run_time=1.5,
        )
        self.wait(1.15)
