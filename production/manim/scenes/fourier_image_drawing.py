"""Twenty-second scientific pilot: a portrait progressively drawn by Fourier epicycles."""
from __future__ import annotations

import numpy as np
from manim import (
    Arrow,
    Circle,
    DashedLine,
    Dot,
    FadeIn,
    Line,
    MathTex,
    MovingCameraScene,
    Rectangle,
    Text,
    TracedPath,
    ValueTracker,
    VGroup,
    VMobject,
    always_redraw,
    linear,
)

from dft_studio.visualization.fourier_drawing import (
    ContourPath,
    FourierContour,
    fit_fourier_contour,
)
from dft_studio.visualization.reference_portrait import build_reference_portrait

BG = "#07111D"
GRID = "#1D3042"
MUTED = "#71869A"
SIGNAL = "#E7F0F5"
ACTIVE = "#9FF6E9"
POSITIVE = "#49C6DF"
NEGATIVE = "#F2A45B"
GOLD = "#E9C878"
ERROR = "#F27C91"
MAX_ORDER = 18
PORTRAIT_SCALE = 0.80
PORTRAIT_OFFSET = np.array([-3.75, -0.10, 0.0])
CHAIN_CENTER = np.array([3.65, -0.05, 0.0])
CHAIN_RADIUS = 2.50


def _scene_point(value: complex, offset: np.ndarray, scale: float) -> np.ndarray:
    return offset + np.array([value.real * scale, value.imag * scale, 0.0])


def _reference_curve(
    model: FourierContour, *, order: int | None = None, count: int = 900
) -> VMobject:
    parameters = np.linspace(0.0, 1.0, count, endpoint=not model.closed)
    values = np.asarray(model.evaluate(parameters, order=order), dtype=np.complex128)
    if model.closed:
        values = np.concatenate([values, values[:1]])
    points = np.asarray(
        [
            _scene_point(complex(value), PORTRAIT_OFFSET, PORTRAIT_SCALE)
            for value in values
        ]
    )
    curve = VMobject()
    curve.set_points_as_corners(points)
    curve.set_stroke(color=model.color, width=2.8, opacity=0.96)
    return curve


def _partial_model_curve(
    model: FourierContour, parameter: float, order: int, *, sample_density: int = 768
) -> VMobject:
    """Keep the entire already-traced Fourier path visible as the endpoint advances."""
    curve = VMobject()
    if parameter <= 1e-5:
        return curve
    count = max(2, int(sample_density * parameter) + 1)
    parameters = np.linspace(0.0, parameter, count)
    values = np.asarray(model.evaluate(parameters, order=order), dtype=np.complex128)
    points = np.asarray(
        [
            _scene_point(complex(value), PORTRAIT_OFFSET, PORTRAIT_SCALE)
            for value in values
        ]
    )
    curve.set_points_as_corners(points)
    curve.set_stroke(color=model.color, width=2.8, opacity=0.96)
    return curve


def _target_curve(path: ContourPath) -> VMobject:
    """Return the original authored/vectorized target, not the Fourier approximation."""
    values = path.points
    if path.closed:
        values = np.vstack([values, values[0]])
    points = np.asarray(
        [
            _scene_point(complex(float(x), float(y)), PORTRAIT_OFFSET, PORTRAIT_SCALE)
            for x, y in values
        ]
    )
    curve = VMobject()
    curve.set_points_as_corners(points)
    return curve


def _epicycle_chain(model: FourierContour, parameter: float, order: int) -> VGroup:
    terms = model.ordered_terms(order)
    harmonic_norm = sum(abs(value) for _, value in model.ordered_terms())
    drift_norm = max(abs(model.start), abs(model.end)) if not model.closed else 0.0
    full_norm = harmonic_norm + drift_norm
    scale = CHAIN_RADIUS / max(full_norm, 1e-9)
    position = np.array([CHAIN_CENTER[0] - 0.20, CHAIN_CENTER[1], 0.0])
    group = VGroup()
    if not model.closed:
        drift = model.start + (model.end - model.start) * parameter
        drift_vector = np.array([drift.real, drift.imag, 0.0]) * scale
        origin = position.copy()
        position = position + drift_vector
        if np.linalg.norm(drift_vector) > 0.025:
            group.add(
                Arrow(
                    origin, position, buff=0, color=MUTED, stroke_width=1.0,
                    max_tip_length_to_length_ratio=0.12,
                ).set_opacity(0.65)
            )
    for harmonic, coefficient in terms:
        vector_value = coefficient * np.exp(2j * np.pi * harmonic * parameter)
        vector = np.array([vector_value.real, vector_value.imag, 0.0]) * scale
        end = position + vector
        radius = abs(coefficient) * scale
        if radius > 0.035:
            opacity = float(np.clip(0.12 + 0.65 * radius / 1.25, 0.12, 0.72))
            orbit_color = GOLD if harmonic == 0 else (POSITIVE if harmonic > 0 else NEGATIVE)
            orbit = Circle(radius=radius, color=orbit_color, stroke_width=0.75)
            orbit.move_to(position).set_stroke(opacity=opacity)
            group.add(orbit)
        if np.linalg.norm(vector) > 0.018:
            color = GOLD if harmonic == 0 else (POSITIVE if harmonic > 0 else NEGATIVE)
            segment = Arrow(
                position, end, buff=0, color=color,
                stroke_width=1.7 if radius > 0.12 else 0.9,
                max_tip_length_to_length_ratio=0.18,
            )
            segment.set_opacity(0.95 if radius > 0.06 else 0.48)
            group.add(segment)
        position = end
    group.add(Dot(position, radius=0.055, color=ACTIVE))
    return group


