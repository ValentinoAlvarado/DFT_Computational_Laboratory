"""Multishot mathematical film pilot for complex Fourier epicycles.

A sequence of motivated camera setups, a synchronized four-view section, and
an explicit separation between real-signal Hermitian symmetry and a complex
closed contour. Narration is supplied separately and is not muxed into video.
"""

from __future__ import annotations

import numpy as np
from dft_visuals.geometry.complex_plane import complex_to_point
from manim import (
    DEGREES,
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    Arc,
    Arrow,
    Circle,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    Line,
    MathTex,
    Rectangle,
    Text,
    ThreeDScene,
    TracedPath,
    ValueTracker,
    VGroup,
    VMobject,
    always_redraw,
    linear,
    smooth,
)

from dft_studio.visualization.fourier_movie import (
    COMPLEX_CONTOUR_COEFFICIENTS,
    ERROR_ORDERS,
    REAL_SIGNAL_COEFFICIENTS,
    coefficient_vector,
    complex_contour,
    error_curve,
    evaluate_fourier,
    hermitian_symmetry_residual,
    parseval_truncation_rmse,
    real_signal,
    smooth_order_rmse,
    smooth_order_weights,
)

BG = "#080D18"
PANEL_BG = "#101A2B"
INK = "#F2F0E9"
MUTED = "#9AA8BC"
CYAN = "#67D6E5"
CORAL = "#F18A79"
GOLD = "#E6B96D"
VIOLET = "#A89BE9"
POSITIVE = "#66D3E1"
NEGATIVE = "#E79C6C"
SAMPLES_T = np.linspace(0.0, 1.0, 721, endpoint=False)
SAMPLES_Z = complex_contour(SAMPLES_T)
ERROR_X, ERROR_Y = error_curve(COMPLEX_CONTOUR_COEFFICIENTS)
ERROR_ORDERS_ARRAY = np.asarray(ERROR_ORDERS, dtype=float)


def _point(value: complex, scale: float, center: tuple[float, float, float]) -> np.ndarray:
    return complex_to_point(value, scale=scale, center=center)


def _path(
    points: list[np.ndarray] | np.ndarray,
    color: str,
    width: float = 2.5,
    opacity: float = 1.0,
) -> VMobject:
    result = VMobject()
    result.set_points_smoothly(np.asarray(points, dtype=float))
    result.set_stroke(color=color, width=width, opacity=opacity)
    return result


def _curve(
    parameters: np.ndarray,
    values: np.ndarray,
    center: tuple[float, float, float],
    scale: float,
    color: str,
    width: float,
    opacity: float = 1.0,
) -> VMobject:
    points = [_point(complex(value), scale, center) for value in values]
    points.append(points[0])
    return _path(points, color, width, opacity)


def _map(
    x: float,
    y: float,
    center: tuple[float, float, float],
    width: float,
    height: float,
    xlim: tuple[float, float],
    ylim: tuple[float, float],
) -> np.ndarray:
    cx, cy, cz = center
    px = cx - width / 2 + (x - xlim[0]) / (xlim[1] - xlim[0]) * width
    py = cy - height / 2 + (y - ylim[0]) / (ylim[1] - ylim[0]) * height
    return np.array([px, py, cz], dtype=float)


def _color_for_harmonic(harmonic: int) -> str:
    return GOLD if harmonic == 0 else (POSITIVE if harmonic > 0 else NEGATIVE)


def _head_tail(
    parameter: float,
    origin: tuple[float, float, float],
    scale: float,
    order: float = 8.0,
    small: bool = False,
) -> VGroup:
    group = VGroup()
    position = 0j
    base = np.asarray(origin, dtype=float)
    for harmonic, _coefficient in sorted(
        COMPLEX_CONTOUR_COEFFICIENTS.items(),
        key=lambda item: (abs(item[0]), item[0] < 0),
    ):
        activation = float(np.clip(order + 1.0 - abs(harmonic), 0.0, 1.0))
        if activation <= 1e-3:
            continue
        vector = coefficient_vector(
            COMPLEX_CONTOUR_COEFFICIENTS, harmonic, parameter
        ) * activation
        start = base + np.array([position.real * scale, position.imag * scale, 0.0])
        position += vector
        end = base + np.array([position.real * scale, position.imag * scale, 0.0])
        width = 2.5 if small else 4.0
        if np.linalg.norm(end - start) > 0.055:
            group.add(
                Arrow(
                    start,
                    end,
                    buff=0,
                    color=_color_for_harmonic(harmonic),
                    stroke_width=width,
                    max_tip_length_to_length_ratio=0.22,
                )
            )
        else:
            group.add(Line(start, end, color=_color_for_harmonic(harmonic), stroke_width=width))
        group.add(Dot(end, radius=0.018 if small else 0.033, color=_color_for_harmonic(harmonic)))
    endpoint = base + np.array([position.real * scale, position.imag * scale, 0.0])
    group.add(Dot(endpoint, radius=0.035 if small else 0.07, color=INK))
    return group


def _caption(scene: ThreeDScene, tag: str, formula: str) -> VGroup:
    label = MathTex(rf"\text{{{tag}}}", color=GOLD).scale(0.46)
    equation = MathTex(formula, color=INK).scale(0.58)
    group = VGroup(label, equation).arrange(RIGHT, buff=0.30).to_edge(UP, buff=0.24)
    scene.add_fixed_in_frame_mobjects(group)
    return group


def _panel_frame(
    center: tuple[float, float, float],
    tag: str,
    title: str,
    formula: str,
    width: float = 6.42,
    height: float = 3.02,
) -> VGroup:
    cx, cy, cz = center
    background = Rectangle(width=width, height=height).move_to([cx, cy, cz])
    background.set_fill(PANEL_BG, opacity=0.9)
    background.set_stroke("#42546B", width=1.0, opacity=0.9)
    tag_text = MathTex(rf"\text{{{tag}}}", color=GOLD).scale(0.47)
    heading = Text(title, font_size=18, color=INK)
    header = VGroup(tag_text, heading).arrange(RIGHT, buff=0.16)
    header.move_to([cx - 0.65, cy + 1.18, cz])
    equation = MathTex(formula, color=MUTED).scale(0.34)
    equation.move_to([cx + 1.90, cy + 1.18, cz])
    return VGroup(background, header, equation)