def _dominant_term_label(model: FourierContour, order: int) -> str:
    terms = [(k, c) for k, c in model.ordered_terms(order) if k != 0]
    if not terms:
        return "k = 0  ·  componente constante"
    harmonic, coefficient = max(terms, key=lambda item: abs(item[1]))
    angular_frequency = 2.0 * np.pi * harmonic
    return (
        f"k = {harmonic:+d}  ·  ω_k = {angular_frequency:+.2f}/T  ·  "
        f"|c_k| = {abs(coefficient):.3f}  ·  "
        f"arg(c_k) = {np.angle(coefficient):+.2f} rad"
    )


def _technical_grid() -> VGroup:
    group = VGroup()
    for x in np.arange(-7.0, 7.1, 0.5):
        group.add(Line([x, -4.1, 0], [x, 4.1, 0], color=GRID, stroke_width=0.45).set_opacity(0.22))
    for y in np.arange(-4.0, 4.1, 0.5):
        group.add(Line([-7.2, y, 0], [7.2, y, 0], color=GRID, stroke_width=0.45).set_opacity(0.22))
    group.add(
        Arrow(
            [-7.0, -3.72, 0], [7.0, -3.72, 0],
            buff=0, color=MUTED, stroke_width=0.8,
        ).set_opacity(0.45),
        Arrow(
            [-6.7, -4.0, 0], [-6.7, 4.0, 0],
            buff=0, color=MUTED, stroke_width=0.8,
        ).set_opacity(0.45),
    )
    return group


def _panels() -> VGroup:
    left = Rectangle(width=6.2, height=7.2).move_to([-3.75, -0.10, 0])
    left.set_fill(BG, opacity=0.08).set_stroke(MUTED, width=0.8, opacity=0.35)
    right = Rectangle(width=6.1, height=7.2).move_to([3.65, -0.05, 0])
    right.set_fill(BG, opacity=0.08).set_stroke(MUTED, width=0.8, opacity=0.35)
    labels = VGroup(
        Text("RECONSTRUCCIÓN / TRAZADO", font_size=15, color=MUTED).move_to([-3.75, 3.48, 0]),
        Text("CADENA DE EPICICLOS", font_size=15, color=MUTED).move_to([3.65, 3.48, 0]),
        MathTex(
            r"z_K(t)=\sum_{k=-K}^{K}c_ke^{j2\pi kt}", color=SIGNAL,
        ).scale(0.52).move_to([3.65, -3.10, 0]),
        MathTex(
            r"z_K(t)=\boldsymbol{\phi}(t)^T\mathbf c", color=GOLD,
        ).scale(0.48).move_to([3.65, -3.48, 0]),
    )
    return VGroup(left, right, labels)


class FourierPortraitDrawingPilot(MovingCameraScene):
    """Independent contour models, one live epicycle chain, one normalized phase clock."""

    def construct(self) -> None:
        paths = build_reference_portrait()
        models = [fit_fourier_contour(path, sample_count=1024) for path in paths]
        self.camera.background_color = BG
        self.camera.frame.set(width=14.8).move_to([0.0, 0.0, 0.0])
        self.add(_technical_grid(), _panels())

        title = Text(
            "FOURIER IMAGE SYNTHESIS", font_size=23, color=SIGNAL,
        ).move_to([0.0, 3.82, 0])
        subtitle = Text(
            "UNA IMAGEN EMERGE DE SUS ARMÓNICOS", font_size=12, color=MUTED,
        ).move_to([0.0, 3.48, 0])
        self.play(FadeIn(title), FadeIn(subtitle), run_time=1.0, rate_func=linear)

        active_model = models[0]
        phase = ValueTracker(0.0)
        order = ValueTracker(1.0)
        endpoint = always_redraw(
            lambda: Dot(
                _scene_point(
                    complex(active_model.evaluate(phase.get_value(), int(order.get_value()))),
                    PORTRAIT_OFFSET, PORTRAIT_SCALE,
                ),
                radius=0.065, color=ACTIVE,
            )
        )
        trail = TracedPath(
            lambda: endpoint.get_center(), stroke_color=ACTIVE, stroke_width=2.7,
            dissipating_time=1.1, stroke_opacity=[0.95, 0.04],
        )
        chain = always_redraw(
            lambda: _epicycle_chain(active_model, phase.get_value(), int(order.get_value()))
        )
        active_label = Text(
            "CONTORNO 01 / SILUETA", font_size=13, color=GOLD,
        ).move_to([3.65, 2.98, 0])
        frequency_label = always_redraw(
            lambda: Text(
                f"K = {int(order.get_value()):02d}   ·   t = {phase.get_value():.2f} T",
                font_size=12, color=SIGNAL,
            ).move_to([3.65, 2.62, 0])
        )
        harmonic_label = always_redraw(
            lambda: Text(
                _dominant_term_label(active_model, int(order.get_value())),
                font_size=9, color=GOLD,
            ).move_to([3.65, -2.67, 0])
        )
        progressive_curve = always_redraw(
            lambda: _partial_model_curve(
                active_model, phase.get_value(), int(order.get_value())
            )
        )
        self.add(
            endpoint,
            trail,
            chain,
            active_label,
            frequency_label,
            harmonic_label,
            progressive_curve,
        )

        self.play(
            phase.animate.set_value(0.46), order.animate.set_value(9.0),
            self.camera.frame.animate.set(width=12.8).move_to([-1.7, 0.0, 0.0]),
            run_time=3.1, rate_func=linear,
        )
        self.play(
            phase.animate.set_value(0.73), order.animate.set_value(14.0),
            self.camera.frame.animate.set(width=11.8).move_to([-1.1, 0.0, 0.0]),
            run_time=1.8, rate_func=linear,
        )
        self.play(
            phase.animate.set_value(1.0), order.animate.set_value(float(MAX_ORDER)),
            self.camera.frame.animate.set(width=14.8).move_to([0.0, 0.0, 0.0]),
            run_time=2.1, rate_func=linear,
        )
        self.add(_reference_curve(active_model, order=MAX_ORDER))
        self.remove(
            endpoint, trail, chain, frequency_label, harmonic_label, progressive_curve
        )

        for index, model in enumerate(models[1:], start=2):
            active_model = model
            phase.set_value(0.0)
            order.set_value(2.0)
            endpoint = always_redraw(
                lambda m=model: Dot(
                    _scene_point(
                        complex(m.evaluate(phase.get_value(), int(order.get_value()))),
                        PORTRAIT_OFFSET, PORTRAIT_SCALE,
                    ),
                    radius=0.045, color=ACTIVE,
                )
            )
            trail = TracedPath(
                lambda mobj=endpoint: mobj.get_center(), stroke_color=model.color,
                stroke_width=2.2, dissipating_time=0.70, stroke_opacity=[0.9, 0.03],
            )
            chain = always_redraw(
                lambda m=model: _epicycle_chain(m, phase.get_value(), int(order.get_value()))
            )
            active_label = Text(
                f"CONTORNO {index:02d} / {model.role.upper()}",
                font_size=12, color=model.color,
            ).move_to([3.65, 2.98, 0])
            harmonic_label = always_redraw(
                lambda m=model: Text(
                    _dominant_term_label(m, int(order.get_value())),
                    font_size=9, color=GOLD,
                ).move_to([3.65, -2.67, 0])
            )
            progressive_curve = always_redraw(
                lambda m=model: _partial_model_curve(
                    m, phase.get_value(), int(order.get_value())
                )
            )
            self.add(
                endpoint, trail, chain, active_label, harmonic_label, progressive_curve
            )
            self.play(
                phase.animate.set_value(1.0), order.animate.set_value(float(MAX_ORDER)),
                run_time=0.68, rate_func=linear,
            )
            self.add(_reference_curve(model, order=MAX_ORDER))
            self.remove(
                endpoint, trail, chain, active_label, harmonic_label, progressive_curve
            )

        comparison = VGroup()
        for path in paths:
            target = _target_curve(path)
            target.set_stroke(color=GOLD, width=0.9, opacity=0.66)
            comparison.add(target)
        self.play(FadeIn(comparison), run_time=0.9, rate_func=linear)

        final_model = models[0]
        final_point = _scene_point(
            complex(final_model.evaluate(0.17, MAX_ORDER)), PORTRAIT_OFFSET, PORTRAIT_SCALE
        )
        projection = DashedLine(
            final_point, np.array([final_point[0], -3.72, 0.0]),
            color=GOLD, stroke_width=1.0, dash_length=0.08,
        ).set_opacity(0.68)
        matrix_equation = MathTex(r"\mathbf z=\mathbf\Phi\mathbf c", color=GOLD).scale(0.55)
        matrix_equation.move_to([3.65, -3.82, 0])
        self.add(projection, matrix_equation)
        self.wait(1.1)