class FourierEpicyclesFilm(ThreeDScene):
    """Eleven motivated shots; no fixed central illustration."""

    def _four_views(
        self,
        phase: ValueTracker,
        order: ValueTracker,
    ) -> tuple[VGroup, VGroup, VGroup, VGroup]:
        centers = {
            "A": (-3.32, 1.72, 0.0),
            "B": (3.32, 1.72, 0.0),
            "C": (-3.32, -1.72, 0.0),
            "D": (3.32, -1.72, 0.0),
        }
        w, h = 5.66, 1.46

        # A: time-domain real and imaginary components with a shared playhead.
        ca = centers["A"]
        frame_a = _panel_frame(
            ca,
            "A",
            "Signal in time",
            r"\operatorname{Re}z(t),\,\operatorname{Im}z(t)",
        )
        plot_a = (ca[0], ca[1] - 0.38, 0.0)
        xlim, ylim = (0.0, 1.0), (-1.8, 1.8)
        real_path = _path(
            [
                _map(float(t), float(v.real), plot_a, w, h, xlim, ylim)
                for t, v in zip(SAMPLES_T, SAMPLES_Z, strict=True)
            ],
            CYAN,
            2.1,
        )
        imag_path = _path(
            [
                _map(float(t), float(v.imag), plot_a, w, h, xlim, ylim)
                for t, v in zip(SAMPLES_T, SAMPLES_Z, strict=True)
            ],
            CORAL,
            2.1,
        )
        baseline = Line(
            _map(0.0, 0.0, plot_a, w, h, xlim, ylim),
            _map(1.0, 0.0, plot_a, w, h, xlim, ylim),
            color="#65748A",
            stroke_width=0.8,
        )
        playhead = always_redraw(
            lambda: Line(
                _map(float(phase.get_value() % 1.0), -1.8, plot_a, w, h, xlim, ylim),
                _map(float(phase.get_value() % 1.0), 1.8, plot_a, w, h, xlim, ylim),
                color=GOLD,
                stroke_width=1.4,
            )
        )
        signal_point = always_redraw(
            lambda: VGroup(
                Dot(
                    _map(
                        float(phase.get_value() % 1.0),
                        float(complex_contour(np.asarray([phase.get_value()]))[0].real),
                        plot_a, w, h, xlim, ylim,
                    ),
                    radius=0.045,
                    color=CYAN,
                ),
                Dot(
                    _map(
                        float(phase.get_value() % 1.0),
                        float(complex_contour(np.asarray([phase.get_value()]))[0].imag),
                        plot_a, w, h, xlim, ylim,
                    ),
                    radius=0.045,
                    color=CORAL,
                ),
            )
        )
        axis_label_a = Text(
            "t/T (normalized)  |  amplitude (a.u.)",
            font_size=11,
            color=MUTED,
        ).move_to([ca[0], ca[1] - 1.34, 0.0])
        view_a = VGroup(
            frame_a, baseline, real_path, imag_path, playhead, signal_point, axis_label_a
        )

        # B: signed vectors rebuilt continuously from the same phase and order.
        cb = centers["B"]
        frame_b = _panel_frame(cb, "B", "Harmonic vectors", r"v_k(t)=c_ke^{jk\omega_0t}")
        vector_chain = always_redraw(
            lambda: _head_tail(
                phase.get_value(),
                (cb[0] - 0.23, cb[1] + 0.45, 0.0),
                1.35,
                order.get_value(),
                small=False,
            )
        )
        axis_label_b = Text(
            "k={0,+1,-2,+3,+5,-6,+8}  |  |c_k| (a.u.)",
            font_size=9,
            color=MUTED,
        ).move_to([cb[0], cb[1] - 1.34, 0.0])
        view_b = VGroup(frame_b, vector_chain, axis_label_b)

        # C: the exact target remains dim; the active truncated curve morphs.
        cc = centers["C"]
        frame_c = _panel_frame(cc, "C", "Complex-plane contour", r"z_K(t)=\sum_{|k|\leq K}v_k(t)")
        contour_center = (cc[0], cc[1] - 0.15, 0.0)
        target = _curve(SAMPLES_T, SAMPLES_Z, contour_center, 0.72, "#8290A5", 1.5, 0.36)

        def active_curve() -> VMobject:
            coefficients = smooth_order_weights(COMPLEX_CONTOUR_COEFFICIENTS, order.get_value())
            parameters = SAMPLES_T[::3]
            values = evaluate_fourier(coefficients, parameters)
            return _curve(parameters, values, contour_center, 0.72, CYAN, 2.7)

        reconstruction = always_redraw(active_curve)
        moving_endpoint = always_redraw(
            lambda: Dot(
                _point(
                    complex(
                        evaluate_fourier(
                            smooth_order_weights(COMPLEX_CONTOUR_COEFFICIENTS, order.get_value()),
                            np.asarray([phase.get_value()]),
                        )[0]
                    ),
                    0.72,
                    contour_center,
                ),
                radius=0.065,
                color=INK,
            )
        )
        legend_c = Text(
            "target z(t)  |  reconstruction z_K(t)",
            font_size=10,
            color=MUTED,
        ).move_to([cc[0], cc[1] - 1.34, 0.0])
        view_c = VGroup(frame_c, target, reconstruction, moving_endpoint, legend_c)

        # D: numerical error follows the same continuously changing K.
        cd = centers["D"]
        frame_d = _panel_frame(
            cd, "D", "Activation error", r"\operatorname{RMSE}_{\alpha}(\kappa)"
        )
        plot_d = (cd[0], cd[1] - 0.40, 0.0)
        dxlim, dylim = (0.0, 8.0), (0.0, 1.0)
        dense_orders_d = np.linspace(0.0, 8.0, 161)
        dense_errors_d = np.asarray(
            [
                smooth_order_rmse(COMPLEX_CONTOUR_COEFFICIENTS, float(order_value))
                for order_value in dense_orders_d
            ],
            dtype=float,
        )
        dpoints = [
            _map(float(k), float(e), plot_d, 5.5, 1.45, dxlim, dylim)
            for k, e in zip(dense_orders_d, dense_errors_d, strict=True)
        ]
        integer_error_points_d = [
            _map(float(k), float(e), plot_d, 5.5, 1.45, dxlim, dylim)
            for k, e in zip(ERROR_ORDERS_ARRAY, ERROR_Y, strict=True)
        ]
        error_path = _path(dpoints, GOLD, 2.6)
        error_samples = VGroup(
            *[Dot(p, radius=0.035, color=GOLD) for p in integer_error_points_d]
        )
        error_marker = always_redraw(
            lambda: Dot(
                _map(
                    float(order.get_value()),
                    smooth_order_rmse(COMPLEX_CONTOUR_COEFFICIENTS, order.get_value()),
                    plot_d, 5.5, 1.45, dxlim, dylim,
                ),
                radius=0.075,
                color=INK,
            )
        )
        axis_label_d = Text(
            "κ (activation)  |  RMSEα (a.u.)",
            font_size=11,
            color=MUTED,
        ).move_to([cd[0], cd[1] - 1.34, 0.0])
        view_d = VGroup(frame_d, error_path, error_samples, error_marker, axis_label_d)
        return view_a, view_b, view_c, view_d

    def construct(self) -> None:
        # Independent mathematical gates.
        hermitian_residual = hermitian_symmetry_residual(REAL_SIGNAL_COEFFICIENTS)
        real_values = real_signal(np.linspace(0.0, 1.0, 2048, endpoint=False))
        if hermitian_residual > 1e-12 or np.max(np.abs(real_values.imag)) > 1e-12:
            raise RuntimeError("Hermitian symmetry failed for the real-signal example.")
        endpoints = complex_contour(np.asarray([0.0, 1.0]))
        if abs(endpoints[0] - endpoints[1]) > 1e-12:
            raise RuntimeError("The complex Fourier contour is not closed.")
        for order in ERROR_ORDERS:
            measured = np.sqrt(
                np.mean(
                    np.abs(
                        complex_contour(SAMPLES_T)
                        - evaluate_fourier(
                            {
                                k: v
                                for k, v in COMPLEX_CONTOUR_COEFFICIENTS.items()
                                if abs(k) <= order
                            },
                            SAMPLES_T,
                        )
                    ) ** 2
                )
            )
            predicted = parseval_truncation_rmse(COMPLEX_CONTOUR_COEFFICIENTS, order)
            if not np.isclose(measured, predicted, atol=1e-12):
                raise RuntimeError(f"Parseval mismatch at K={order}.")

        self.camera.background_color = BG
        self.set_camera_orientation(phi=0.01 * DEGREES, theta=-90 * DEGREES, zoom=1.0)

        # 01 / 00:00–00:06 — establishing shot of the closed contour.
        phase = ValueTracker(0.0)
        caption = _caption(self, "01 / ESTABLISHING", r"z(t)=\sum_kc_ke^{jk\omega_0t}")
        full_curve = _curve(SAMPLES_T, SAMPLES_Z, (0.0, 0.0, 0.0), 2.05, CYAN, 3.2)
        endpoint = always_redraw(
            lambda: Dot(
                _point(complex_contour(np.asarray([phase.get_value()]))[0], 2.05, (0, 0, 0)),
                radius=0.085,
                color=INK,
            )
        )
        trace = TracedPath(
            lambda: endpoint.get_center(),
            stroke_color=GOLD,
            stroke_width=3.0,
            dissipating_time=1.8,
            stroke_opacity=[0.0, 0.85],
        )
        self.add(endpoint, trace)
        self.play(FadeIn(caption), Create(full_curve), run_time=3.0, rate_func=smooth)
        self.play(phase.animate.set_value(0.75), run_time=2.5, rate_func=linear)
        self.wait(0.5)

        # 02 / 00:06–00:11 — cut and dolly into one coefficient.
        self.play(
            FadeOut(caption),
            FadeOut(full_curve),
            FadeOut(endpoint),
            FadeOut(trace),
            run_time=0.4,
        )
        self.move_camera(zoom=2.0, frame_center=ORIGIN, run_time=0.7)
        coefficient = COMPLEX_CONTOUR_COEFFICIENTS[3]
        scale = 3.15
        vector_end = _point(coefficient, scale, (0.0, 0.0, 0.0))
        axes = VGroup(
            Line(LEFT * 2.3, RIGHT * 2.3, color="#53647A", stroke_width=1.2),
            Line(DOWN * 1.8, UP * 1.8, color="#53647A", stroke_width=1.2),
        )
        vector = Arrow(ORIGIN, vector_end, buff=0, color=CYAN, stroke_width=7)
        tip = Dot(vector_end, radius=0.075, color=INK)
        projection_foot = np.array([vector_end[0], 0.0, 0.0])
        real_projection = DashedLine(
            ORIGIN, projection_foot, color=CORAL, stroke_width=2.0, dash_length=0.09
        )
        imag_projection = DashedLine(
            projection_foot, vector_end, color=GOLD, stroke_width=2.0, dash_length=0.09
        )
        real_component_label = (
            MathTex(r"\operatorname{Re}(c_3)", color=CORAL)
            .scale(0.48)
            .next_to(projection_foot, DOWN, buff=0.10)
        )
        imag_component_label = (
            MathTex(r"\operatorname{Im}(c_3)", color=GOLD)
            .scale(0.48)
            .next_to(vector_end, LEFT, buff=0.12)
        )
        coefficient_text = (
            MathTex(r"c_3", color=GOLD)
            .scale(0.75)
            .next_to(vector_end, UP, buff=0.12)
        )
        caption = _caption(
            self,
            "02 / COEFFICIENT",
            r"c_k=\operatorname{Re}(c_k)+j\operatorname{Im}(c_k)",
        )
        self.play(
            FadeIn(caption),
            Create(axes),
            Create(real_projection),
            Create(imag_projection),
            Create(vector),
            FadeIn(tip),
            FadeIn(real_component_label),
            FadeIn(imag_component_label),
            FadeIn(coefficient_text),
            run_time=2.4,
            rate_func=smooth,
        )
        self.wait(1.5)

        # 03 / 00:11–00:15 — macro: modulus is radius, argument is phase.
        self.play(FadeOut(caption), run_time=0.2)
        caption = _caption(
            self,
            "03 / POLAR DECOMPOSITION",
            r"c_3=|c_3|e^{j\phi_3}",
        )
        self.move_camera(zoom=2.65, frame_center=ORIGIN, run_time=0.5)
        magnitude = abs(coefficient)
        angle = float(np.angle(coefficient))
        circle = Circle(radius=magnitude * scale, color="#65758D", stroke_width=1.7)
        radius_guide = DashedLine(ORIGIN, vector_end, dash_length=0.075, color=GOLD, stroke_width=2)
        phase_arc = Arc(radius=0.66, start_angle=0.0, angle=angle, color=GOLD, stroke_width=5)
        polar_labels = VGroup(
            MathTex(r"|c_3|=0.344", color=CYAN).scale(0.62).move_to([-0.72, -1.05, 0]),
            MathTex(r"\phi_3=2.191\ \mathrm{rad}", color=GOLD).scale(0.58).move_to([1.45, 1.05, 0]),
        )
        self.play(
            FadeIn(caption),
            FadeIn(circle),
            Create(radius_guide),
            Create(phase_arc),
            FadeIn(polar_labels),
            run_time=1.5,
            rate_func=smooth,
        )
        self.wait(2.0)

        # 04 / 00:15–00:21 — signed rotation in two synchronized views.
        self.play(FadeOut(caption), FadeOut(axes), FadeOut(vector), FadeOut(tip),
                  FadeOut(coefficient_text), FadeOut(real_projection),
                  FadeOut(imag_projection), FadeOut(real_component_label),
                  FadeOut(imag_component_label), FadeOut(circle), FadeOut(radius_guide),
                  FadeOut(phase_arc), FadeOut(polar_labels), run_time=0.6)
        self.move_camera(zoom=1.0, frame_center=ORIGIN, run_time=0.3)
        pair_phase = ValueTracker(0.0)
        orbit_radius = abs(REAL_SIGNAL_COEFFICIENTS[2]) * 3.45
        positive_center = np.array([-3.0, 0.0, 0.0])
        negative_center = np.array([3.0, 0.0, 0.0])
        positive_circle = Circle(
            radius=orbit_radius, color="#596A82", stroke_width=2.0
        ).move_to(positive_center)
        negative_circle = Circle(
            radius=orbit_radius, color="#596A82", stroke_width=2.0
        ).move_to(negative_center)

        def rotating_arrow(harmonic: int, center: np.ndarray, color: str) -> Arrow:
            vector = coefficient_vector(
                REAL_SIGNAL_COEFFICIENTS, harmonic, pair_phase.get_value()
            )
            tip = center + np.array([vector.real, vector.imag, 0.0]) * 3.45
            return Arrow(
                center, tip, buff=0, color=color, stroke_width=5,
                max_tip_length_to_length_ratio=0.2,
            )

        positive_arrow = always_redraw(
            lambda: rotating_arrow(2, positive_center, POSITIVE)
        )
        negative_arrow = always_redraw(
            lambda: rotating_arrow(-2, negative_center, NEGATIVE)
        )
        pair_labels = VGroup(
            MathTex(r"k=+2", color=POSITIVE).scale(0.65).move_to([-3, -1.30, 0]),
            MathTex(r"k=-2", color=NEGATIVE).scale(0.65).move_to([3, -1.30, 0]),
        )
        angular_labels = VGroup(
            MathTex(r"\omega_{+2}=+2\omega_0", color=POSITIVE).scale(0.42)
            .move_to([-3.0, 1.38, 0]),
            MathTex(r"\omega_{-2}=-2\omega_0", color=NEGATIVE).scale(0.42)
            .move_to([3.0, 1.38, 0]),
        )
        caption = _caption(self, "04 / SIGNED ROTATION", r"\omega_k=k\omega_0")
        self.add(positive_arrow, negative_arrow)
        self.play(
            FadeIn(caption),
            Create(positive_circle),
            Create(negative_circle),
            FadeIn(pair_labels),
            FadeIn(angular_labels),
            run_time=1.2,
        )
        # Track the midpoint of both rotating tips so the conjugate pair stays
        # in the same composition while the camera follows their shared motion.
        for target_phase in (0.20, 0.40, 0.58, 0.75):
            positive_value = coefficient_vector(
                REAL_SIGNAL_COEFFICIENTS, 2, target_phase
            )
            negative_value = coefficient_vector(
                REAL_SIGNAL_COEFFICIENTS, -2, target_phase
            )
            positive_tip = positive_center + np.array(
                [positive_value.real, positive_value.imag, 0.0]
            ) * 3.45
            negative_tip = negative_center + np.array(
                [negative_value.real, negative_value.imag, 0.0]
            ) * 3.45
            target = 0.5 * (positive_tip + negative_tip)
            self.move_camera(
                zoom=1.50,
                frame_center=target,
                run_time=0.85,
                added_anims=[pair_phase.animate.set_value(target_phase)],
                rate_func=linear,
            )
        self.wait(0.5)

        # 05 / 00:21–00:27 — Hermitian pair: imaginary components cancel.
        self.play(
            FadeOut(caption),
            FadeOut(positive_circle),
            FadeOut(negative_circle),
            FadeOut(positive_arrow),
            FadeOut(negative_arrow),
            FadeOut(pair_labels),
            FadeOut(angular_labels),
            run_time=0.4,
        )
        pair_phase.set_value(0.75)
        self.move_camera(zoom=1.65, frame_center=ORIGIN, run_time=0.4)
        pair_origin = np.array([-1.30, -0.15, 0.0])
        pair_scale = 5.2

        def hermitian_geometry() -> VGroup:
            vp = coefficient_vector(REAL_SIGNAL_COEFFICIENTS, 2, pair_phase.get_value())
            vm = coefficient_vector(REAL_SIGNAL_COEFFICIENTS, -2, pair_phase.get_value())
            start = pair_origin
            middle = start + np.array([vp.real, vp.imag, 0.0]) * pair_scale
            end = middle + np.array([vm.real, vm.imag, 0.0]) * pair_scale
            return VGroup(
                Arrow(start, middle, buff=0, color=POSITIVE, stroke_width=5),
                Arrow(middle, end, buff=0, color=NEGATIVE, stroke_width=5),
                Arrow(start, end, buff=0, color=GOLD, stroke_width=3),
                DashedLine(start, np.array([end[0], start[1], 0]), color="#7E8EA4"),
            )

        hermitian_pair = always_redraw(hermitian_geometry)
        hermitian_formula = (
            MathTex(r"c_{-k}=\overline{c_k}", color=INK)
            .scale(0.78)
            .move_to([0, 1.55, 0])
        )
        hermitian_residual = MathTex(
            r"\max_k|c_{-k}-\overline{c_k}|=0", color=GOLD
        ).scale(0.59).move_to([0, -1.68, 0])
        caption = _caption(self, "05 / REAL-SIGNAL CHECK", r"x(t)\in\mathbb{R}")
        self.add(hermitian_pair)
        self.play(
            FadeIn(caption),
            FadeIn(hermitian_formula),
            FadeIn(hermitian_residual),
            run_time=1.5,
        )
        self.play(pair_phase.animate.set_value(1.35), run_time=3.5, rate_func=linear)
        self.wait(0.6)

        # 06 / 00:27–00:34 — travelling shot follows the head-to-tail chain.
        self.play(FadeOut(caption), FadeOut(hermitian_formula), FadeOut(hermitian_residual),
                  FadeOut(hermitian_pair), run_time=0.4)
        self.move_camera(zoom=1.0, frame_center=ORIGIN, run_time=0.4)
        chain_phase = ValueTracker(0.0)
        chain_origin = (-2.0, -0.15, 0.0)
        chain_scale = 2.45
        chain = always_redraw(
            lambda: _head_tail(
                chain_phase.get_value(), chain_origin, chain_scale, 8.0
            )
        )

        def chain_endpoint_position() -> np.ndarray:
            value = complex_contour(np.asarray([chain_phase.get_value()]))[0]
            return _point(value, chain_scale, chain_origin)

        chain_endpoint = always_redraw(
            lambda: Dot(chain_endpoint_position(), radius=0.085, color=INK)
        )
        chain_trace = TracedPath(
            lambda: chain_endpoint.get_center(),
            stroke_color=GOLD,
            stroke_width=2.4,
            dissipating_time=1.15,
            stroke_opacity=[0.0, 0.55],
        )
        caption = _caption(
            self,
            "06 / HEAD-TO-TAIL SUM",
            r"z_K(t)=\sum_{k=-K}^{K}c_ke^{jk\omega_0t}",
        )
        self.add(chain, chain_endpoint, chain_trace)
        self.play(FadeIn(caption), run_time=0.5)
        # Five successive camera moves track the live endpoint around the contour.
        for target_phase in (0.16, 0.32, 0.48, 0.63, 0.78):
            target = _point(
                complex_contour(np.asarray([target_phase]))[0],
                chain_scale,
                chain_origin,
            )
            self.move_camera(
                zoom=1.42,
                frame_center=target,
                run_time=0.84,
                added_anims=[chain_phase.animate.set_value(target_phase)],
                rate_func=linear,
            )
        self.wait(1.5)

        # 07 / 00:34–00:44 — four live, synchronized views.
        self.play(
            FadeOut(caption),
            FadeOut(chain),
            FadeOut(chain_endpoint),
            FadeOut(chain_trace),
            run_time=0.4,
        )
        self.move_camera(zoom=1.0, frame_center=ORIGIN, run_time=0.4)
        phase_sync, order_sync = ValueTracker(0.0), ValueTracker(1.0)
        panel_a, panel_b, panel_c, panel_d = self._four_views(phase_sync, order_sync)
        panels = VGroup(panel_a, panel_b, panel_c, panel_d)
        self.play(FadeIn(panels), run_time=1.0, rate_func=smooth)
        self.play(phase_sync.animate.set_value(2.4), order_sync.animate.set_value(8.0),
                  run_time=8.2, rate_func=linear)

        # 08 / 00:44–00:54 — four motivated dolly-ins; each view takes the frame.
        for center in ((-3.32, 1.72, 0), (3.32, 1.72, 0),
                       (-3.32, -1.72, 0), (3.32, -1.72, 0)):
            self.move_camera(zoom=2.14, frame_center=center, run_time=1.8)
            self.play(phase_sync.animate.increment_value(0.16), run_time=0.4, rate_func=linear)
        self.move_camera(zoom=1.0, frame_center=ORIGIN, run_time=1.2)

        # 09 / 00:54–01:00 — oblique 3D bridge from contour to spectral stems.
        self.play(FadeOut(panels), run_time=0.4)
        curve_center_3d = (-1.1, 0.0, -0.85)
        curve_points_3d = [_point(v, 1.72, curve_center_3d) for v in SAMPLES_Z[::3]]
        curve_points_3d.append(curve_points_3d[0])
        curve_3d = _path(curve_points_3d, CYAN, 3.0)
        spectrum_3d = VGroup()
        connectors = VGroup()
        for harmonic, coefficient in COMPLEX_CONTOUR_COEFFICIENTS.items():
            x = harmonic * 0.48
            height = abs(coefficient) * 3.15
            color = _color_for_harmonic(harmonic)
            spectrum_3d.add(
                Line([x, 0, 0.78], [x, height, 0.78], color=color, stroke_width=6),
                Dot([x, height, 0.78], radius=0.055, color=color),
            )
            connectors.add(
                DashedLine([x, 0, -0.82], [x, 0, 0.70], color="#70839D",
                           stroke_width=1.0, dash_length=0.07)
            )
        caption = _caption(self, "09 / GEOMETRIC TO SPECTRAL", r"c_k=\int_0^1z(t)e^{-j2\pi kt}\,dt")
        self.play(FadeIn(caption), Create(curve_3d), Create(connectors), Create(spectrum_3d),
                  run_time=2.5, rate_func=smooth)
        self.move_camera(phi=61 * DEGREES, theta=-57 * DEGREES, zoom=1.18,
                         frame_center=ORIGIN, run_time=1.6)
        self.wait(1.5)

        # 10 / 01:00–01:06 — RMSE curve and its Parseval expression.
        self.play(FadeOut(caption), FadeOut(curve_3d), FadeOut(connectors), FadeOut(spectrum_3d),
                  run_time=0.4)
        self.move_camera(phi=0.01 * DEGREES, theta=-90 * DEGREES,
                         zoom=1.0, frame_center=ORIGIN, run_time=0.5)
        error_center = (0.0, -0.25, 0.0)
        error_width, error_height = 8.4, 3.8
        xlim, ylim = (0.0, 8.0), (0.0, 1.0)
        axes = VGroup(
            Line(_map(0, 0, error_center, error_width, error_height, xlim, ylim),
                 _map(8, 0, error_center, error_width, error_height, xlim, ylim),
                 color="#71839C", stroke_width=1.4),
            Line(_map(0, 0, error_center, error_width, error_height, xlim, ylim),
                 _map(0, 1, error_center, error_width, error_height, xlim, ylim),
                 color="#71839C", stroke_width=1.4),
        )
        dense_orders = np.linspace(0.0, 8.0, 321)
        dense_errors = np.asarray(
            [
                smooth_order_rmse(COMPLEX_CONTOUR_COEFFICIENTS, float(order_value))
                for order_value in dense_orders
            ],
            dtype=float,
        )
        error_points = [
            _map(float(k), float(e), error_center, error_width, error_height, xlim, ylim)
            for k, e in zip(dense_orders, dense_errors, strict=True)
        ]
        integer_error_points = [
            _map(float(k), float(e), error_center, error_width, error_height, xlim, ylim)
            for k, e in zip(ERROR_X, ERROR_Y, strict=True)
        ]
        error_path = _path(error_points, GOLD, 3.6)
        error_dots = VGroup(
            *[Dot(p, radius=0.06, color=GOLD) for p in integer_error_points]
        )
        final_order = ValueTracker(1.0)
        error_marker = always_redraw(
            lambda: Dot(
                _map(
                    final_order.get_value(),
                    smooth_order_rmse(COMPLEX_CONTOUR_COEFFICIENTS, final_order.get_value()),
                    error_center, error_width, error_height, xlim, ylim,
                ),
                radius=0.10,
                color=INK,
            )
        )
        caption = _caption(
            self, "10 / ACTIVATION AND PARSEVAL",
            r"\operatorname{RMSE}_{\alpha}(\kappa)",
        )
        self.add(error_marker)
        self.play(FadeIn(caption), Create(axes), Create(error_path), FadeIn(error_dots),
                  run_time=1.3, rate_func=smooth)
        self.play(final_order.animate.set_value(8.0), run_time=3.0, rate_func=smooth)
        self.wait(0.8)

        # 11 / 01:06–01:12 — final synthesis; retain the mathematical image.
        self.play(FadeOut(caption), FadeOut(axes), FadeOut(error_path), FadeOut(error_dots),
                  FadeOut(error_marker), run_time=0.3)
        self.move_camera(phi=0.01 * DEGREES, theta=-90 * DEGREES,
                         zoom=1.0, frame_center=ORIGIN, run_time=0.4)
        final_curve = _curve(
            SAMPLES_T, SAMPLES_Z, (-3.2, 0.0, 0.0), 1.32, CYAN, 3.4
        )
        spectrum = VGroup()
        spectrum_labels = VGroup()
        spectrum_origin = np.array([1.80, -1.55, 0.0])
        spectrum.add(
            Line(
                [-1.0, spectrum_origin[1], 0],
                [6.2, spectrum_origin[1], 0],
                color="#71839C",
                stroke_width=1.0,
            )
        )
        for harmonic, coefficient in COMPLEX_CONTOUR_COEFFICIENTS.items():
            x = spectrum_origin[0] + harmonic * 0.43
            color = _color_for_harmonic(harmonic)
            spectrum.add(
                Line(
                    [x, spectrum_origin[1], 0],
                    [x, spectrum_origin[1] + abs(coefficient) * 3.7, 0],
                    color=color,
                    stroke_width=5,
                )
            )
            harmonic_label = "0" if harmonic == 0 else f"{harmonic:+d}"
            spectrum_labels.add(
                Text(harmonic_label, font_size=15, color=color).move_to(
                    [x, spectrum_origin[1] - 0.28, 0]
                )
            )
        spectrum_labels.add(
            Text(
                "harmonic index k  |  magnitude |c_k| (a.u.)",
                font_size=15,
                color=MUTED,
            ).move_to([3.15, -2.55, 0])
        )
        final_caption = _caption(
            self, "11 / SYNTHESIS",
            r"z(t)\longleftrightarrow\{c_k\},\qquad \operatorname{RMSE}(8)=0",
        )
        self.play(
            FadeIn(final_caption),
            Create(final_curve),
            Create(spectrum),
            FadeIn(spectrum_labels),
            run_time=2.6,
            rate_func=smooth,
        )
        self.wait(2.7)
