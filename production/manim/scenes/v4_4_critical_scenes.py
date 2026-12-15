"""Critical V4.4 Manim prototypes: M1.1, M1.4, M4.3, M5.2, M6.3 and M6.6.

M1.1 and M1.4 are deterministic mathematical demonstrations.
M4.3 is deliberately a qualitative S1 storyboard: the V4.4 script gives
physical parameters and a pole count, but not the complex pole/residue table
needed to reproduce Wilks et al.'s numerical Fig. 5.
"""

from __future__ import annotations

import base64
from io import BytesIO
from pathlib import Path
from typing import Any

import numpy as np
from manim import (
    Arrow,
    Axes,
    BLUE_C,
    Circle,
    Create,
    DOWN,
    DashedLine,
    DashedVMobject,
    DecimalNumber,
    Dot,
    FadeIn,
    FadeOut,
    ImageMobject,
    LEFT,
    Line,
    MathTex,
    MovingCameraScene,
    ORIGIN,
    Polygon,
    RED_C,
    RIGHT,
    Text,
    Transform,
    UP,
    UR,
    VGroup,
    ValueTracker,
    WHITE,
    always_redraw,
    linear,
)
from manim.mobject.utils import get_vectorized_mobject_class
from PIL import Image

from dft_studio.production.manim_pacing_v4_4 import (
    install_timed_scene_pacing,
)
from dft_studio.production.complex_plane_ambience_v4_4 import (
    build_complex_plane_ambient_vectors,
)
from dft_studio.production.manim_performance_v4_4 import perform_analytic_scene
from dft_studio.production.vector_only_manim import build_vector_only_phasor_chain
from dft_studio.visualization.phasor_dynamics import (
    damped_oscillator_state,
    dft_phasor_blocks,
    discrete_mode_phasors,
)

from dft_studio.production.v4_4_models import (
    alias_frequency_hz,
    ideal_antialias_response,
    bilateral_harmonic_pair,
    bilateral_pair_ellipse_parameters,
    bessel_partial_energy,
    bilinear_s_to_z,
    cavity_wake_poles,
    causal_exponential_lti_eigenvalue,
    circular_gaussian_smooth,
    complex_contour_fourier_coefficients,
    complex_fourier_partial_sum,
    discrete_fourier_transform,
    discrete_inner_product,
    dpss_eigensystem,
    exponential_s_to_z,
    fir_frequency_response,
    gaussian_fourier_transform,
    gaussian_time_signal,
    heat_equation_profile,
    iir_frequency_response,
    load_svg_polyline,
    moving_average_zeros,
    orthogonal_projection,
    one_bit_dither_quantize,
    overlap_add_convolution,
    parseval_periodic_energy,
    periodized_gaussian_fourier_coefficients,
    radix2_nontrivial_complex_multiplications,
    rectangular_window_sinc_response,
    real_trigonometric_to_complex,
    resample_closed_contour_arclength,
    sampled_spectrum_replicas,
    sinc_interpolate,
    short_time_fourier_transform,
    signed_contour_curvature,
    stokes_spectral_parameters,
    square_wave_fourier,
    theoretical_sine_sqnr_db,
    uniform_quantize,
    unitary_dft_matrix,
    vehicle_acceleration_psd,
    von_neumann_sigma_threshold,
    wind_transfer_function,
    mimo_sar_vertical_wavenumber,
    windowed_spectrum_db,
)

BG = "#07111D"
GRID = "#26384B"
AXIS = "#9AABBD"
SIGNAL = "#E9F6FA"
THERMAL = "#F1A45D"
MODE_COLORS = ("#45C8DF", "#A78BFA", "#FF7AB6")
GEM_COLOR = "#45C8DF"
SEM_COLOR = "#FF7A8A"


def _curve(axes: Axes, x_values: np.ndarray, y_values: np.ndarray, color: str, width: float = 2.6) -> Any:
    points = [axes.c2p(float(x), float(y)) for x, y in zip(x_values, y_values, strict=True)]
    result = get_vectorized_mobject_class()()
    result.set_points_as_corners(points)
    result.set_stroke(color=color, width=width, opacity=0.98)
    return result


def _heat_solution(
    x: np.ndarray,
    time: float,
    *,
    length: float,
    diffusivity: float,
    n_max: int = 36,
) -> np.ndarray:
    return heat_equation_profile(
        x,
        time,
        length=length,
        diffusivity=diffusivity,
        n_modes=n_max,
    )

class M25BilateralEllipses(MovingCameraScene):
    """M2.5 — unequal positive/negative Fourier coefficients trace a rotated ellipse."""

    def construct(self) -> None:
        self.camera.background_color = BG
        parameter_values = np.linspace(0.0, 2.0 * np.pi, 1200)
        c_positive = 3.0 * np.exp(1j * np.deg2rad(50.0))
        c_negative = 1.2 * np.exp(-1j * np.deg2rad(30.0))
        semimajor, semiminor, orientation = bilateral_pair_ellipse_parameters(
            c_positive,
            c_negative,
        )
        curve_values = bilateral_harmonic_pair(
            parameter_values,
            c_positive,
            c_negative,
        )

        title = Text(
            "M2.5  |  ASIMETRÍA BILATERAL → ELIPSE",
            font_size=24,
            color=SIGNAL,
        ).to_edge(UP, buff=0.25)
        axes = Axes(
            x_range=[-5.0, 5.0, 2.0],
            y_range=[-4.0, 4.0, 2.0],
            x_length=6.6,
            y_length=5.2,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.2, "include_numbers": False},
        ).move_to([-1.8, -0.05, 0])
        ellipse = _curve(
            axes,
            curve_values.real,
            curve_values.imag,
            GEM_COLOR,
            3.0,
        )
        phase = ValueTracker(0.0)
        ambient_basis = build_complex_plane_ambient_vectors(
            axes,
            phase,
            grid_coordinates=(-3.4, 0.0, 3.4),
            vector_length=0.34,
            opacity=0.11,
        )

        def positive_endpoint() -> np.ndarray:
            value = c_positive * np.exp(1j * phase.get_value())
            return axes.c2p(float(value.real), float(value.imag))

        def resultant_endpoint() -> np.ndarray:
            value = bilateral_harmonic_pair(
                np.array([phase.get_value()]),
                c_positive,
                c_negative,
            )[0]
            return axes.c2p(float(value.real), float(value.imag))

        first_vector = always_redraw(
            lambda: Arrow(
                axes.c2p(0.0, 0.0),
                positive_endpoint(),
                buff=0,
                color=THERMAL,
                stroke_width=3.4,
            )
        )
        second_vector = always_redraw(
            lambda: Arrow(
                positive_endpoint(),
                resultant_endpoint(),
                buff=0,
                color=MODE_COLORS[1],
                stroke_width=3.4,
            )
        )
        endpoint = always_redraw(
            lambda: Dot(resultant_endpoint(), radius=0.065, color=WHITE)
        )
        major_axis = Line(
            axes.c2p(-semimajor * np.cos(orientation), -semimajor * np.sin(orientation)),
            axes.c2p(semimajor * np.cos(orientation), semimajor * np.sin(orientation)),
            color=THERMAL,
            stroke_width=1.0,
        )
        coefficients = MathTex(
            r"c_{+1}=3e^{i50^\circ},\quad c_{-1}=1.2e^{-i30^\circ}",
            color=SIGNAL,
        ).scale(0.55).move_to([2.9, 1.6, 0])
        geometry = MathTex(
            rf"a={semimajor:.1f},\quad b={semiminor:.1f},"
            rf"\quad \theta={np.rad2deg(orientation):.0f}^\circ",
            color=GEM_COLOR,
        ).scale(0.65).move_to([3.0, 0.8, 0])
        explanation = VGroup(
            MathTex(r"a=|c_+|+|c_-|", color=THERMAL).scale(0.55),
            MathTex(r"b=\big||c_+|-|c_-|\big|", color=MODE_COLORS[1]).scale(0.55),
            Text("Si |c+| = |c-|, la elipse degenera en un segmento.", font_size=14, color=AXIS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to([3.0, -1.2, 0])
        epistemic_note = Text(
            "S1 · coeficientes elegidos para ilustrar la geometría bilateral",
            font_size=12,
            color=AXIS,
        ).move_to([1.8, -3.20, 0])
        self.add(
            title,
            axes,
            ambient_basis,
            ellipse,
            major_axis,
            coefficients,
            geometry,
            explanation,
        )
        self.add(first_vector, second_vector, endpoint, epistemic_note)
        self.play(phase.animate.set_value(2.0 * np.pi), run_time=5.0, rate_func=linear)
        self.wait(0.5)


class M11HeatEquation(MovingCameraScene):
    """M1.1 — thermal eigenmodes decay first; periodic complex harmonics follow."""

    def construct(self) -> None:
        self.camera.background_color = BG
        length, diffusivity = 4.0, 0.55
        x_values = np.linspace(0.0, length, 420)
        time = ValueTracker(0.0)

        heading = Text("M1.1  |  CALOR → FOURIER", font_size=25, color=SIGNAL).to_edge(UP, buff=0.28)
        heat_axes = Axes(
            x_range=[0, length, 1],
            y_range=[0, 1.15, 0.5],
            x_length=10.0,
            y_length=2.15,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.5, "include_numbers": False},
        ).move_to([0.0, 0.25, 0])
        heat_labels = VGroup(
            MathTex(r"x\in[0,L]", color=AXIS).scale(0.55).next_to(heat_axes, DOWN, buff=0.08),
            MathTex(r"\partial_tu=\alpha\,\partial_{xx}u", color=SIGNAL)
            .scale(0.68)
            .move_to([0.0, 2.35, 0]),
            MathTex(r"u(0,t)=u(L,t)=0", color=AXIS)
            .scale(0.50)
            .move_to([0.0, 1.90, 0]),
        )

        heat_curve = always_redraw(
            lambda: _curve(
                heat_axes,
                x_values,
                _heat_solution(
                    x_values,
                    time.get_value(),
                    length=length,
                    diffusivity=diffusivity,
                ),
                THERMAL,
                3.0,
            )
        )
        timer_value = DecimalNumber(
            0.0,
            num_decimal_places=2,
            include_sign=False,
            group_with_commas=False,
            unit=r"\,\mathrm{s}",
            color=THERMAL,
        ).scale(0.55)
        timer = VGroup(
            MathTex(r"t=", color=THERMAL).scale(0.55),
            timer_value,
        ).arrange(RIGHT, buff=0.05).move_to([4.35, 1.52, 0])
        timer_value.add_updater(lambda mob: mob.set_value(time.get_value()))

        modal_heading = Text(
            "MODOS ESPACIALES AMORTIGUADOS",
            font_size=17,
            color=AXIS,
        ).move_to([0.0, -1.48, 0])
        mode_axes = VGroup()
        mode_curves = VGroup()
        mode_formulas = VGroup()
        mode_centers = (-3.45, 0.0, 3.45)
        for index, n_mode in enumerate((1, 2, 3)):
            axes = Axes(
                x_range=[0, length, 2],
                y_range=[-1.05, 1.05, 1],
                x_length=3.0,
                y_length=0.58,
                tips=False,
                axis_config={"color": GRID, "stroke_width": 0.8, "include_numbers": False},
            ).move_to([mode_centers[index], -2.48, 0])
            color = MODE_COLORS[index]
            curve = always_redraw(
                lambda a=axes, n=n_mode, c=color: _curve(
                    a,
                    x_values,
                    np.sin(n * np.pi * x_values / length)
                    * np.exp(-diffusivity * (n * np.pi / length) ** 2 * time.get_value()),
                    c,
                    2.0,
                )
            )
            formula = MathTex(
                rf"\psi_{n_mode}(x,t)=\sin({n_mode}\pi x/L)e^{{-\alpha({n_mode}\pi/L)^2t}}",
                color=color,
            ).scale(0.37).next_to(axes, UP, buff=0.025)
            mode_axes.add(axes)
            mode_curves.add(curve)
            mode_formulas.add(formula)

        epistemic_note = Text(
            "S1 · perfil inicial y parámetros de difusión ilustrativos",
            font_size=13,
            color=AXIS,
        ).move_to([0.0, -3.35, 0])
        heat_group = VGroup(
            heading,
            heat_axes,
            heat_labels,
            heat_curve,
            timer,
            modal_heading,
            mode_axes,
            mode_curves,
            mode_formulas,
            epistemic_note,
        )
        self.add(heat_group)
        self.play(time.animate.set_value(2.4), run_time=5.0, rate_func=linear)
        self.wait(0.4)

        # Explicit transition: spatial coordinate x is replaced by temporal t on [0,T0].
        self.play(FadeOut(heat_group), run_time=0.8)
        plane_axes = Axes(
            x_range=[-1.35, 1.35, 0.5],
            y_range=[-1.35, 1.35, 0.5],
            x_length=5.2,
            y_length=5.2,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.4, "include_numbers": False},
        )
        unit_circle = Circle(radius=1.7, color=GRID, stroke_width=1.6)
        phase = ValueTracker(0.0)
        vector = always_redraw(
            lambda: Arrow(
                ORIGIN,
                np.array(
                    [1.7 * np.cos(phase.get_value()), 1.7 * np.sin(phase.get_value()), 0.0]
                ),
                buff=0,
                color=THERMAL,
                stroke_width=4.2,
                max_tip_length_to_length_ratio=0.12,
            )
        )
        endpoint = always_redraw(
            lambda: Dot(
                [1.7 * np.cos(phase.get_value()), 1.7 * np.sin(phase.get_value()), 0],
                radius=0.065,
                color=WHITE,
            )
        )
        complex_heading = Text("SEÑALES PERIÓDICAS · ESPACIO L²([0,T₀])", font_size=23, color=SIGNAL).to_edge(UP, buff=0.32)
        formula = MathTex(
            r"\phi_n(t)=e^{in\omega_0t},\qquad \omega_0=\frac{2\pi}{T_0}",
            color=SIGNAL,
        ).scale(0.72).move_to([0, -2.55, 0])
        inner_product = MathTex(
            r"\langle\phi_n,\phi_m\rangle=T_0\,\delta_{nm}",
            color=THERMAL,
        ).scale(0.72).move_to([0, -3.18, 0])
        time_label = MathTex(r"t\in[0,T_0]", color=AXIS).scale(0.58).next_to(plane_axes, DOWN, buff=0.15)
        complex_group = VGroup(plane_axes, unit_circle, vector, endpoint, complex_heading, formula, inner_product, time_label)
        self.add(complex_group)
        self.play(phase.animate.set_value(4.0 * np.pi), run_time=5.0, rate_func=linear)
        self.wait(0.5)


def _square_partial(x_values: np.ndarray, n_terms: int) -> np.ndarray:
    return square_wave_fourier(x_values, n_terms=n_terms)

def _error_area(axes: Axes, x_values: np.ndarray, error: np.ndarray) -> Polygon:
    stride = max(1, len(x_values) // 700)
    xs = x_values[::stride]
    ys = (error**2)[::stride]
    points = [axes.c2p(float(x), float(y)) for x, y in zip(xs, ys, strict=True)]
    points.extend([axes.c2p(float(xs[-1]), 0.0), axes.c2p(float(xs[0]), 0.0)])
    return Polygon(*points, stroke_width=0.4, stroke_color=BLUE_C, fill_color=BLUE_C, fill_opacity=0.18)


class M14GibbsL2LInf(MovingCameraScene):
    """M1.4 — synchronized L2 error contraction and non-vanishing L-infinity bound."""

    def construct(self) -> None:
        self.camera.background_color = BG
        left_x = np.linspace(-np.pi, np.pi, 10001)
        right_x = np.linspace(-0.20, 0.20, 14001)
        ideal_left = np.where(np.sin(left_x) >= 0.0, 1.0, -1.0)

        left_axes = Axes(
            x_range=[-np.pi, np.pi, np.pi],
            y_range=[-1.35, 1.35, 1],
            x_length=5.85,
            y_length=2.75,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.25, "include_numbers": False},
        ).move_to([-3.35, -0.25, 0])
        right_axes = Axes(
            x_range=[-0.20, 0.20, 0.10],
            y_range=[-1.35, 1.40, 1],
            x_length=5.35,
            y_length=2.75,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.25, "include_numbers": False},
        ).move_to([3.25, -0.25, 0])

        title = Text("M1.4  |  GIBBS: DOS NORMAS, DOS COMPORTAMIENTOS", font_size=22, color=SIGNAL).to_edge(UP, buff=0.26)
        left_title = MathTex(r"\|x-S_N\|_2^2\longrightarrow0", color=BLUE_C).scale(0.63).move_to([-3.35, 1.85, 0])
        right_title = MathTex(r"\|x-S_N\|_\infty\geq\frac{|\Delta|}{2}", color=THERMAL).scale(0.63).move_to([3.25, 1.85, 0])

        left_step = VGroup(
            Line(left_axes.c2p(-np.pi, -1), left_axes.c2p(0, -1), color=AXIS, stroke_width=1.7),
            Line(left_axes.c2p(0, 1), left_axes.c2p(np.pi, 1), color=AXIS, stroke_width=1.7),
        )
        right_step = VGroup(
            Line(right_axes.c2p(-0.20, -1), right_axes.c2p(0, -1), color=AXIS, stroke_width=1.7),
            Line(right_axes.c2p(0, 1), right_axes.c2p(0.20, 1), color=AXIS, stroke_width=1.7),
        )

        def left_data(n: int) -> tuple[Any, Polygon, float]:
            partial = _square_partial(left_x, n)
            error = ideal_left - partial
            squared_error = float(np.sum(error**2) * (left_x[1] - left_x[0]))
            return (
                _curve(left_axes, left_x[::2], partial[::2], SIGNAL, 2.15),
                _error_area(left_axes, left_x, error),
                squared_error,
            )

        def right_data(n: int) -> tuple[Any, float]:
            partial = _square_partial(right_x, n)
            local_max = float(partial[(right_x > 0.0) & (right_x < 0.18)].max())
            return _curve(right_axes, right_x, partial, SIGNAL, 2.3), local_max

        x_zero = right_axes.c2p(0.0, 0.0)
        x_half_jump = right_axes.c2p(0.0, 1.0)
        half_jump = Line(x_zero, x_half_jump, color=THERMAL, stroke_width=3.0)
        plateau = DashedLine(
            right_axes.c2p(-0.20, 1.0),
            right_axes.c2p(0.20, 1.0),
            color=AXIS,
            dash_length=0.09,
            stroke_width=1.2,
        )
        midpoint = DashedLine(
            right_axes.c2p(-0.20, 0.0),
            right_axes.c2p(0.20, 0.0),
            color=THERMAL,
            dash_length=0.08,
            stroke_width=1.2,
        )
        bound_label = MathTex(r"|\Delta|/2=1", color=THERMAL).scale(0.47).next_to(half_jump, RIGHT, buff=0.12)
        peak_reference = DashedLine(
            right_axes.c2p(0.0, 1.17898),
            right_axes.c2p(0.20, 1.17898),
            color=RED_C,
            dash_length=0.07,
            stroke_width=1.15,
        )
        peak_label = MathTex(r"1+0.08949|\Delta|", color=RED_C).scale(0.40).move_to([4.25, 1.45, 0])

        initial_n = 5
        left_curve, area, error_energy = left_data(initial_n)
        right_curve, local_peak = right_data(initial_n)
        metric = MathTex(
            rf"N={initial_n}\qquad \int_{{-\pi}}^{{\pi}}|x-S_N|^2dx={error_energy:.3f}",
            color=BLUE_C,
        ).scale(0.52).move_to([-3.25, -2.45, 0])
        peak_metric = MathTex(rf"\max S_N={local_peak:.3f}", color=RED_C).scale(0.50).move_to([3.25, -2.45, 0])

        self.add(
            title,
            left_title,
            right_title,
            left_axes,
            right_axes,
            left_step,
            right_step,
            area,
            left_curve,
            right_curve,
            half_jump,
            plateau,
            midpoint,
            bound_label,
            peak_reference,
            peak_label,
            metric,
            peak_metric,
        )

        for n in (25, 125, 500):
            next_left, next_area, next_energy = left_data(n)
            next_right, next_peak = right_data(n)
            next_metric = MathTex(
                rf"N={n}\qquad \int_{{-\pi}}^{{\pi}}|x-S_N|^2dt={next_energy:.3f}",
                color=BLUE_C,
            ).scale(0.52).move_to([-3.25, -2.45, 0])
            next_peak_metric = MathTex(rf"\max S_N={next_peak:.3f}", color=RED_C).scale(0.50).move_to([3.25, -2.45, 0])
            self.play(
                *[
                    Transform(target, source)
                    for target, source in (
                        (left_curve, next_left),
                        (area, next_area),
                        (right_curve, next_right),
                        (metric, next_metric),
                        (peak_metric, next_peak_metric),
                    )
                ],
                run_time=1.7,
                rate_func=linear,
            )
        self.wait(0.7)


class M52SamplingAliasing(MovingCameraScene):
    """M5.2 — aliasing, finite sinc reconstruction and ideal anti-alias filtering."""

    def construct(self) -> None:
        self.camera.background_color = BG
        sampling_hz = 10_000.0
        input_hz = 7_000.0
        alias_hz = alias_frequency_hz(input_hz, sampling_hz)
        sample_indices = np.arange(-16, 17, dtype=np.float64)
        sample_values = np.cos(2.0 * np.pi * input_hz * sample_indices / sampling_hz)
        visible_indices = np.arange(-8, 9, dtype=np.float64)

        # Stage 1 — the 7 kHz tone and its 3 kHz alias share the same samples.
        normalized_time = np.linspace(-8.0, 8.0, 1800)
        original = np.cos(2.0 * np.pi * 0.7 * normalized_time)
        alias = np.cos(2.0 * np.pi * 0.3 * normalized_time)
        title = Text(
            "M5.2  |  ALIASING: 7 kHz → 3 kHz",
            font_size=25,
            color=SIGNAL,
        ).to_edge(UP, buff=0.22)
        axes = Axes(
            x_range=[-8, 8, 2],
            y_range=[-1.3, 1.3, 1],
            x_length=10.4,
            y_length=2.65,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.2, "include_numbers": False},
        ).move_to([0.0, 0.55, 0])
        original_curve = _curve(axes, normalized_time, original, THERMAL, 2.4)
        alias_curve = DashedVMobject(
            _curve(axes, normalized_time, alias, GEM_COLOR, 2.0),
            num_dashes=120,
        )
        visible_values = np.cos(2.0 * np.pi * 0.7 * visible_indices)
        sample_dots = VGroup(
            *[
                Dot(
                    axes.c2p(float(index), float(value)),
                    radius=0.045,
                    color=WHITE,
                )
                for index, value in zip(visible_indices, visible_values, strict=True)
            ]
        )
        sample_stems = VGroup(
            *[
                Line(
                    axes.c2p(float(index), 0.0),
                    axes.c2p(float(index), float(value)),
                    color=WHITE,
                    stroke_width=0.9,
                    stroke_opacity=0.55,
                )
                for index, value in zip(visible_indices, visible_values, strict=True)
            ]
        )
        alias_equation = MathTex(
            r"x[n]=\cos(2\pi\,0.7n)=\cos(2\pi\,0.3n)",
            color=SIGNAL,
        ).scale(0.56).move_to([0.0, -1.42, 0])
        sampling_equation = MathTex(
            rf"f_s=10\,\mathrm{{kHz}},\quad f_0=7\,\mathrm{{kHz}},"
            rf"\quad f_a={alias_hz / 1000.0:.0f}\,\mathrm{{kHz}}",
            color=THERMAL,
        ).scale(0.55).move_to([0.0, -2.12, 0])
        stage_one = VGroup(
            axes,
            original_curve,
            sample_dots,
            sample_stems,
            alias_equation,
            sampling_equation,
        )
        self.add(title, stage_one)
        self.play(Create(alias_curve), run_time=1.2)
        stage_one.add(alias_curve)
        self.wait(0.35)

        # Stage 2 — interpolate the discrete sequence with a finite sinc sum.
        self.play(FadeOut(stage_one), run_time=0.45)
        reconstruction_time = np.linspace(-6.0, 6.0, 1800)
        exact_alias = np.cos(2.0 * np.pi * 0.3 * reconstruction_time)
        reconstruction_axes = Axes(
            x_range=[-6, 6, 2],
            y_range=[-1.3, 1.3, 1],
            x_length=10.4,
            y_length=2.65,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.2, "include_numbers": False},
        ).move_to([0.0, 0.55, 0])
        exact_alias_curve = DashedVMobject(
            _curve(reconstruction_axes, reconstruction_time, exact_alias, AXIS, 1.5),
            num_dashes=120,
        )
        reconstruction_dots = VGroup(
            *[
                Dot(
                    reconstruction_axes.c2p(float(index), float(value)),
                    radius=0.042,
                    color=WHITE,
                )
                for index, value in zip(
                    visible_indices,
                    visible_values,
                    strict=True,
                )
            ]
        )
        sinc_equation = MathTex(
            r"\hat{x}_{16}(u)=\sum_{n=-16}^{16}x[n]\,\mathrm{sinc}(u-n)",
            color=SIGNAL,
        ).scale(0.55).move_to([0.0, -1.55, 0])
        sinc_definition = MathTex(
            r"\mathrm{sinc}(u)=\frac{\sin(\pi u)}{\pi u},\quad u=t/T_s",
            color=THERMAL,
        ).scale(0.53).move_to([0.0, -2.22, 0])
        truncation_note = Text(
            "N finito; la interpolación ideal requiere soporte infinito",
            font_size=13,
            color=AXIS,
        ).move_to([0.0, -3.05, 0])
        progress_label = Text(
            "N = 0",
            font_size=17,
            color=GEM_COLOR,
        ).move_to([4.55, 1.45, 0])
        stage_two_base = VGroup(
            reconstruction_axes,
            exact_alias_curve,
            reconstruction_dots,
            sinc_equation,
            sinc_definition,
            truncation_note,
            progress_label,
        )
        self.play(FadeIn(stage_two_base), run_time=0.65)

        # Reveal the truncated sinc sum symmetrically: 1, 3, 7, 15 and 33 samples.
        partial_curve = None
        for radius in (0, 1, 3, 7, 16):
            active_samples = np.abs(sample_indices) <= radius
            partial_values = sinc_interpolate(
                sample_indices[active_samples],
                sample_values[active_samples],
                reconstruction_time,
            )
            next_curve = _curve(
                reconstruction_axes,
                reconstruction_time,
                partial_values,
                GEM_COLOR,
                2.7,
            )
            next_label = Text(
                f"N = {radius}",
                font_size=17,
                color=GEM_COLOR,
            ).move_to(progress_label.get_center())
            if partial_curve is None:
                partial_curve = next_curve
                self.play(Create(partial_curve), run_time=0.55)
            else:
                self.play(
                    Transform(partial_curve, next_curve),
                    Transform(progress_label, next_label),
                    run_time=0.65,
                )
            self.wait(0.12)

        stage_two = VGroup(stage_two_base, partial_curve)
        self.wait(0.35)

        # Stage 3 — filter before sampling; the ideal LPF rejects the 7 kHz tone.
        self.play(FadeOut(stage_two), run_time=0.45)
        filter_axes = Axes(
            x_range=[0, 10, 2],
            y_range=[0, 1.2, 0.5],
            x_length=10.4,
            y_length=2.65,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.2, "include_numbers": False},
        ).move_to([0.0, 0.55, 0])
        passband = Polygon(
            filter_axes.c2p(0.0, 0.0),
            filter_axes.c2p(5.0, 0.0),
            filter_axes.c2p(5.0, 1.0),
            filter_axes.c2p(0.0, 1.0),
            stroke_width=0.0,
            fill_color=GEM_COLOR,
            fill_opacity=0.16,
        )
        cutoff_line = DashedLine(
            filter_axes.c2p(5.0, 0.0),
            filter_axes.c2p(5.0, 1.05),
            color=GEM_COLOR,
            stroke_width=2.0,
        )
        input_spike = Line(
            filter_axes.c2p(input_hz / 1000.0, 0.0),
            filter_axes.c2p(input_hz / 1000.0, 0.95),
            color=THERMAL,
            stroke_width=4.0,
        )
        anti_alias_gain = float(
            ideal_antialias_response(
                np.array([input_hz], dtype=np.float64),
                sampling_hz,
            )[0]
        )
        residual_height = 0.95 * anti_alias_gain
        if residual_height == 0.0:
            rejected_component = Dot(
                filter_axes.c2p(input_hz / 1000.0, 0.0),
                radius=0.07,
                color=GEM_COLOR,
            )
        else:
            rejected_component = Line(
                filter_axes.c2p(input_hz / 1000.0, 0.0),
                filter_axes.c2p(input_hz / 1000.0, residual_height),
                color=GEM_COLOR,
                stroke_width=3.0,
            )
        cutoff_label = MathTex(
            r"f_c=f_s/2=5\,\mathrm{kHz}",
            color=GEM_COLOR,
        ).scale(0.58).move_to([-2.75, 1.48, 0])
        input_label = MathTex(
            r"f_0=7\,\mathrm{kHz}",
            color=THERMAL,
        ).scale(0.58).move_to([3.45, 1.48, 0])
        filter_equation = MathTex(
            r"H_{\mathrm{AA}}(f)=\operatorname{rect}(f/f_s)",
            color=SIGNAL,
        ).scale(0.65).move_to([0.0, -1.55, 0])
        output_equation = MathTex(
            r"X_{\mathrm{AA}}(7\,\mathrm{kHz})=0"
            r"\quad\Rightarrow\quad x_{\mathrm{AA}}[n]=0",
            color=GEM_COLOR,
        ).scale(0.58).move_to([0.0, -2.35, 0])
        filter_note = Text(
            "Filtro ideal aplicado antes del muestreo",
            font_size=14,
            color=AXIS,
        ).move_to([0.0, -3.08, 0])
        self.play(FadeIn(passband), Create(filter_axes), Create(cutoff_line), run_time=0.65)
        self.play(Create(input_spike), FadeIn(cutoff_label), FadeIn(input_label), run_time=0.55)
        self.play(
            FadeOut(input_spike),
            FadeIn(rejected_component),
            FadeIn(filter_equation),
            FadeIn(output_equation),
            FadeIn(filter_note),
            run_time=0.7,
        )
        self.wait(0.7)

class M63CooleyTukeyButterfly(MovingCameraScene):
    """M6.3 — three radix-2 butterfly stages and the operation-count comparison."""

    def construct(self) -> None:
        self.camera.background_color = BG
        title = Text(
            "M6.3  |  COOLEY–TUKEY: DIT / DIF",
            font_size=25,
            color=SIGNAL,
        ).to_edge(UP, buff=0.25)
        stage_x = (-4.5, -1.5, 1.5, 4.5)
        y_positions = np.linspace(1.45, -1.45, 8)
        stages = VGroup()
        wires = VGroup()
        nodes = VGroup()
        labels = VGroup()

        for stage, x_pos in enumerate(stage_x):
            stage_nodes = VGroup(
                *[
                    Dot([x_pos, float(y), 0], radius=0.055, color=THERMAL if stage == 0 else GEM_COLOR)
                    for y in y_positions
                ]
            )
            nodes.add(stage_nodes)
            labels.add(
                Text(
                    "ENTRADA" if stage == 0 else "SALIDA" if stage == 3 else f"ETAPA {stage}",
                    font_size=15,
                    color=AXIS,
                ).move_to([x_pos, 1.95, 0])
            )
            stages.add(stage_nodes)

        for stage in range(3):
            half_span = 2**stage
            for base in range(0, 8, 2 * half_span):
                for offset in range(half_span):
                    upper = base + offset
                    lower = upper + half_span
                    wires.add(
                        Line(
                            [stage_x[stage] + 0.07, y_positions[upper], 0],
                            [stage_x[stage + 1] - 0.07, y_positions[upper], 0],
                            color=GRID,
                            stroke_width=1.2,
                        )
                    )
                    wires.add(
                        Line(
                            [stage_x[stage] + 0.07, y_positions[lower], 0],
                            [stage_x[stage + 1] - 0.07, y_positions[lower], 0],
                            color=GRID,
                            stroke_width=1.2,
                        )
                    )
                    wires.add(
                        Line(
                            [stage_x[stage] + 0.07, y_positions[upper], 0],
                            [stage_x[stage + 1] - 0.07, y_positions[lower], 0],
                            color=MODE_COLORS[stage],
                            stroke_width=1.7,
                        )
                    )
                    wires.add(
                        Line(
                            [stage_x[stage] + 0.07, y_positions[lower], 0],
                            [stage_x[stage + 1] - 0.07, y_positions[upper], 0],
                            color=MODE_COLORS[stage],
                            stroke_width=1.7,
                        )
                    )

        fft_products = radix2_nontrivial_complex_multiplications(2**20)
        complexity = VGroup(
            MathTex(r"N^2\approx1.10\times10^{12}", color=THERMAL).scale(0.75),
            MathTex(
                rf"\frac{{N}}{{2}}\log_2N={fft_products:,}".replace(",", r"\,"),
                color=GEM_COLOR,
            ).scale(0.75),
            Text("N = 2²⁰ = 1 048 576 muestras", font_size=19, color=AXIS),
        ).arrange(DOWN, buff=0.18).move_to([0.0, -2.55, 0])
        # Representative DIT branches across the three butterfly stages.
        representative_wires = tuple(wires[index] for index in (0, 2, 8, 10, 24, 26))
        perform_analytic_scene(
            self, "M6.3", title=title, paths=representative_wires,
            visuals=(stages,), equations=(complexity,), labels=(labels,),
            accent=GEM_COLOR,
        )


class M66DPSSMultitaper(MovingCameraScene):
    """M6.6 — compute the prolate matrix eigensystem and expose the 2NW transition."""

    def construct(self) -> None:
        self.camera.background_color = BG
        n_samples = 64
        time_bandwidth = 4.0
        eigenvalues, eigenvectors = dpss_eigensystem(n_samples, time_bandwidth)
        sample_index = np.arange(n_samples, dtype=float)

        title = Text(
            "M6.6  |  DPSS: CONCENTRACIÓN ÓPTIMA EN BANDA",
            font_size=23,
            color=SIGNAL,
        ).to_edge(UP, buff=0.22)
        eigen_axes = Axes(
            x_range=[0, n_samples, 8],
            y_range=[0, 1.05, 0.25],
            x_length=10.0,
            y_length=1.55,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([0.0, 1.0, 0])
        bars = VGroup()
        for index, value in enumerate(eigenvalues):
            x0 = float(index)
            x1 = x0 + 0.72
            color = GEM_COLOR if index < int(2 * time_bandwidth) else AXIS
            bars.add(
                Polygon(
                    eigen_axes.c2p(x0, 0.0),
                    eigen_axes.c2p(x1, 0.0),
                    eigen_axes.c2p(x1, float(value)),
                    eigen_axes.c2p(x0, float(value)),
                    stroke_width=0.25,
                    stroke_color=BG,
                    fill_color=color,
                    fill_opacity=0.9,
                )
            )

        transition = DashedLine(
            eigen_axes.c2p(2.0 * time_bandwidth, 0.0),
            eigen_axes.c2p(2.0 * time_bandwidth, 1.0),
            color=THERMAL,
            dash_length=0.08,
            stroke_width=1.5,
        )
        transition_label = MathTex(
            r"2NW=8",
            color=THERMAL,
        ).scale(0.50).next_to(transition, UP, buff=0.04)
        concentration_formula = MathTex(
            r"B[n,n]=2W,\quad W=\frac{NW}{N}=0.0625",
            color=SIGNAL,
        ).scale(0.57).move_to([0.0, 2.02, 0])

        taper_axes = Axes(
            x_range=[0, n_samples - 1, 16],
            y_range=[-0.45, 0.45, 0.15],
            x_length=10.0,
            y_length=1.45,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([0.0, -1.35, 0])
        taper_curves = VGroup()
        taper_offsets = (0.20, 0.0, -0.20)
        taper_labels = VGroup()
        for index, offset in enumerate(taper_offsets):
            values = 1.7 * eigenvectors[:, index] + offset
            taper_curves.add(
                _curve(
                    taper_axes,
                    sample_index,
                    values,
                    MODE_COLORS[index],
                    2.2,
                )
            )
            taper_labels.add(
                MathTex(
                    rf"v^{{({index})}}:\lambda={eigenvalues[index]:.6f}",
                    color=MODE_COLORS[index],
                ).scale(0.42).move_to([3.3, -2.35 - index * 0.26, 0])
            )

        parameters = MathTex(
            rf"N={n_samples},\quad NW={time_bandwidth:g},\quad "
            rf"\#\{{\lambda_k>0.9\}}={int(np.sum(eigenvalues > 0.9))}",
            color=AXIS,
        ).scale(0.52).move_to([-3.0, -2.48, 0])
        note = Text(
            "Multitaper: ancho de banda 2W controlado ↔ menor varianza espectral",
            font_size=14,
            color=SIGNAL,
        ).move_to([0.0, -3.22, 0])
        source_note = Text(
            "S1 · N=64 y NW=4 elegidos para demo; autovectores calculados de B.",
            font_size=12,
            color=AXIS,
        ).to_edge(DOWN, buff=0.10)

        self.add(title, eigen_axes, concentration_formula, taper_axes)
        self.play(
            *[FadeIn(bar) for bar in bars],
            run_time=1.3,
        )
        self.play(Create(transition), FadeIn(transition_label), run_time=0.6)
        self.play(
            *[Create(curve) for curve in taper_curves],
            FadeIn(taper_labels),
            FadeIn(parameters),
            FadeIn(note),
            FadeIn(source_note),
            run_time=1.5,
        )
        self.wait(0.7)


class M82RocBiboCrossing(MovingCameraScene):
    """M8.2 — pole crossing, ROC stability and discrete modal phasor evolution."""

    def construct(self) -> None:
        self.camera.background_color = BG
        pole_radius = ValueTracker(0.70)
        sample_index = ValueTracker(0.0)
        pole_angle = np.deg2rad(35.0)
        title = Text(
            "M8.2  |  ROC Y ESTABILIDAD BIBO",
            font_size=24,
            color=SIGNAL,
        ).to_edge(UP, buff=0.25)
        axes = Axes(
            x_range=[-1.4, 1.4, 0.5],
            y_range=[-1.4, 1.4, 0.5],
            x_length=5.9,
            y_length=5.9,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-1.75, -0.05, 0])
        origin = axes.c2p(0.0, 0.0)
        unit_radius = float(np.linalg.norm(axes.c2p(1.0, 0.0) - origin))
        unit_circle = Circle(
            radius=unit_radius,
            color=GEM_COLOR,
            stroke_width=2.2,
        ).move_to(origin)
        roc_boundary = always_redraw(
            lambda: DashedVMobject(
                Circle(
                    radius=unit_radius * pole_radius.get_value(),
                    color=THERMAL,
                    stroke_width=1.8,
                ).move_to(origin),
                num_dashes=70,
            )
        )
        pole = always_redraw(
            lambda: Dot(
                axes.c2p(
                    pole_radius.get_value() * np.cos(pole_angle),
                    pole_radius.get_value() * np.sin(pole_angle),
                ),
                radius=0.075,
                color=RED_C,
            )
        )
        pole_vector = always_redraw(
            lambda: Line(
                origin,
                axes.c2p(
                    pole_radius.get_value() * np.cos(pole_angle),
                    pole_radius.get_value() * np.sin(pole_angle),
                ),
                color=THERMAL,
                stroke_width=1.7,
            ).set_opacity(0.86)
        )
        radius_label = always_redraw(
            lambda: MathTex(
                rf"r_p={pole_radius.get_value():.2f}",
                color=RED_C,
            ).scale(0.55).move_to([2.7, 1.65, 0])
        )
        stability = always_redraw(
            lambda: Text(
                "BIBO ESTABLE" if pole_radius.get_value() < 1.0 else "BIBO INESTABLE",
                font_size=22,
                color=GEM_COLOR if pole_radius.get_value() < 1.0 else RED_C,
            ).move_to([2.9, 0.85, 0])
        )
        roc_formula = MathTex(
            r"\mathrm{Causal:}\quad \mathrm{ROC}:|z|>r_p",
            color=SIGNAL,
        ).scale(0.62).move_to([2.8, -0.20, 0])
        stable_formula = MathTex(
            r"\mathrm{BIBO}\iff |z|=1\subset\mathrm{ROC}",
            color=SIGNAL,
        ).scale(0.60).move_to([2.8, -0.85, 0])

        modal_axes = Axes(
            x_range=[-6.0, 6.0, 3.0],
            y_range=[-6.0, 6.0, 3.0],
            x_length=2.0,
            y_length=2.0,
            tips=False,
            axis_config={
                "color": AXIS,
                "stroke_width": 0.65,
                "include_numbers": False,
                "include_ticks": False,
            },
        ).move_to([2.85, -2.60, 0])

        def modal_chain() -> VGroup:
            radius = pole_radius.get_value()
            positive_pole = radius * np.exp(1j * pole_angle)
            poles = np.array([positive_pole, np.conj(positive_pole)], dtype=np.complex128)
            residues = np.array([0.5 + 0.0j, 0.5 + 0.0j], dtype=np.complex128)
            components = discrete_mode_phasors(
                poles,
                residues,
                int(round(sample_index.get_value())),
            )
            return build_vector_only_phasor_chain(
                modal_axes,
                components,
                harmonics=np.array([1, -1], dtype=np.int64),
                width=1.55,
                opacity=0.95,
                max_vectors=2,
                positive_color=GEM_COLOR,
                negative_color=THERMAL,
                resultant_color=WHITE,
            )

        discrete_modes = always_redraw(modal_chain)
        modal_formula = MathTex(
            r"h[n]=\\frac12p^n+\\frac12\\overline{p}^{\\,n}",
            color=SIGNAL,
        ).scale(0.48).move_to([2.85, -1.48, 0])
        sample_value = DecimalNumber(
            0,
            num_decimal_places=0,
            include_sign=False,
            group_with_commas=False,
            color=THERMAL,
        ).scale(0.42)
        sample_value.add_updater(
            lambda mob: mob.set_value(float(round(sample_index.get_value())))
        )
        sample_label = VGroup(
            MathTex(r"n=", color=THERMAL).scale(0.46),
            sample_value,
        ).arrange(RIGHT, buff=0.04).move_to([2.85, -3.38, 0])

        circle_label = MathTex(r"|z|=1", color=GEM_COLOR).scale(0.5).move_to([-1.75, 3.10, 0])
        parameter_note = Text(
            "S1 · par de polos conjugados y radios elegidos para ilustrar el cruce",
            font_size=11,
            color=AXIS,
        ).move_to([-1.60, -3.58, 0])
        self.add(
            title,
            axes,
            unit_circle,
            circle_label,
            roc_boundary,
            pole,
            pole_vector,
            radius_label,
            stability,
            roc_formula,
            stable_formula,
            modal_axes,
            discrete_modes,
            modal_formula,
            sample_label,
            parameter_note,
        )
        self.play(
            pole_radius.animate.set_value(1.0),
            sample_index.animate.set_value(6.0),
            run_time=2.0,
            rate_func=linear,
        )
        self.wait(0.45)
        self.play(
            pole_radius.animate.set_value(1.15),
            sample_index.animate.set_value(12.0),
            run_time=1.7,
            rate_func=linear,
        )
        self.wait(0.5)



class M83BodeFirIirStateSpace(MovingCameraScene):
    """M8.3 — illustrative FIR/IIR responses and a minimal state-space realization."""

    def construct(self) -> None:
        self.camera.background_color = BG
        omega = np.linspace(0.0, np.pi, 900)
        fir = fir_frequency_response(np.array([0.25, 0.5, 0.25]), omega)
        iir = iir_frequency_response(
            np.array([0.3]),
            np.array([1.0, -0.7]),
            omega,
        )
        floor_db = -40.0
        fir_db = np.maximum(20.0 * np.log10(np.maximum(np.abs(fir), 1e-12)), floor_db)
        iir_db = 20.0 * np.log10(np.abs(iir))

        title = Text(
            "M8.3  |  BODE, FIR / IIR Y ESPACIO DE ESTADOS",
            font_size=23,
            color=SIGNAL,
        ).to_edge(UP, buff=0.25)
        fir_axes = Axes(
            x_range=[0, np.pi, np.pi / 2],
            y_range=[floor_db, 5, 10],
            x_length=4.9,
            y_length=2.7,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-2.8, -0.35, 0])
        iir_axes = Axes(
            x_range=[0, np.pi, np.pi / 2],
            y_range=[-18, 5, 5],
            x_length=4.9,
            y_length=2.7,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([2.8, -0.35, 0])
        fir_curve = _curve(fir_axes, omega, fir_db, GEM_COLOR, 2.8)
        iir_curve = _curve(iir_axes, omega, iir_db, THERMAL, 2.8)
        fir_label = Text("FIR simétrico · cero doble en z = −1", font_size=16, color=GEM_COLOR).move_to([-2.8, 1.45, 0])
        iir_label = Text("IIR estable · polo p = 0.7", font_size=16, color=THERMAL).move_to([2.8, 1.45, 0])
        fir_equation = MathTex(
            r"H_{FIR}(z)=\frac14(1+z^{-1})^2",
            r"\qquad h[n]=h[2-n]",
            color=GEM_COLOR,
        ).scale(0.50).move_to([-2.8, -2.15, 0])
        iir_equation = MathTex(
            r"H_{IIR}(z)=\frac{0.3}{1-0.7z^{-1}}",
            color=THERMAL,
        ).scale(0.54).move_to([2.8, -2.15, 0])
        state_space = MathTex(
            r"x[n+1]=0.7x[n]+u[n],\quad y[n]=0.21x[n]+0.3u[n]",
            color=SIGNAL,
        ).scale(0.55).move_to([0.0, -2.85, 0])
        note = Text(
            "S1 · parámetros ilustrativos para mostrar geometría y fase lineal",
            font_size=13,
            color=AXIS,
        ).to_edge(DOWN, buff=0.12)
        self.play(
            FadeIn(title),
            Create(fir_axes),
            Create(iir_axes),
            run_time=0.8,
        )
        self.play(
            Create(fir_curve),
            Create(iir_curve),
            FadeIn(fir_label),
            FadeIn(iir_label),
            run_time=1.7,
        )
        self.play(
            FadeIn(fir_equation),
            FadeIn(iir_equation),
            FadeIn(state_space),
            FadeIn(note),
            run_time=0.8,
        )
        self.wait(0.6)


class M84MovingAverageCascade(MovingCameraScene):
    """M8.4 — three MAF stages, exact DC pole-zero cancellation and no PLL/FLL."""

    def construct(self) -> None:
        self.camera.background_color = BG
        title = Text(
            "M8.4  |  CASCADA FIR MAF · ST-DFT / TRUE-RMS",
            font_size=23,
            color=SIGNAL,
        ).to_edge(UP, buff=0.25)
        unit_circle = Circle(radius=1.42, color=GRID, stroke_width=1.6).move_to([-3.2, -0.1, 0])
        origin = np.array([-3.2, -0.1, 0.0])
        pole_zero = Dot(origin + np.array([1.42, 0.0, 0.0]), radius=0.11, color=THERMAL)
        cancelled_dc_zero = Circle(
            radius=0.16,
            color=GEM_COLOR,
            stroke_width=2.2,
        ).move_to(origin + np.array([1.42, 0.0, 0.0]))
        pole_label = MathTex(
            r"z=1:\quad \mathrm{polo}+\mathrm{cero}",
            color=THERMAL,
        ).scale(0.43).move_to([-3.2, 1.75, 0])
        root_dots = VGroup()
        for value in moving_average_zeros(12):
            point = origin + np.array([1.42 * value.real, 1.42 * value.imag, 0.0])
            root_dots.add(Dot(point, radius=0.045, color=GEM_COLOR))
        root_dots.add(pole_zero)

        stages = VGroup()
        connectors = VGroup()
        stage_centers = (-0.4, 1.9, 4.2)
        for index, x_pos in enumerate(stage_centers, start=1):
            block = Polygon(
                [x_pos - 0.78, -0.45, 0],
                [x_pos + 0.78, -0.45, 0],
                [x_pos + 0.78, 0.45, 0],
                [x_pos - 0.78, 0.45, 0],
                color=GEM_COLOR,
                stroke_width=2.0,
                fill_color=GRID,
                fill_opacity=0.55,
            )
            label = MathTex(r"H_{MAF}(z)", color=SIGNAL).scale(0.56).move_to([x_pos, 0.05, 0])
            number = Text(f"MAF {index}", font_size=14, color=AXIS).move_to([x_pos, -0.78, 0])
            stages.add(VGroup(block, label, number))
        for x0, x1 in zip(stage_centers, stage_centers[1:], strict=False):
            connectors.add(
                Arrow(
                    [x0 + 0.80, 0.0, 0.0],
                    [x1 - 0.80, 0.0, 0.0],
                    buff=0,
                    color=THERMAL,
                    stroke_width=2.0,
                )
            )

        formula = MathTex(
            r"H_{MAF}(z)=\frac1N\frac{1-z^{-N}}{1-z^{-1}}",
            color=SIGNAL,
        ).scale(0.66).move_to([1.0, 1.55, 0])
        performance = VGroup(
            MathTex(r"\mathrm{muescas}<-190\,\mathrm{dB}", color=GEM_COLOR).scale(0.55),
            MathTex(r"\mathrm{lobulos\ laterales}<-150\,\mathrm{dB}", color=THERMAL).scale(0.55),
        ).arrange(DOWN, buff=0.18).move_to([1.0, -1.65, 0])
        architecture = Text(
            "ST-DFT + True-RMS · SIN PLL / FLL",
            font_size=19,
            color=SIGNAL,
        ).move_to([1.0, -2.55, 0])
        note = Text(
            "S1 · N=12 solo esquematiza las raíces; el valor no está fijado aquí. Arquitectura: Terriche et al. (2022).",
            font_size=13,
            color=AXIS,
        ).to_edge(DOWN, buff=0.12)

        self.add(title, unit_circle, root_dots, pole_label, cancelled_dc_zero)
        self.play(
            *[FadeIn(stage) for stage in stages],
            *[Create(connector) for connector in connectors],
            FadeIn(formula),
            run_time=1.2,
        )
        self.play(FadeIn(performance), FadeIn(architecture), FadeIn(note), run_time=0.8)
        self.wait(0.7)


class M53QuantizationSqnrDtft(MovingCameraScene):
    """M5.3 — uniform quantization, quantization noise and the discrete-time domain."""

    def construct(self) -> None:
        self.camera.background_color = BG
        n_samples = 48
        bits = 4
        sample_index = np.arange(n_samples, dtype=float)
        signal = np.cos(2.0 * np.pi * 5.0 * sample_index / n_samples)
        quantized, step = uniform_quantize(signal, bits=bits, full_scale=1.0)
        sqnr = theoretical_sine_sqnr_db(bits)

        title = Text(
            "M5.3  |  CUANTIZACIÓN UNIFORME Y SQNR",
            font_size=24,
            color=SIGNAL,
        ).to_edge(UP, buff=0.24)
        axes = Axes(
            x_range=[0, n_samples - 1, 8],
            y_range=[-1.2, 1.2, 0.5],
            x_length=10.2,
            y_length=3.25,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.2, "include_numbers": False},
        ).move_to([0.0, 0.15, 0])
        original_curve = _curve(axes, sample_index, signal, THERMAL, 2.3)
        quantized_dots = VGroup(
            *[
                Dot(axes.c2p(float(n), float(value)), radius=0.045, color=WHITE)
                for n, value in zip(sample_index, quantized, strict=True)
            ]
        )
        quantized_stairs = VGroup()
        quantization_error = VGroup()
        for index in range(n_samples - 1):
            quantized_stairs.add(
                Line(
                    axes.c2p(float(index), float(quantized[index])),
                    axes.c2p(float(index + 1), float(quantized[index])),
                    color=GEM_COLOR,
                    stroke_width=2.0,
                )
            )
            quantized_stairs.add(
                Line(
                    axes.c2p(float(index + 1), float(quantized[index])),
                    axes.c2p(float(index + 1), float(quantized[index + 1])),
                    color=GEM_COLOR,
                    stroke_width=1.3,
                )
            )
            quantization_error.add(
                Line(
                    axes.c2p(float(index), float(signal[index])),
                    axes.c2p(float(index), float(quantized[index])),
                    color=RED_C,
                    stroke_width=1.0,
                    stroke_opacity=0.65,
                )
            )
        formulas = VGroup(
            MathTex(r"\Delta=\frac{2V_{FS}}{2^B}", color=SIGNAL).scale(0.55),
            MathTex(r"P_e=\frac{\Delta^2}{12}", color=THERMAL).scale(0.55),
            MathTex(
                rf"\mathrm{{SQNR}}\approx6.02B+1.76={sqnr:.2f}\,\mathrm{{dB}}",
                color=GEM_COLOR,
            ).scale(0.55),
        ).arrange(RIGHT, buff=0.35).move_to([0.0, -2.10, 0])
        data = Text(
            f"B = {bits} bits   ·   Δ = {step:.3f}   ·   cuantificador uniforme mid-rise",
            font_size=16,
            color=AXIS,
        ).move_to([0.0, -2.70, 0])
        dtft = MathTex(
            r"X(e^{i\Omega})=\sum_{n\in\mathbb Z}x[n]e^{-i\Omega n}",
            color=SIGNAL,
        ).scale(0.55).move_to([0.0, -3.28, 0])
        self.add(title, axes, original_curve)
        self.play(
            Create(quantized_stairs),
            FadeIn(quantized_dots),
            run_time=1.3,
        )
        self.play(
            FadeIn(quantization_error),
            FadeIn(formulas),
            FadeIn(data),
            FadeIn(dtft),
            run_time=0.9,
        )
        self.wait(0.5)


class M64SpectralLeakageWindows(MovingCameraScene):
    """M6.4 — compare exact off-bin leakage for rectangular and Hann windows."""

    def construct(self) -> None:
        self.camera.background_color = BG
        n_samples = 64
        n = np.arange(n_samples, dtype=float)
        tone_bin = 5.3
        tone_frequency = tone_bin / n_samples
        signal = np.cos(2.0 * np.pi * tone_frequency * n)
        rectangular = np.ones(n_samples)
        hann = 0.5 - 0.5 * np.cos(2.0 * np.pi * n / (n_samples - 1))
        frequency, rectangular_db = windowed_spectrum_db(
            signal,
            rectangular,
            4096,
        )
        _, hann_db = windowed_spectrum_db(signal, hann, 4096)

        title = Text(
            "M6.4  |  FUGA ESPECTRAL Y VENTANAS",
            font_size=24,
            color=SIGNAL,
        ).to_edge(UP, buff=0.24)
        rect_axes = Axes(
            x_range=[0, 0.5, 0.1],
            y_range=[-60, 5, 20],
            x_length=4.8,
            y_length=2.85,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-2.85, -0.15, 0])
        hann_axes = Axes(
            x_range=[0, 0.5, 0.1],
            y_range=[-60, 5, 20],
            x_length=4.8,
            y_length=2.85,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([2.85, -0.15, 0])
        rect_curve = _curve(rect_axes, frequency, rectangular_db, THERMAL, 2.3)
        hann_curve = _curve(hann_axes, frequency, hann_db, GEM_COLOR, 2.3)
        tone_rect = DashedLine(
            rect_axes.c2p(tone_frequency, -60),
            rect_axes.c2p(tone_frequency, 0),
            color=WHITE,
            dash_length=0.07,
            stroke_width=1.0,
        )
        tone_hann = DashedLine(
            hann_axes.c2p(tone_frequency, -60),
            hann_axes.c2p(tone_frequency, 0),
            color=WHITE,
            dash_length=0.07,
            stroke_width=1.0,
        )
        rect_label = Text(
            "RECTANGULAR · primer lóbulo ≈ −13.3 dB",
            font_size=14,
            color=THERMAL,
        ).move_to([-2.85, 1.55, 0])
        hann_label = Text(
            "HANN · primer lóbulo ≈ −31.5 dB",
            font_size=14,
            color=GEM_COLOR,
        ).move_to([2.85, 1.55, 0])
        rayleigh = MathTex(
            r"\Delta f_{Rayleigh}=\frac{f_s}{N}",
            color=SIGNAL,
        ).scale(0.60).move_to([0.0, -2.20, 0])
        zero_padding = Text(
            "Zero-padding densifica la rejilla DTFT; no añade resolución física.",
            font_size=15,
            color=AXIS,
        ).move_to([0.0, -2.85, 0])
        note = Text(
            "Tono no coherente: k₀ = 5.3 bins · N = 64 · ventana Hann frente a rectangular",
            font_size=13,
            color=AXIS,
        ).to_edge(DOWN, buff=0.12)

        self.add(title)
        self.play(
            Create(rect_axes),
            Create(hann_axes),
            Create(rect_curve),
            Create(hann_curve),
            Create(tone_rect),
            Create(tone_hann),
            FadeIn(rect_label),
            FadeIn(hann_label),
            run_time=1.8,
        )
        self.play(FadeIn(rayleigh), FadeIn(zero_padding), FadeIn(note), run_time=0.8)
        self.wait(0.6)


class M61DftConjugateSymmetry(MovingCameraScene):
    """M6.1 — real-signal conjugacy and an exact, block-aggregated DFT phasor sum."""

    def construct(self) -> None:
        self.camera.background_color = BG
        size = 16
        harmonic = 3
        sample_index = np.arange(size)
        sequence = np.cos(2.0 * np.pi * harmonic * sample_index / size)
        spectrum = discrete_fourier_transform(sequence)
        block_vectors = dft_phasor_blocks(
            sequence.astype(np.complex128),
            harmonic,
            block_count=8,
        ) / size

        title = Text(
            "M6.1  |  DFT Y SIMETRÍA CONJUGADA",
            font_size=24,
            color=SIGNAL,
        ).to_edge(UP, buff=0.25)
        circle_axes = Axes(
            x_range=[-1.4, 1.4, 1],
            y_range=[-1.4, 1.4, 1],
            x_length=4.5,
            y_length=4.5,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-3.0, 0.0, 0])
        unit_circle = Circle(radius=1.55, color=GRID, stroke_width=1.3)
        roots = VGroup()
        for k in range(size):
            angle = 2.0 * np.pi * k / size
            color = THERMAL if k in (harmonic, size - harmonic) else AXIS
            roots.add(
                Dot(
                    [1.55 * np.cos(angle) - 3.0, 1.55 * np.sin(angle), 0],
                    radius=0.052 if k in (harmonic, size - harmonic) else 0.028,
                    color=color,
                )
            )
        phasor_chain = build_vector_only_phasor_chain(
            circle_axes,
            block_vectors,
            width=1.65,
            opacity=0.82,
            max_vectors=16,
            positive_color=GEM_COLOR,
            negative_color=THERMAL,
            neutral_color=SIGNAL,
        )
        bins_label = MathTex(
            r"\Omega_k=\frac{2\pi k}{N},\qquad \frac{X[3]}{N}=0.5",
            color=SIGNAL,
        ).scale(0.52).move_to([-3.0, -2.55, 0])

        spectrum_axes = Axes(
            x_range=[0, size - 1, 2],
            y_range=[0, 1.1, 0.25],
            x_length=5.4,
            y_length=3.25,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([3.0, 0.0, 0])
        bars = VGroup()
        for k, value in enumerate(spectrum):
            magnitude = abs(value) / (size / 2.0)
            x0 = float(k)
            x1 = x0 + 0.58
            color = GEM_COLOR if k == harmonic else THERMAL if k == size - harmonic else GRID
            bars.add(
                Polygon(
                    spectrum_axes.c2p(x0, 0.0),
                    spectrum_axes.c2p(x1, 0.0),
                    spectrum_axes.c2p(x1, float(magnitude)),
                    spectrum_axes.c2p(x0, float(magnitude)),
                    stroke_width=0.4,
                    stroke_color=BG,
                    fill_color=color,
                    fill_opacity=0.9,
                )
            )
        symmetry = MathTex(
            r"x[n]\in\mathbb R\Rightarrow X[N-k]=\overline{X[k]}",
            color=SIGNAL,
        ).scale(0.62).move_to([0.0, -3.05, 0])
        note = Text(
            "N = 16 · tono coherente k = 3 · la cadena suma los 16 términos en 8 bloques exactos",
            font_size=13,
            color=AXIS,
        ).to_edge(DOWN, buff=0.12)
        self.add(title, circle_axes, unit_circle, roots, spectrum_axes)
        self.play(*[FadeIn(bar) for bar in bars], Create(phasor_chain), run_time=1.0)
        self.play(FadeIn(bins_label), FadeIn(symmetry), FadeIn(note), run_time=0.7)
        self.wait(0.6)


class M62UnitaryFourierMatrix(MovingCameraScene):
    """M6.2 — the normalized DFT matrix is unitary and preserves Euclidean energy."""

    def construct(self) -> None:
        self.camera.background_color = BG
        size = 4
        matrix = unitary_dft_matrix(size)
        signal = np.array([1.0, 2.0, 0.0, -1.0])
        transformed = matrix @ signal
        residual = float(np.linalg.norm(matrix.conj().T @ matrix - np.eye(size)))
        input_energy = float(np.vdot(signal, signal).real)
        output_energy = float(np.vdot(transformed, transformed).real)

        title = Text(
            "M6.2  |  MATRIZ DE FOURIER Y UNITARIEDAD",
            font_size=24,
            color=SIGNAL,
        ).to_edge(UP, buff=0.25)
        matrix_equation = MathTex(
            r"U_4=\frac12\begin{bmatrix}"
            r"1&1&1&1\\"
            r"1&-i&-1&i\\"
            r"1&-1&1&-1\\"
            r"1&i&-1&-i"
            r"\end{bmatrix}",
            color=SIGNAL,
        ).scale(0.75).move_to([-2.4, 0.25, 0])
        unitary_condition = MathTex(
            r"U_4^HU_4=I_4",
            color=GEM_COLOR,
        ).scale(0.78).move_to([2.6, 1.0, 0])
        residual_label = MathTex(
            rf"\|U_4^HU_4-I_4\|_F={residual:.1e}",
            color=AXIS,
        ).scale(0.55).move_to([2.6, 0.15, 0])
        vector_equation = MathTex(
            r"x=[1,2,0,-1]^T",
            r"\quad U_4x=[1,\frac{1-3i}{2},0,\frac{1+3i}{2}]^T",
            color=SIGNAL,
        ).scale(0.52).move_to([0.0, -1.55, 0])
        parseval = MathTex(
            rf"\|x\|_2^2={input_energy:.0f}"
            rf"\qquad \|U_4x\|_2^2={output_energy:.0f}",
            color=THERMAL,
        ).scale(0.75).move_to([0.0, -2.55, 0])
        note = Text(
            "La normalización por √N convierte la DFT en un operador unitario.",
            font_size=14,
            color=AXIS,
        ).to_edge(DOWN, buff=0.15)
        perform_analytic_scene(
            self, "M6.2", title=title,
            equations=(matrix_equation, unitary_condition, residual_label, vector_equation, parseval),
            notes=(note,),
            focus_targets=(matrix_equation, unitary_condition, vector_equation, parseval),
            accent=GEM_COLOR,
        )


class M12RealAndComplexFourier(MovingCameraScene):
    """M1.2 — real sine/cosine terms and conjugate complex phasors are equivalent."""

    def construct(self) -> None:
        self.camera.background_color = BG
        a_coefficients = {1: 0.8, 2: -0.2}
        b_coefficients = {1: 0.0, 2: 0.35}
        coefficients = real_trigonometric_to_complex(
            a_coefficients,
            b_coefficients,
            a0=0.4,
        )
        phase = ValueTracker(0.0)
        title = Text(
            "M1.2  |  REPRESENTACIÓN TRIGONOMÉTRICA Y COMPLEJA",
            font_size=23,
            color=SIGNAL,
        ).to_edge(UP, buff=0.25)
        plane = Axes(
            x_range=[-1.6, 1.6, 0.5],
            y_range=[-1.6, 1.6, 0.5],
            x_length=5.4,
            y_length=5.4,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-2.6, -0.05, 0])
        unit_circle = Circle(radius=1.35, color=GRID, stroke_width=1.3)
        ordered = [-2, -1, 1, 2]
        dc_vector = Arrow(
            plane.c2p(0.0, 0.0),
            plane.c2p(float(coefficients[0].real), float(coefficients[0].imag)),
            buff=0,
            color=AXIS,
            stroke_width=2.4,
        )
        arrows = VGroup()
        for index, harmonic in enumerate(ordered):

            def start_point(k: int = harmonic) -> np.ndarray:
                total = coefficients[0] + sum(
                    coefficients[j] * np.exp(1j * j * phase.get_value())
                    for j in ordered
                    if ordered.index(j) < ordered.index(k)
                )
                return plane.c2p(float(total.real), float(total.imag))

            def end_point(k: int = harmonic) -> np.ndarray:
                total = coefficients[0] + sum(
                    coefficients[j] * np.exp(1j * j * phase.get_value())
                    for j in ordered
                    if ordered.index(j) <= ordered.index(k)
                )
                return plane.c2p(float(total.real), float(total.imag))

            arrows.add(
                always_redraw(
                    lambda s=start_point, e=end_point, idx=index: Arrow(
                        s(),
                        e(),
                        buff=0,
                        color=MODE_COLORS[idx % len(MODE_COLORS)],
                        stroke_width=3.0,
                        max_tip_length_to_length_ratio=0.16,
                    )
                )
            )

        final_point = always_redraw(
            lambda: Dot(
                plane.c2p(
                    float(complex_fourier_partial_sum(
                        coefficients,
                        np.array([phase.get_value()]),
                    )[0].real),
                    0.0,
                ),
                radius=0.07,
                color=WHITE,
            )
        )
        real_projection = always_redraw(
            lambda: DashedLine(
                plane.c2p(
                    float(complex_fourier_partial_sum(
                        coefficients,
                        np.array([phase.get_value()]),
                    )[0].real),
                    0.0,
                ),
                plane.c2p(
                    float(complex_fourier_partial_sum(
                        coefficients,
                        np.array([phase.get_value()]),
                    )[0].real),
                    float(complex_fourier_partial_sum(
                        coefficients,
                        np.array([phase.get_value()]),
                    )[0].imag),
                ),
                color=AXIS,
                dash_length=0.04,
            )
        )
        trig_formula = MathTex(
            r"x(t)=\frac{a_0}{2}+\sum_{n=1}^{2}"
            r"(a_n\cos nt+b_n\sin nt)",
            color=THERMAL,
        ).scale(0.52).move_to([2.7, 1.55, 0])
        complex_formula = MathTex(
            r"x(t)=\sum_{k=-2}^{2}c_ke^{ikt}",
            color=SIGNAL,
        ).scale(0.62).move_to([2.7, 0.78, 0])
        symmetry = MathTex(
            r"c_{-k}=\overline{c_k}",
            color=GEM_COLOR,
        ).scale(0.72).move_to([2.7, -0.05, 0])
        coefficients_text = MathTex(
            r"c_1=0.4,\quad c_{-1}=0.4",
            r"\quad c_2=-0.1-0.175i",
            color=AXIS,
        ).scale(0.43).move_to([2.8, -1.0, 0])
        note = Text(
            "Los pares conjugados cancelan la parte imaginaria de una señal real.",
            font_size=14,
            color=AXIS,
        ).move_to([2.8, -1.75, 0])
        real_value = always_redraw(
            lambda: MathTex(
                rf"x(t)={complex_fourier_partial_sum(coefficients, np.array([phase.get_value()]))[0].real:.3f}",
                color=THERMAL,
            ).scale(0.62).move_to([2.8, -2.55, 0])
        )
        self.add(
            title,
            plane,
            unit_circle,
            dc_vector,
            arrows,
            final_point,
            real_projection,
            trig_formula,
            complex_formula,
            symmetry,
            coefficients_text,
            note,
            real_value,
        )
        self.play(phase.animate.set_value(2.0 * np.pi), run_time=6.0, rate_func=linear)
        self.wait(0.5)


class M13DirichletAndGibbs(MovingCameraScene):
    """M1.3 — partial sums converge at continuity points and to the midpoint at a jump."""

    def construct(self) -> None:
        self.camera.background_color = BG
        x = np.linspace(-np.pi, np.pi, 3601)
        title = Text(
            "M1.3  |  DIRICHLET Y FENÓMENO DE GIBBS",
            font_size=24,
            color=SIGNAL,
        ).to_edge(UP, buff=0.25)
        axes = Axes(
            x_range=[-np.pi, np.pi, np.pi / 2],
            y_range=[-1.35, 1.35, 1],
            x_length=10.3,
            y_length=4.4,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.1, "include_numbers": False},
        ).move_to([0.0, -0.05, 0])
        left_step = Line(axes.c2p(-np.pi, -1), axes.c2p(0, -1), color=AXIS, stroke_width=1.6)
        right_step = Line(axes.c2p(0, 1), axes.c2p(np.pi, 1), color=AXIS, stroke_width=1.6)
        midpoint = DashedLine(
            axes.c2p(-np.pi, 0),
            axes.c2p(np.pi, 0),
            color=THERMAL,
            dash_length=0.07,
            stroke_width=1.2,
        )
        midpoint_label = MathTex(
            r"S_N(0)\to\frac{x(0^-)+x(0^+)}2=0",
            color=THERMAL,
        ).scale(0.58).move_to([0.0, -2.45, 0])
        partials = VGroup()
        for n_max, color in ((5, MODE_COLORS[0]), (25, MODE_COLORS[1]), (125, GEM_COLOR)):
            values = square_wave_fourier(x, n_max)
            partials.add(_curve(axes, x, values, color, 1.9))
        formula = MathTex(
            r"S_N(t)=\frac4\pi\sum_{m=0}^{N-1}\frac{\sin((2m+1)t)}{2m+1}",
            color=SIGNAL,
        ).scale(0.59).move_to([0.0, 2.05, 0])
        criterion = Text(
            "Dirichlet: integrabilidad absoluta · variación acotada · finitos extremos y saltos",
            font_size=14,
            color=AXIS,
        ).move_to([0.0, 2.70, 0])
        overshoot = MathTex(
            r"\text{sobrepico limite}\approx0.08949|\Delta|\;(8.95\%)",
            color=RED_C,
        ).scale(0.62).move_to([0.0, -3.15, 0])
        legend = VGroup(
            MathTex(r"N=5", color=MODE_COLORS[0]).scale(0.45),
            MathTex(r"N=25", color=MODE_COLORS[1]).scale(0.45),
            MathTex(r"N=125", color=GEM_COLOR).scale(0.45),
        ).arrange(RIGHT, buff=0.35).move_to([0, 1.55, 0])
        self.add(title, axes, left_step, right_step, midpoint, formula, criterion)
        self.play(*[Create(curve) for curve in partials], run_time=2.0)
        self.play(FadeIn(legend), FadeIn(midpoint_label), FadeIn(overshoot), run_time=0.8)
        self.wait(0.6)


class M24ComplexFasorChain(MovingCameraScene):
    """M2.4 — a dense harmonic spectrum rendered as a vector-only phasor chain."""

    def construct(self) -> None:
        self.camera.background_color = BG
        coefficients = {
            -3: 0.13 * np.exp(1j * 0.8),
            -2: 0.22 * np.exp(-1j * 0.5),
            -1: 0.48 * np.exp(1j * 0.2),
            1: 0.72 * np.exp(1j * 0.45),
            2: 0.31 * np.exp(-1j * 0.9),
            3: 0.16 * np.exp(1j * 1.2),
        }
        harmonics = tuple(sorted(coefficients, key=lambda k: (abs(k), k < 0)))
        parameter = ValueTracker(0.0)
        title = Text(
            "M2.4  |  CADENA DE FASORES: SOLO COMPONENTES VECTORIALES",
            font_size=21,
            color=SIGNAL,
        ).to_edge(UP, buff=0.25)
        axes = Axes(
            x_range=[-1.8, 1.8, 0.5],
            y_range=[-1.8, 1.8, 0.5],
            x_length=6.0,
            y_length=6.0,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 0.8, "include_numbers": False},
        ).move_to([-2.4, -0.05, 0])
        ambient_basis = build_complex_plane_ambient_vectors(
            axes,
            parameter,
            grid_coordinates=(-1.2, 0.0, 1.2),
            vector_length=0.14,
            opacity=0.10,
        )
        vectors = always_redraw(
            lambda: build_vector_only_phasor_chain(
                axes,
                [
                    coefficients[k] * np.exp(1j * k * parameter.get_value())
                    for k in harmonics
                ],
                harmonics=harmonics,
                width=1.75,
                opacity=0.94,
                max_vectors=32,
            )
        )
        formula = MathTex(
            r"z_K(t)=\sum_{k=-K}^{K}c_ke^{ik\omega_0t}",
            color=SIGNAL,
        ).scale(0.58).move_to([2.8, 1.45, 0])
        interpretation = VGroup(
            MathTex(r"|c_k|\;\text{modulo}", color=THERMAL).scale(0.52),
            MathTex(r"\arg(c_k)\;\text{fase inicial}", color=GEM_COLOR).scale(0.52),
            MathTex(r"k\omega_0\;\text{velocidad angular}", color=MODE_COLORS[2]).scale(0.52),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to([2.8, 0.0, 0])
        note = Text(
            "Segmentos agrupados; el vector resultante conserva la suma exacta.",
            font_size=12,
            color=AXIS,
        ).move_to([2.8, -2.1, 0])
        self.add(title, axes, ambient_basis, vectors, formula, interpretation, note)
        self.play(parameter.animate.set_value(2.0 * np.pi), run_time=7.0, rate_func=linear)
        self.wait(0.5)


class M21HilbertL1L2(MovingCameraScene):
    """M2.1 — compare L1 and L2 accumulation for integrable, energy and power signals."""

    def construct(self) -> None:
        self.camera.background_color = BG
        time = np.linspace(0.0, 100.0, 30001)
        dt = time[1] - time[0]
        exponential = np.exp(-0.7 * time)
        sinc = np.sinc(time)
        cosine = np.cos(2.0 * np.pi * 0.25 * time)

        windows = np.array([1.0, 2.0, 5.0, 10.0, 25.0, 50.0, 100.0])
        l1_sinc = []
        l2_sinc = []
        l1_cosine = []
        l2_cosine = []
        for limit in windows:
            mask = time <= limit
            l1_sinc.append(float(np.sum(np.abs(sinc[mask])) * dt))
            l2_sinc.append(float(np.sum(np.abs(sinc[mask]) ** 2) * dt))
            l1_cosine.append(float(np.sum(np.abs(cosine[mask])) * dt))
            l2_cosine.append(float(np.sum(np.abs(cosine[mask]) ** 2) * dt))

        title = Text(
            "M2.1  |  ESPACIOS L¹ Y L²",
            font_size=25,
            color=SIGNAL,
        ).to_edge(UP, buff=0.25)
        axes = Axes(
            x_range=[0, 100, 20],
            y_range=[0, 1.1, 0.2],
            x_length=4.7,
            y_length=2.6,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-2.8, 0.1, 0])
        exponential_curve = _curve(axes, time, exponential, THERMAL, 2.5)
        sinc_curve = _curve(axes, time, sinc, GEM_COLOR, 2.0)
        axes_label = MathTex(
            r"e^{-at}\in L^1\cap L^2,\quad \mathrm{sinc}\in L^2\setminus L^1",
            color=SIGNAL,
        ).scale(0.48).move_to([-2.6, -1.75, 0])
        accumulation_axes = Axes(
            x_range=[0, 100, 20],
            y_range=[0, 100, 20],
            x_length=4.7,
            y_length=2.6,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([2.8, 0.1, 0])
        l1_curve = _curve(accumulation_axes, windows, np.array(l1_cosine), RED_C, 2.2)
        l2_curve = _curve(accumulation_axes, windows, np.array(l2_cosine), THERMAL, 2.2)
        l1_sinc_curve = _curve(accumulation_axes, windows, np.array(l1_sinc), GEM_COLOR, 2.0)
        accumulation_label = MathTex(
            r"\int_{-T}^{T}|\cos t|dt\uparrow\infty,\quad"
            r"\int_{-T}^{T}|\cos t|^2dt\uparrow\infty",
            color=SIGNAL,
        ).scale(0.43).move_to([2.8, -1.85, 0])
        sinc_energy = MathTex(
            r"\int_0^\infty|\mathrm{sinc}(t)|^2dt=\frac12",
            color=GEM_COLOR,
        ).scale(0.45).move_to([2.8, -2.35, 0])
        legend = VGroup(
            MathTex(r"\mathrm{L}^1:\ \int|x|", color=RED_C).scale(0.42),
            MathTex(r"\mathrm{L}^2:\ \int|x|^2", color=THERMAL).scale(0.42),
            MathTex(r"\mathrm{sinc}:\ \int|x|", color=GEM_COLOR).scale(0.42),
        ).arrange(RIGHT, buff=0.25).move_to([0.0, -2.55, 0])
        inner_product = MathTex(
            r"\langle x,y\rangle=\int_{-\infty}^{\infty}x(t)\overline{y(t)}dt",
            color=SIGNAL,
        ).scale(0.52).move_to([0.0, -3.20, 0])
        self.add(title, axes, accumulation_axes, exponential_curve, sinc_curve)
        self.play(
            Create(l1_curve),
            Create(l2_curve),
            Create(l1_sinc_curve),
            run_time=1.4,
        )
        self.play(
            FadeIn(axes_label),
            FadeIn(accumulation_label),
            FadeIn(sinc_energy),
            FadeIn(legend),
            FadeIn(inner_product),
            run_time=0.8,
        )
        self.wait(0.6)


class M22OrthogonalProjection(MovingCameraScene):
    """M2.2 — projection minimizes error and leaves an orthogonal residual."""

    def construct(self) -> None:
        self.camera.background_color = BG
        basis = np.array([[1.0], [0.45]], dtype=np.complex128)
        vector = np.array([2.2, 1.6], dtype=np.complex128)
        projection, residual, coefficients = orthogonal_projection(vector, basis)
        title = Text(
            "M2.2  |  PROYECCIÓN ORTOGONAL ÓPTIMA",
            font_size=24,
            color=SIGNAL,
        ).to_edge(UP, buff=0.25)
        axes = Axes(
            x_range=[-0.5, 3.0, 0.5],
            y_range=[-0.5, 2.5, 0.5],
            x_length=6.2,
            y_length=5.0,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-1.2, -0.1, 0])
        line = DashedLine(
            axes.c2p(-0.35, -0.1575),
            axes.c2p(2.7, 1.215),
            color=GRID,
            dash_length=0.09,
            stroke_width=1.4,
        )
        origin = axes.c2p(0.0, 0.0)
        projected = axes.c2p(float(projection[0].real), float(projection[1].real))
        actual = axes.c2p(float(vector[0].real), float(vector[1].real))
        projection_arrow = Arrow(origin, projected, buff=0, color=GEM_COLOR, stroke_width=3.3)
        residual_arrow = Arrow(projected, actual, buff=0, color=THERMAL, stroke_width=3.3)
        vector_arrow = Arrow(origin, actual, buff=0, color=WHITE, stroke_width=2.8)
        right_angle = MathTex(r"\perp", color=THERMAL).scale(0.55).move_to([0.4, 1.25, 0])
        labels = VGroup(
            MathTex(r"x", color=WHITE).scale(0.65).next_to(vector_arrow.get_end(), UR, buff=0.07),
            MathTex(r"P_Vx", color=GEM_COLOR).scale(0.58).next_to(projection_arrow.get_end(), DOWN, buff=0.08),
            MathTex(r"r=x-P_Vx", color=THERMAL).scale(0.52).next_to(residual_arrow.get_end(), RIGHT, buff=0.08),
        )
        formula = MathTex(
            r"\min_{v\in V}\|x-v\|_2"
            r"\quad\Longleftrightarrow\quad"
            r"\langle x-P_Vx,\phi_m\rangle=0",
            color=SIGNAL,
        ).scale(0.46).move_to([2.75, 1.55, 0])
        coefficients_text = MathTex(
            rf"c={coefficients[0].real:.3f}",
            rf"\quad \|r\|_2={np.linalg.norm(residual):.3f}",
            color=GEM_COLOR,
        ).scale(0.55).move_to([2.8, 0.55, 0])
        orthogonality = MathTex(
            rf"|\langle r,\phi\rangle|={abs(discrete_inner_product(residual, basis[:, 0])):.1e}",
            color=THERMAL,
        ).scale(0.52).move_to([2.8, -0.35, 0])
        note = Text(
            "S1 · vector y subespacio de dimensión 1; analogía geométrica de Hilbert",
            font_size=13,
            color=AXIS,
        ).move_to([2.8, -1.35, 0])
        self.add(title, axes, line)
        self.play(Create(vector_arrow), Create(projection_arrow), Create(residual_arrow), run_time=1.3)
        self.play(
            FadeIn(right_angle),
            FadeIn(labels),
            FadeIn(formula),
            FadeIn(coefficients_text),
            FadeIn(orthogonality),
            FadeIn(note),
            run_time=0.9,
        )
        self.wait(0.6)


class M23BesselParseval(MovingCameraScene):
    """M2.3 — cumulative Fourier coefficient energy obeys Bessel and Parseval."""

    def construct(self) -> None:
        self.camera.background_color = BG
        period = 2.0 * np.pi
        coefficients = np.array(
            [0.2, 0.4, 0.4, -0.1 - 0.175j, -0.1 + 0.175j],
            dtype=np.complex128,
        )
        partial_energies = [
            bessel_partial_energy(coefficients[:count])
            for count in range(1, len(coefficients) + 1)
        ]
        total_energy = parseval_periodic_energy(coefficients, period)
        time = np.linspace(0.0, period, 800)
        signal = complex_fourier_partial_sum(
            {0: coefficients[0], 1: coefficients[1], -1: coefficients[2], 2: coefficients[3], -2: coefficients[4]},
            time,
        ).real

        title = Text(
            "M2.3  |  DESIGUALDAD DE BESSEL Y PARSEVAL",
            font_size=24,
            color=SIGNAL,
        ).to_edge(UP, buff=0.25)
        signal_axes = Axes(
            x_range=[0, period, np.pi / 2],
            y_range=[-0.7, 1.2, 0.5],
            x_length=5.2,
            y_length=2.7,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-3.0, 0.1, 0])
        signal_curve = _curve(signal_axes, time, signal, THERMAL, 2.4)
        bars_axes = Axes(
            x_range=[0, len(coefficients), 1],
            y_range=[0, 0.65, 0.1],
            x_length=5.1,
            y_length=2.7,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([3.0, 0.1, 0])
        bars = VGroup()
        for index, value in enumerate(np.abs(coefficients) ** 2):
            color = GEM_COLOR if index < 3 else MODE_COLORS[1]
            x0 = float(index)
            x1 = x0 + 0.72
            bars.add(
                Polygon(
                    bars_axes.c2p(x0, 0),
                    bars_axes.c2p(x1, 0),
                    bars_axes.c2p(x1, float(value)),
                    bars_axes.c2p(x0, float(value)),
                    fill_color=color,
                    fill_opacity=0.9,
                    stroke_color=BG,
                )
            )
        energy_line = DashedLine(
            bars_axes.c2p(0, partial_energies[-1]),
            bars_axes.c2p(len(coefficients), partial_energies[-1]),
            color=THERMAL,
            dash_length=0.08,
            stroke_width=1.2,
        )
        energy_formula = MathTex(
            rf"E_{{T_0}}=T_0\sum_k|c_k|^2={total_energy:.3f}",
            color=SIGNAL,
        ).scale(0.56).move_to([0.0, -2.10, 0])
        bessel_formula = MathTex(
            r"\sum_{k=-N}^{N}|c_k|^2"
            r"\leq\frac1{T_0}\int_0^{T_0}|x(t)|^2dt",
            color=GEM_COLOR,
        ).scale(0.52).move_to([0.0, -2.85, 0])
        note = Text(
            "La base completa convierte Bessel en igualdad: identidad de Parseval.",
            font_size=14,
            color=AXIS,
        ).to_edge(DOWN, buff=0.12)
        self.add(title, signal_axes, bars_axes, signal_curve, energy_line)
        self.play(*[FadeIn(bar) for bar in bars], run_time=1.1)
        self.play(FadeIn(energy_formula), FadeIn(bessel_formula), FadeIn(note), run_time=0.8)
        self.wait(0.6)


class M31ContinuousFourierLimit(MovingCameraScene):
    """M3.1 — periodic Gaussian spectral lines become dense as T0 increases."""

    def construct(self) -> None:
        self.camera.background_color = BG
        period = ValueTracker(4.0)
        omega = np.linspace(-7.0, 7.0, 1000)
        continuous = gaussian_fourier_transform(omega, sigma=0.8)
        title = Text(
            "M3.1  |  DEL ESPECTRO DISCRETO AL CONTINUO",
            font_size=24,
            color=SIGNAL,
        ).to_edge(UP, buff=0.24)
        axes = Axes(
            x_range=[-7.0, 7.0, 2.0],
            y_range=[0.0, 2.2, 0.5],
            x_length=10.2,
            y_length=3.8,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.1, "include_numbers": False},
        ).move_to([0.0, -0.1, 0])
        envelope = _curve(axes, omega, continuous, GEM_COLOR, 2.6)

        def spectral_lines() -> VGroup:
            t0 = period.get_value()
            harmonics = np.arange(-40, 41, dtype=int)
            coefficients = periodized_gaussian_fourier_coefficients(
                harmonics,
                t0,
                sigma=0.8,
            )
            result = VGroup()
            for n, coefficient in zip(harmonics, coefficients, strict=True):
                frequency = 2.0 * np.pi * n / t0
                if abs(frequency) > 7.0:
                    continue
                spectral_density = abs(t0 * coefficient)
                result.add(
                    Line(
                        axes.c2p(float(frequency), 0.0),
                        axes.c2p(float(frequency), float(spectral_density)),
                        color=THERMAL,
                        stroke_width=2.0,
                    )
                )
                result.add(
                    Dot(
                        axes.c2p(float(frequency), float(spectral_density)),
                        radius=0.035,
                        color=WHITE,
                    )
                )
            return result

        lines = always_redraw(spectral_lines)
        spacing = always_redraw(
            lambda: MathTex(
                rf"\Delta\omega=\frac{{2\pi}}{{T_0}}={2.0*np.pi/period.get_value():.3f}",
                color=THERMAL,
            ).scale(0.56).move_to([0.0, 1.95, 0])
        )
        period_label = always_redraw(
            lambda: MathTex(
                rf"T_0={period.get_value():.1f}",
                color=AXIS,
            ).scale(0.55).move_to([4.75, 1.45, 0])
        )
        relation = MathTex(
            r"c_n=\frac{X(\omega_n)}{T_0},\quad"
            r"\omega_n=\frac{2\pi n}{T_0}",
            color=SIGNAL,
        ).scale(0.6).move_to([0.0, -2.45, 0])
        legend = VGroup(
            MathTex(r"T_0|c_n|=|X(\omega_n)|", color=THERMAL).scale(0.5),
            MathTex(r"|X(\omega)|", color=GEM_COLOR).scale(0.5),
        ).arrange(RIGHT, buff=0.45).move_to([0.0, -3.05, 0])
        self.add(title, axes, envelope, lines, spacing, period_label, relation, legend)
        self.play(period.animate.set_value(16.0), run_time=6.0, rate_func=linear)
        self.wait(0.6)


class M32PlancherelAndDistributions(MovingCameraScene):
    """M3.2 — Gaussian Fourier pair, Plancherel norm and the distributional impulse."""

    def construct(self) -> None:
        self.camera.background_color = BG
        time = np.linspace(-4.5, 4.5, 1000)
        omega = np.linspace(-4.5, 4.5, 1000)
        sigma = 0.8
        signal = gaussian_time_signal(time, sigma)
        spectrum = gaussian_fourier_transform(omega, sigma)
        time_energy = np.sqrt(np.pi) * sigma
        frequency_energy = 2.0 * np.pi * time_energy
        normalized_frequency_energy = frequency_energy / (2.0 * np.pi)
        title = Text(
            "M3.2  |  PLANCHEREL Y DISTRIBUCIONES TEMPERADAS",
            font_size=23,
            color=SIGNAL,
        ).to_edge(UP, buff=0.25)
        time_axes = Axes(
            x_range=[-4.5, 4.5, 1.5],
            y_range=[0, 1.1, 0.5],
            x_length=4.8,
            y_length=2.4,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-2.8, 0.55, 0])
        frequency_axes = Axes(
            x_range=[-4.5, 4.5, 1.5],
            y_range=[0, 2.2, 0.5],
            x_length=4.8,
            y_length=2.4,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([2.8, 0.55, 0])
        time_curve = _curve(time_axes, time, signal, THERMAL, 2.6)
        frequency_curve = _curve(frequency_axes, omega, spectrum, GEM_COLOR, 2.6)
        labels = VGroup(
            MathTex(r"x(t)=e^{-t^2/(2\sigma^2)}", color=THERMAL).scale(0.52).move_to([-2.8, 2.0, 0]),
            MathTex(r"X(\omega)=\sigma\sqrt{2\pi}e^{-\sigma^2\omega^2/2}", color=GEM_COLOR).scale(0.47).move_to([2.8, 2.0, 0]),
        )
        pl = MathTex(
            rf"\|x\|_2^2={time_energy:.3f}"
            rf"\quad=\quad\frac{{1}}{{2\pi}}\|X\|_2^2"
            rf"={normalized_frequency_energy:.3f}",
            color=SIGNAL,
        ).scale(0.62).move_to([0.0, -1.45, 0])
        distribution = MathTex(
            r"\mathcal F\{e^{i\omega_0t}\}=2\pi\delta(\omega-\omega_0)",
            color=THERMAL,
        ).scale(0.62).move_to([0.0, -2.45, 0])
        note = Text(
            "La transformada unitaria (1/√(2π))F conserva la norma en L²(R).",
            font_size=14,
            color=AXIS,
        ).to_edge(DOWN, buff=0.15)
        self.add(title, time_axes, frequency_axes, time_curve, frequency_curve, labels)
        self.play(FadeIn(pl), FadeIn(distribution), FadeIn(note), run_time=0.9)
        self.wait(0.6)


class M33FourierOperationalProperties(MovingCameraScene):
    """M3.3 — shift, scaling, derivative and integration properties."""

    def construct(self) -> None:
        self.camera.background_color = BG
        title = Text(
            "M3.3  |  PROPIEDADES OPERACIONALES DE FOURIER",
            font_size=24,
            color=SIGNAL,
        ).to_edge(UP, buff=0.25)
        panels = VGroup()
        formulas = [
            (r"x(t-t_0)\leftrightarrow e^{-i\omega t_0}X(\omega)", THERMAL),
            (r"x(at)\leftrightarrow\frac1{|a|}X(\omega/a)", GEM_COLOR),
            (r"x'(t)\leftrightarrow i\omega X(\omega)", MODE_COLORS[2]),
            (r"\int_{-\infty}^{t}x(\tau)d\tau\leftrightarrow"
             r"\mathrm{PV}\frac{X(\omega)}{i\omega}+\pi X(0)\delta(\omega)", WHITE),
        ]
        positions = [(-2.65, 1.1), (2.65, 1.1), (-2.65, -1.55), (2.65, -1.55)]
        for (formula, color), (x_pos, y_pos) in zip(formulas, positions, strict=True):
            panel = VGroup(
                Polygon(
                    [x_pos - 2.35, y_pos - 0.72, 0],
                    [x_pos + 2.35, y_pos - 0.72, 0],
                    [x_pos + 2.35, y_pos + 0.72, 0],
                    [x_pos - 2.35, y_pos + 0.72, 0],
                    color=GRID,
                    stroke_width=1.2,
                    fill_color=GRID,
                    fill_opacity=0.2,
                ),
                MathTex(formula, color=color).scale(0.39).move_to([x_pos, y_pos, 0]),
            )
            panels.add(panel)
        property_summary = MathTex(
            r"\mathcal F\{x(t-t_0)\}=e^{-i\omega t_0}X(\omega),\quad"
            r"\mathcal F\{x'(t)\}=i\omega X(\omega)",
            color=SIGNAL,
        ).scale(0.53).move_to([0.0, 2.15, 0])
        note = Text(
            "Las propiedades dependen de regularidad, integrabilidad y sentido distribucional.",
            font_size=13,
            color=AXIS,
        ).to_edge(DOWN, buff=0.12)
        perform_analytic_scene(
            self,
            "M3.3",
            title=title,
            visuals=(panels,),
            equations=(property_summary,),
            notes=(note,),
            focus_targets=tuple(panels),
            accent=GEM_COLOR,
        )


class M34LtiComplexEigenfunction(MovingCameraScene):
    """M3.4 — a damped ODE, its complex eigenfunction and moving input/output phasors."""

    def construct(self) -> None:
        self.camera.background_color = BG
        time = np.linspace(0.0, 8.0, 900)
        s = -0.2 + 2.0j
        eigenvalue = causal_exponential_lti_eigenvalue(np.array([s]), decay_rate=1.0)[0]
        input_signal = np.exp(s * time)
        output_signal = eigenvalue * input_signal

        omega_n = np.sqrt(4.04)
        damping_ratio = 0.2 / omega_n
        ode_position, _ = damped_oscillator_state(
            time,
            natural_frequency=omega_n,
            damping_ratio=damping_ratio,
            initial_displacement=1.0,
            initial_velocity=-0.2,
        )
        if not np.allclose(ode_position, input_signal.real, atol=2e-13):
            raise RuntimeError("The ODE solution and real complex-exponential projection disagree.")

        title = Text(
            "M3.4  |  EDO, AUTOFUNCIÓN COMPLEJA Y SISTEMAS LTI",
            font_size=22,
            color=SIGNAL,
        ).to_edge(UP, buff=0.25)
        axes = Axes(
            x_range=[0, 8, 2],
            y_range=[-1.2, 1.2, 0.5],
            x_length=7.0,
            y_length=2.8,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-1.25, 0.55, 0])
        input_curve = _curve(axes, time, input_signal.real, THERMAL, 2.4)
        output_curve = _curve(axes, time, output_signal.real, GEM_COLOR, 2.4)

        phasor_axes = Axes(
            x_range=[-1.1, 1.1, 1.0],
            y_range=[-1.1, 1.1, 1.0],
            x_length=2.35,
            y_length=2.35,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 0.8, "include_numbers": False},
        ).move_to([3.55, 0.55, 0])
        phase_time = ValueTracker(0.0)
        phase_driver = Dot(ORIGIN, radius=0.001, color=BG).set_opacity(0.0)
        phase_driver.add_updater(
            lambda _mob, dt: phase_time.set_value(
                min(8.0, phase_time.get_value() + 0.65 * dt)
            )
        )
        phasor_origin = phasor_axes.c2p(0.0, 0.0)

        def phasor_line(value: complex, color: str) -> Line:
            return Line(
                phasor_origin,
                phasor_axes.c2p(float(value.real), float(value.imag)),
                color=color,
                stroke_width=2.25,
            )

        input_phasor = always_redraw(
            lambda: phasor_line(np.exp(s * phase_time.get_value()), THERMAL)
        )
        output_phasor = always_redraw(
            lambda: phasor_line(
                eigenvalue * np.exp(s * phase_time.get_value()),
                GEM_COLOR,
            )
        )
        phasor_heading = Text(
            "FASORES MÓVILES",
            font_size=14,
            color=AXIS,
        ).move_to([3.55, 2.05, 0])
        phasor_legend = VGroup(
            MathTex(r"e^{st}", color=THERMAL).scale(0.48),
            MathTex(r"H(s)e^{st}", color=GEM_COLOR).scale(0.48),
        ).arrange(RIGHT, buff=0.30).move_to([3.55, -1.05, 0])

        impulse_response = MathTex(
            r"h(t)=e^{-t}u(t),\quad H(s)=\frac1{1+s}",
            color=SIGNAL,
        ).scale(0.66).move_to([-0.3, 2.05, 0])
        eigen_relation = MathTex(
            r"x(t)=e^{st}\quad\Longrightarrow\quad{}"
            rf"y(t)={abs(eigenvalue):.3f}e^{{-0.2t}}\cos(2t{np.angle(eigenvalue):+.3f})",
            color=GEM_COLOR,
        ).scale(0.50).move_to([-0.3, -1.55, 0])
        oscillator_equation = MathTex(
            r"\ddot{x}+0.4\dot{x}+4.04x=0,\quad x(0)=1,\quad \dot{x}(0)=-0.2",
            color=THERMAL,
        ).scale(0.48).move_to([-0.3, -2.28, 0])
        transfer = MathTex(
            rf"H(s)=\frac1{{1+s}}={eigenvalue.real:.3f}{eigenvalue.imag:+.3f}i",
            color=THERMAL,
        ).scale(0.55).move_to([-0.3, -2.92, 0])
        labels = VGroup(
            MathTex(r"\Re\{x(t)\}", color=THERMAL).scale(0.46),
            MathTex(r"\Re\{y(t)\}", color=GEM_COLOR).scale(0.46),
        ).arrange(RIGHT, buff=0.45).move_to([-0.3, -3.38, 0])
        note = Text(
            "La proyección real es la solución de la EDO; H(s) modifica módulo y fase.",
            font_size=12,
            color=AXIS,
        ).to_edge(DOWN, buff=0.08)
        perform_analytic_scene(
            self,
            "M3.4",
            title=title,
            axes=(axes, phasor_axes),
            paths=(input_curve, output_curve),
            visuals=(input_phasor, output_phasor, phase_driver),
            equations=(impulse_response, eigen_relation, oscillator_equation, transfer),
            labels=(labels, phasor_heading, phasor_legend),
            notes=(note,),
            accent=GEM_COLOR,
        )


def _nautilus_assets() -> tuple[np.ndarray, np.ndarray]:
    root = Path(__file__).resolve().parents[3]
    asset_dir = root / "assets" / "digital-twin" / "nautilus"
    encoded = (asset_dir / "nautilus_source_primary.webp.b64").read_text(
        encoding="ascii"
    ).strip()
    image = Image.open(BytesIO(base64.b64decode(encoded))).convert("RGB")
    image_array = np.asarray(image)
    contour = load_svg_polyline(asset_dir / "nautilus_outer_silhouette_v3.svg")
    return image_array, contour


def _nautilus_map_points(
    points: np.ndarray,
    *,
    center: tuple[float, float] = (-3.1, 0.0),
    width: float = 5.9,
) -> np.ndarray:
    scale = width / 1500.0
    return np.column_stack(
        [
            center[0] - width / 2.0 + points[:, 0] * scale,
            1024.0 * scale / 2.0 - points[:, 1] * scale + center[1],
            np.zeros(len(points)),
        ]
    )


def _nautilus_curve(
    points: np.ndarray,
    *,
    color: str = SIGNAL,
    width: float = 2.0,
    center: tuple[float, float] = (-3.1, 0.0),
    scale_width: float = 5.9,
) -> Any:
    scene_points = _nautilus_map_points(
        points,
        center=center,
        width=scale_width,
    )
    if len(scene_points) and not np.allclose(scene_points[0], scene_points[-1]):
        scene_points = np.vstack([scene_points, scene_points[0]])
    curve = get_vectorized_mobject_class()()
    curve.set_points_as_corners(scene_points)
    curve.set_stroke(color=color, width=width, opacity=0.95)
    return curve



class M71NautilusMaskBoundary(MovingCameraScene):
    """M7.1 — source photograph and simplified closed 2D silhouette, with epistemic boundary."""

    def construct(self) -> None:
        self.camera.background_color = BG
        source_image, contour = _nautilus_assets()
        title = Text(
            "M7.1  |  NAUTILUS: FRONTERA 2D Y LÍMITE EPISTÉMICO",
            font_size=22,
            color=SIGNAL,
        ).to_edge(UP, buff=0.23)
        photo = ImageMobject(source_image).set_width(5.9).move_to([-3.1, 0.0, 0])
        photo.set_opacity(0.40)
        silhouette = _nautilus_curve(contour, color=GEM_COLOR, width=1.7)
        labels = VGroup(
            MathTex(r"W\times H=1500\times1024\ \mathrm{px}", color=SIGNAL).scale(0.55),
            MathTex(r"A=492381\ \mathrm{px}^2", color=THERMAL).scale(0.55),
            MathTex(r"M_{orig}=5985\ \mathrm{vertices}", color=GEM_COLOR).scale(0.55),
            MathTex(r"L=7028.40\ \mathrm{px}", color=SIGNAL).scale(0.55),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.24).move_to([3.0, 1.35, 0])
        epistemic = VGroup(
            Text("OBJETO MATEMÁTICO:", font_size=14, color=AXIS),
            MathTex(r"\Gamma\subset\mathbb R^2", color=GEM_COLOR).scale(0.72),
            Text("Una proyección lateral no reconstruye", font_size=13, color=AXIS),
            Text("el volumen ni los septos internos.", font_size=13, color=AXIS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([3.0, -1.1, 0])
        asset_note = Text(
            "El overlay es un SVG simplificado de la silueta; las métricas corresponden a la máscara original V4.4.",
            font_size=12,
            color=THERMAL,
        ).to_edge(DOWN, buff=0.12)
        perform_analytic_scene(
            self, "M7.1", title=title, paths=(silhouette,),
            visuals=(photo,), equations=(labels, epistemic),
            notes=(asset_note,), accent=GEM_COLOR,
        )


class M72NautilusCentroidsArcLength(MovingCameraScene):
    """M7.2 — distinguish arc-length and area centroids; use uniform contour sampling."""

    def construct(self) -> None:
        self.camera.background_color = BG
        _, contour = _nautilus_assets()
        _sampled = resample_closed_contour_arclength(contour, 4096)
        title = Text(
            "M7.2  |  CENTROIDES, INERCIA Y LONGITUD DE ARCO",
            font_size=23,
            color=SIGNAL,
        ).to_edge(UP, buff=0.24)
        silhouette = _nautilus_curve(contour, color=AXIS, width=1.5)
        arc_centroid = np.array([563.20, 622.04])
        area_centroid = np.array([801.73, 563.15])
        arc_point = _nautilus_map_points(arc_centroid[None, :])[0]
        area_point = _nautilus_map_points(area_centroid[None, :])[0]
        arc_marker = Dot(arc_point, radius=0.075, color=THERMAL)
        area_marker = Dot(area_point, radius=0.075, color=GEM_COLOR)
        displacement = Arrow(arc_point, area_point, buff=0.08, color=WHITE, stroke_width=1.8)
        ray_fan = VGroup()
        indices = np.linspace(0, len(contour) - 1, 24, dtype=int)
        for index in indices:
            endpoint = _nautilus_map_points(contour[index:index + 1])[0]
            ray_fan.add(
                DashedLine(
                    arc_point,
                    endpoint,
                    color=THERMAL,
                    dash_length=0.055,
                    stroke_width=0.6,
                ).set_opacity(0.30)
            )
        right_text = VGroup(
            MathTex(r"c_0=(563.20,622.04)\ \mathrm{px}", color=THERMAL).scale(0.48),
            MathTex(r"\bar z_A=(801.73,563.15)\ \mathrm{px}", color=GEM_COLOR).scale(0.48),
            MathTex(r"\Delta=245.70\ \mathrm{px}", color=WHITE).scale(0.5),
            MathTex(r"\Delta\theta=10.79^\circ", color=WHITE).scale(0.5),
            MathTex(r"\mathrm{ray\ casting:}\ 18.44\%\ /\ 14.00\%", color=THERMAL).scale(0.43),
            MathTex(r"N=4096,\quad\Delta s=1.716\ \mathrm{px}", color=GEM_COLOR).scale(0.48),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.20).move_to([3.15, 0.45, 0])
        marker_legend = VGroup(
            MathTex(r"c_0:\ \mathrm{centroide\ de\ arco}", color=THERMAL).scale(0.42),
            MathTex(r"\bar z_A:\ \mathrm{centroide\ de\ area}", color=GEM_COLOR).scale(0.42),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([3.15, -2.0, 0])
        note = Text(
            "Métricas transcritas de la máscara original; el contorno visible es su SVG simplificado.",
            font_size=12,
            color=AXIS,
        ).to_edge(DOWN, buff=0.12)
        self.add(title, silhouette, ray_fan, displacement, arc_marker, area_marker)
        self.play(FadeIn(right_text), FadeIn(marker_legend), FadeIn(note), run_time=0.8)
        self.wait(0.6)


class M73NautilusFrenetCurvature(MovingCameraScene):
    """M7.3 — local Frenet frame and curvature regularization on the simplified contour."""

    def construct(self) -> None:
        self.camera.background_color = BG
        _, contour = _nautilus_assets()
        sampled = resample_closed_contour_arclength(contour, 2048)
        smooth = circular_gaussian_smooth(sampled, sigma_samples=2.0)
        curvature_raw = signed_contour_curvature(sampled)
        curvature_smooth = signed_contour_curvature(smooth)
        index = int(np.argmax(np.abs(curvature_smooth)))
        point = smooth[index]
        previous = smooth[(index - 1) % len(smooth)]
        following = smooth[(index + 1) % len(smooth)]
        tangent = following - previous
        tangent /= np.linalg.norm(tangent)
        normal = np.array([-tangent[1], tangent[0]])
        kappa = float(curvature_smooth[index])
        if abs(kappa) < 1e-6:
            index = int(np.argmax(np.abs(curvature_smooth)))
            point = smooth[index]
            kappa = float(curvature_smooth[index])
        center_point = point + normal / kappa
        scale = 5.9 / 1500.0
        local_point = _nautilus_map_points(point[None, :])[0]
        tangent_end = local_point + np.array([tangent[0], -tangent[1], 0.0]) * 0.65
        normal_end = local_point + np.array([normal[0], -normal[1], 0.0]) * 0.65
        circle_center = _nautilus_map_points(center_point[None, :])[0]
        radius = float(np.linalg.norm(center_point - point) * scale)
        title = Text(
            "M7.3  |  FRENET, CURVATURA Y CÍRCULO OSCULADOR",
            font_size=22,
            color=SIGNAL,
        ).to_edge(UP, buff=0.22)
        base_curve = _nautilus_curve(smooth, color=AXIS, width=1.3)
        local_dot = Dot(local_point, radius=0.075, color=WHITE)
        tangent_arrow = Arrow(local_point, tangent_end, buff=0, color=GEM_COLOR, stroke_width=2.5)
        normal_arrow = Arrow(local_point, normal_end, buff=0, color=THERMAL, stroke_width=2.5)
        osculating = Circle(
            radius=max(0.05, min(radius, 1.65)),
            color=MODE_COLORS[2],
            stroke_width=1.3,
        ).move_to(circle_center)
        p95_raw = float(np.percentile(np.abs(curvature_raw), 95))
        p95_smooth = float(np.percentile(np.abs(curvature_smooth), 95))
        formulas = VGroup(
            MathTex(r"T(s)=\frac{z'(s)}{|z'(s)|}", color=GEM_COLOR).scale(0.62),
            MathTex(r"\kappa(s)=\frac{\Im(\overline{z'}z'')}{|z'|^3}", color=THERMAL).scale(0.60),
            MathTex(r"\rho=\frac1{|\kappa|}", color=MODE_COLORS[2]).scale(0.60),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.24).move_to([3.05, 1.15, 0])
        metrics = VGroup(
            MathTex(rf"P95(|\kappa|)_{{SVG}}={p95_raw:.4f}\ \mathrm{{px}}^{{-1}}", color=AXIS).scale(0.42),
            MathTex(rf"P95(|\kappa|)_{{suav}}={p95_smooth:.4f}\ \mathrm{{px}}^{{-1}}", color=GEM_COLOR).scale(0.42),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.16).move_to([3.05, -1.0, 0])
        note = Text(
            "S1 · curvatura calculada sobre el SVG simplificado; no sustituye la máscara original.",
            font_size=12,
            color=THERMAL,
        ).to_edge(DOWN, buff=0.12)
        self.add(title, base_curve, osculating, local_dot, tangent_arrow, normal_arrow)
        self.play(FadeIn(formulas), FadeIn(metrics), FadeIn(note), run_time=0.8)
        self.wait(0.6)


class M74NautilusBilateralFourierReconstruction(MovingCameraScene):
    """M7.4 — bilateral FFT reconstruction of the simplified Nautilus SVG contour."""

    def construct(self) -> None:
        self.camera.background_color = BG
        _, contour = _nautilus_assets()
        sampled = resample_closed_contour_arclength(contour, 4096)
        coefficients = complex_contour_fourier_coefficients(sampled)
        parameter = np.arange(len(sampled), dtype=np.float64) / len(sampled)
        target = sampled[:, 0] + 1j * sampled[:, 1]
        title = Text(
            "M7.4  |  FFT BILATERAL Y RECONSTRUCCIÓN EN ℂ",
            font_size=23,
            color=SIGNAL,
        ).to_edge(UP, buff=0.24)
        target_curve = _nautilus_curve(sampled, color=AXIS, width=1.0)
        orders = (1, 8, 32, 128, 256)
        errors = []
        for order in orders:
            selected = {
                harmonic: value
                for harmonic, value in coefficients.items()
                if abs(harmonic) <= order
            }
            reconstruction = complex_fourier_partial_sum(
                selected,
                parameter,
                2.0 * np.pi,
            )
            rmse = float(np.sqrt(np.mean(np.abs(reconstruction - target) ** 2)))
            errors.append(rmse)
        current_order = ValueTracker(1.0)

        def reconstructed_curve() -> Any:
            order = int(current_order.get_value())
            selected = {
                harmonic: value
                for harmonic, value in coefficients.items()
                if abs(harmonic) <= order
            }
            values = complex_fourier_partial_sum(
                selected,
                parameter,
                2.0 * np.pi,
            )
            return _nautilus_curve(
                np.column_stack([values.real, values.imag]),
                color=GEM_COLOR,
                width=2.2,
            )

        recon = always_redraw(reconstructed_curve)
        progress = always_redraw(
            lambda: MathTex(
                rf"K={int(current_order.get_value())}",
                color=GEM_COLOR,
            ).scale(0.62).move_to([3.0, 1.6, 0])
        )
        source_measurements = VGroup(
            MathTex(r"|c_{+1}|=379.63\ \mathrm{px}", color=THERMAL).scale(0.45),
            MathTex(r"|c_{-1}|=132.81\ \mathrm{px}", color=GEM_COLOR).scale(0.45),
            MathTex(r"a_1=512.44,\quad b_1=246.82\ \mathrm{px}", color=WHITE).scale(0.43),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to([3.0, 0.5, 0])
        preview_error = VGroup(
            *[
                MathTex(
                    rf"K={order}:\quad\mathrm{{RMSE}}_{{SVG}}={error:.2f}",
                    color=AXIS,
                ).scale(0.40)
                for order, error in zip(orders, errors, strict=True)
            ]
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([3.0, -1.4, 0])
        note = Text(
            "RMSE calculado en el SVG simplificado; cifras c±1 y semiejes: máscara original V4.4.",
            font_size=11,
            color=THERMAL,
        ).to_edge(DOWN, buff=0.12)
        self.add(title, target_curve, recon, progress, source_measurements, preview_error, note)
        for order in orders[1:]:
            self.play(current_order.animate.set_value(float(order)), run_time=1.5, rate_func=linear)
        self.wait(0.6)


class M51DiracCombSpectralReplication(MovingCameraScene):
    """M5.1 — sampling by a Dirac comb creates periodic spectral replicas."""

    def construct(self) -> None:
        self.camera.background_color = BG
        sample_period = 1.0
        omega_s = 2.0 * np.pi / sample_period
        time = np.linspace(-4.5, 4.5, 900)
        omega = np.linspace(-13.0, 13.0, 1600)
        sigma = 0.35
        pulse = np.exp(-0.5 * (time / sigma) ** 2)
        original_spectrum = gaussian_fourier_transform(omega, sigma)
        sampled_spectrum = sampled_spectrum_replicas(
            omega,
            omega_s,
            replicas=2,
            sigma=sigma,
        )

        title = Text(
            "M5.1  |  PEINE DE DIRAC Y REPLICACIÓN ESPECTRAL",
            font_size=23,
            color=SIGNAL,
        ).to_edge(UP, buff=0.24)
        time_axes = Axes(
            x_range=[-4.5, 4.5, 1.5],
            y_range=[0, 1.2, 0.5],
            x_length=4.7,
            y_length=2.65,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-2.8, 0.25, 0])
        spectrum_axes = Axes(
            x_range=[-13, 13, 6.28],
            y_range=[0, 3.0, 0.5],
            x_length=5.4,
            y_length=2.65,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([3.0, 0.25, 0])
        pulse_curve = _curve(time_axes, time, pulse, THERMAL, 2.4)
        time_stems = VGroup()
        for n in range(-4, 5):
            location = n * sample_period
            time_stems.add(
                Line(
                    time_axes.c2p(location, 0.0),
                    time_axes.c2p(location, 0.92),
                    color=GEM_COLOR,
                    stroke_width=2.0,
                )
            )
            time_stems.add(
                Dot(time_axes.c2p(location, 0.92), radius=0.045, color=WHITE)
            )
        original_curve = _curve(
            spectrum_axes,
            omega,
            original_spectrum,
            AXIS,
            1.6,
        )
        sampled_curve = _curve(
            spectrum_axes,
            omega,
            sampled_spectrum,
            GEM_COLOR,
            2.5,
        )
        replicas = VGroup()
        for integer in range(-2, 3):
            location = integer * omega_s
            if -13.0 <= location <= 13.0:
                replicas.add(
                    DashedLine(
                        spectrum_axes.c2p(location, 0.0),
                        spectrum_axes.c2p(location, 2.8),
                        color=THERMAL,
                        dash_length=0.07,
                        stroke_width=0.8,
                    )
                )
        comb_formula = MathTex(
            r"s(t)=\sum_{n\in\mathbb Z}\delta(t-nT_s)",
            color=GEM_COLOR,
        ).scale(0.52).move_to([-2.8, 1.95, 0])
        spectrum_formula = MathTex(
            r"X_s(\omega)=\frac1{T_s}"
            r"\sum_{k\in\mathbb Z}X(\omega-k\omega_s)",
            color=SIGNAL,
        ).scale(0.5).move_to([3.0, 1.95, 0])
        sampling_label = MathTex(
            r"T_s=1,\quad\omega_s=2\pi",
            color=THERMAL,
        ).scale(0.52).move_to([0.0, -2.0, 0])
        note = Text(
            "Las réplicas están separadas por ωs; la superposición produce aliasing.",
            font_size=14,
            color=AXIS,
        ).to_edge(DOWN, buff=0.12)
        self.add(
            title,
            time_axes,
            spectrum_axes,
            pulse_curve,
            original_curve,
            time_stems,
            replicas,
            comb_formula,
            spectrum_formula,
        )
        self.play(Create(sampled_curve), FadeIn(sampling_label), FadeIn(note), run_time=1.2)
        self.wait(0.6)


class M65OverlapAddStft(MovingCameraScene):
    """M6.5 — linear convolution by blocks and short-time spectral analysis."""

    def construct(self) -> None:
        self.camera.background_color = BG
        signal = np.array(
            [0.0, 0.4, 1.0, 0.4, -0.2, -0.8, -0.2, 0.5, 1.0, 0.2, -0.4, -0.7, 0.0, 0.4, 0.8, 0.1],
            dtype=np.float64,
        )
        impulse = np.array([0.2, 0.5, 0.2, -0.1, 0.05], dtype=np.float64)
        block_length = 8
        n_fft = 12
        direct = np.convolve(signal, impulse)
        blocked = overlap_add_convolution(signal, impulse, block_length)
        window = np.hanning(8)
        stft = short_time_fourier_transform(
            signal,
            window,
            hop_length=4,
            n_fft=16,
        )
        magnitude = np.abs(stft)
        title = Text(
            "M6.5  |  CONVOLUCIÓN POR BLOQUES Y STFT",
            font_size=23,
            color=SIGNAL,
        ).to_edge(UP, buff=0.25)
        direct_axes = Axes(
            x_range=[0, len(direct) - 1, 4],
            y_range=[-1.2, 1.5, 0.5],
            x_length=5.3,
            y_length=1.8,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-2.8, 1.2, 0])
        block_axes = Axes(
            x_range=[0, len(blocked) - 1, 4],
            y_range=[-1.2, 1.5, 0.5],
            x_length=5.3,
            y_length=1.8,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([2.8, 1.2, 0])
        direct_curve = _curve(
            direct_axes,
            np.arange(len(direct), dtype=float),
            direct,
            THERMAL,
            2.2,
        )
        block_curve = _curve(
            block_axes,
            np.arange(len(blocked), dtype=float),
            blocked,
            GEM_COLOR,
            2.2,
        )
        direct_label = Text("CONVOLUCIÓN LINEAL DIRECTA", font_size=14, color=THERMAL).move_to([-2.8, 2.35, 0])
        block_label = Text("OVERLAP-ADD", font_size=14, color=GEM_COLOR).move_to([2.8, 2.35, 0])
        stft_origin = np.array([-3.8, -1.5, 0.0])
        stft_cells = VGroup()
        max_magnitude = float(np.max(magnitude))
        for row in range(magnitude.shape[0]):
            for column in range(magnitude.shape[1]):
                level = float(magnitude[row, column] / max_magnitude)
                cell = Polygon(
                    stft_origin + np.array([column * 0.23, row * 0.25, 0.0]),
                    stft_origin + np.array([(column + 1) * 0.23, row * 0.25, 0.0]),
                    stft_origin + np.array([(column + 1) * 0.23, (row + 1) * 0.25, 0.0]),
                    stft_origin + np.array([column * 0.23, (row + 1) * 0.25, 0.0]),
                    stroke_width=0.2,
                    stroke_color=BG,
                    fill_color=GEM_COLOR,
                    fill_opacity=0.08 + 0.9 * level,
                )
                stft_cells.add(cell)
        stft_label = Text("STFT / ESPECTROGRAMA", font_size=14, color=SIGNAL).move_to([2.5, -1.7, 0])
        formulas = VGroup(
            MathTex(r"N_{FFT}\geq L+M-1", color=THERMAL).scale(0.56),
            MathTex(r"X[m,k]=\sum_{n=0}^{L-1}x[n+mR]w[n]e^{-i2\pi kn/N}", color=SIGNAL).scale(0.43),
        ).arrange(DOWN, buff=0.18).move_to([2.6, -2.45, 0])
        note = Text(
            f"L={len(window)}, R=4, NFFT=16 · OLA block length={block_length} · NFFT={n_fft} ≥ L+M−1",
            font_size=12,
            color=AXIS,
        ).to_edge(DOWN, buff=0.12)
        self.add(title, direct_axes, block_axes, direct_curve, block_curve, direct_label, block_label)
        self.play(*[FadeIn(cell) for cell in stft_cells], run_time=0.8)
        self.play(FadeIn(stft_label), FadeIn(formulas), FadeIn(note), run_time=0.8)
        self.wait(0.6)


class M81SPlaneToZPlane(MovingCameraScene):
    """M8.1 — conformal exponential and bilinear maps from the stable s half-plane."""

    def construct(self) -> None:
        self.camera.background_color = BG
        sample_period = 0.2
        sigma_values = np.linspace(-8.0, 0.0, 9)
        omega_values = np.linspace(-np.pi / sample_period, np.pi / sample_period, 700)
        title = Text(
            "M8.1  |  DEL SEMIPLANO s AL PLANO Z",
            font_size=24,
            color=SIGNAL,
        ).to_edge(UP, buff=0.25)
        s_axes = Axes(
            x_range=[-8.0, 0.5, 2.0],
            y_range=[-16.0, 16.0, 8.0],
            x_length=4.3,
            y_length=4.9,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-4.1, -0.05, 0])
        z_axes = Axes(
            x_range=[-1.4, 1.4, 0.5],
            y_range=[-1.4, 1.4, 0.5],
            x_length=4.8,
            y_length=4.8,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([3.0, -0.05, 0])
        s_boundary = Line(
            s_axes.c2p(0.0, -np.pi / sample_period),
            s_axes.c2p(0.0, np.pi / sample_period),
            color=THERMAL,
            stroke_width=2.1,
        )
        unit_circle = Circle(radius=1.68, color=THERMAL, stroke_width=1.8).move_to([3.0, -0.05, 0])
        grid_s = VGroup()
        grid_z_exp = VGroup()
        grid_z_bilinear = VGroup()
        for sigma in sigma_values[:-1]:
            s_values = sigma + 1j * omega_values
            z_exp = exponential_s_to_z(s_values, sample_period)
            z_bilinear = bilinear_s_to_z(s_values, sample_period)
            s_points = np.column_stack([np.full_like(omega_values, sigma), omega_values])
            grid_s.add(
                _curve(
                    s_axes,
                    s_points[:, 0],
                    s_points[:, 1],
                    GRID,
                    0.7,
                )
            )
            grid_z_exp.add(
                _curve(
                    z_axes,
                    z_exp.real,
                    z_exp.imag,
                    GEM_COLOR,
                    1.0,
                )
            )
            grid_z_bilinear.add(
                _curve(
                    z_axes,
                    z_bilinear.real,
                    z_bilinear.imag,
                    MODE_COLORS[2],
                    0.9,
                )
            )
        for omega_value in np.linspace(-np.pi / sample_period, np.pi / sample_period, 9):
            s_values = np.linspace(-8.0, 0.0, 500) + 1j * omega_value
            z_exp = exponential_s_to_z(s_values, sample_period)
            z_bilinear = bilinear_s_to_z(s_values, sample_period)
            grid_s.add(
                _curve(
                    s_axes,
                    s_values.real,
                    s_values.imag,
                    GRID,
                    0.7,
                )
            )
            grid_z_exp.add(
                _curve(
                    z_axes,
                    z_exp.real,
                    z_exp.imag,
                    GEM_COLOR,
                    1.0,
                )
            )
            grid_z_bilinear.add(
                _curve(
                    z_axes,
                    z_bilinear.real,
                    z_bilinear.imag,
                    MODE_COLORS[2],
                    0.9,
                )
            )
        stable_region = Polygon(
            s_axes.c2p(-8.0, -np.pi / sample_period),
            s_axes.c2p(0.0, -np.pi / sample_period),
            s_axes.c2p(0.0, np.pi / sample_period),
            s_axes.c2p(-8.0, np.pi / sample_period),
            stroke_width=0,
            fill_color=GEM_COLOR,
            fill_opacity=0.08,
        )
        labels = VGroup(
            Text("SEMIPLANO ESTABLE", font_size=14, color=GEM_COLOR).move_to([-4.1, 2.75, 0]),
            Text("DISCO UNITARIO", font_size=14, color=THERMAL).move_to([3.0, 2.65, 0]),
            MathTex(r"z=e^{sT_s}", color=GEM_COLOR).scale(0.6).move_to([3.0, -2.75, 0]),
            MathTex(r"s=\frac{2}{T_s}\frac{z-1}{z+1}", color=MODE_COLORS[2]).scale(0.55).move_to([3.0, -3.25, 0]),
        )
        legend = VGroup(
            MathTex(r"e^{sT_s}", color=GEM_COLOR).scale(0.45),
            MathTex(r"\mathrm{Bilineal}", color=MODE_COLORS[2]).scale(0.45),
        ).arrange(RIGHT, buff=0.35).move_to([0.0, -3.45, 0])
        note = Text(
            "Re(s)<0 → |z|<1; el eje imaginario se mapea al círculo unidad.",
            font_size=13,
            color=AXIS,
        ).to_edge(DOWN, buff=0.08)
        self.add(title, s_axes, z_axes, stable_region, s_boundary, unit_circle, grid_s)
        self.play(
            *[Create(curve) for curve in grid_z_exp],
            *[Create(curve) for curve in grid_z_bilinear],
            run_time=1.8,
        )
        self.add(labels, legend, note)
        self.wait(0.6)


class M41LaurentHolomorphy(MovingCameraScene):
    """M4.1 — a pole separates two Laurent expansions on distinct annuli."""

    def construct(self) -> None:
        self.camera.background_color = BG
        title = Text(
            "M4.1  |  HOLOMORFÍA, LAURENT Y CAUCHY–GOURSAT",
            font_size=23,
            color=SIGNAL,
        ).to_edge(UP, buff=0.24)
        axes = Axes(
            x_range=[-2.5, 2.5, 1.0],
            y_range=[-2.0, 2.0, 1.0],
            x_length=5.3,
            y_length=4.6,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-3.0, -0.1, 0])
        pole = Dot(axes.c2p(1.0, 0.0), radius=0.09, color=RED_C)
        inner = Circle(radius=0.75, color=GEM_COLOR, stroke_width=1.8).move_to(axes.c2p(0, 0))
        outer = Circle(radius=1.65, color=THERMAL, stroke_width=1.8).move_to(axes.c2p(0, 0))
        region = VGroup(
            MathTex(r"|z|<1", color=GEM_COLOR).scale(0.58),
            MathTex(r"|z|>1", color=THERMAL).scale(0.58),
        ).arrange(DOWN, buff=0.2).move_to([2.8, 1.6, 0])
        f1 = MathTex(
            r"f(z)=\frac1{z-1}",
            color=SIGNAL,
        ).scale(0.65).move_to([2.8, 0.65, 0])
        inner_series = MathTex(
            r"f(z)=-\sum_{n=0}^{\infty}z^n,\quad |z|<1",
            color=GEM_COLOR,
        ).scale(0.5).move_to([2.8, -0.2, 0])
        outer_series = MathTex(
            r"f(z)=\sum_{n=1}^{\infty}z^{-n},\quad |z|>1",
            color=THERMAL,
        ).scale(0.5).move_to([2.8, -0.9, 0])
        cauchy = MathTex(
            r"f(z_0)=\frac1{2\pi i}\oint_\Gamma\frac{f(z)}{z-z_0}\,dz",
            color=WHITE,
        ).scale(0.48).move_to([2.8, -1.75, 0])
        note = Text(
            "La expansión depende del anillo de convergencia; z = 1 es singular.",
            font_size=13,
            color=AXIS,
        ).to_edge(DOWN, buff=0.12)
        perform_analytic_scene(
            self, "M4.1", title=title, axes=(axes,),
            paths=(outer, inner), visuals=(pole,),
            equations=(region, f1, inner_series, outer_series, cauchy),
            notes=(note,), accent=THERMAL,
        )


class M42JordanLemmaContours(MovingCameraScene):
    """M4.2 — contour closure changes half-plane with the sign of time."""

    def construct(self) -> None:
        self.camera.background_color = BG
        title = Text(
            "M4.2  |  LEMA DE JORDAN Y VALOR PRINCIPAL",
            font_size=24,
            color=SIGNAL,
        ).to_edge(UP, buff=0.25)
        axes = Axes(
            x_range=[-3.0, 3.0, 1.0],
            y_range=[-2.6, 2.6, 1.0],
            x_length=9.6,
            y_length=4.8,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.1, "include_numbers": False},
        ).move_to([0.0, -0.1, 0])
        theta = np.linspace(0.0, np.pi, 300)
        upper_x = 2.0 * np.cos(theta)
        upper_y = 2.0 * np.sin(theta)
        lower_x = 2.0 * np.cos(theta)
        lower_y = -2.0 * np.sin(theta)
        upper_arc = _curve(axes, upper_x, upper_y, GEM_COLOR, 2.5)
        lower_arc = _curve(axes, lower_x, lower_y, THERMAL, 2.5)
        upper_pole = Dot(axes.c2p(0.0, 1.0), radius=0.075, color=GEM_COLOR)
        lower_pole = Dot(axes.c2p(0.0, -1.0), radius=0.075, color=THERMAL)
        upper_label = MathTex(r"t<0:\ \mathrm{semiplano\ superior}", color=GEM_COLOR).scale(0.5).move_to([2.7, 1.7, 0])
        lower_label = MathTex(r"t>0:\ \mathrm{semiplano\ inferior}", color=THERMAL).scale(0.5).move_to([2.7, -1.7, 0])
        exponent = MathTex(
            r"e^{-i\omega t}:\quad e^{-i(-iR)t}=e^{-Rt},\quad t>0",
            color=SIGNAL,
        ).scale(0.47).move_to([0.0, 2.2, 0])
        pv = MathTex(
            r"\mathrm{PV}\int_{-\infty}^{\infty}\frac{e^{-i\omega t}}{\omega-\omega_0}\,d\omega",
            color=WHITE,
        ).scale(0.52).move_to([0.0, -2.55, 0])
        note = Text(
            "La contribución del arco desaparece bajo las hipótesis del lema de Jordan.",
            font_size=13,
            color=AXIS,
        ).to_edge(DOWN, buff=0.12)
        self.add(title, axes, upper_arc, lower_arc, upper_pole, lower_pole)
        self.play(FadeIn(upper_label), FadeIn(lower_label), FadeIn(exponent), FadeIn(pv), FadeIn(note), run_time=1.0)
        self.wait(0.6)


class M91NavalMicrogridAdaptiveSpectrum(MovingCameraScene):
    """M9.1 — frequency drift challenges fixed windows and motivates eigenvalue-adapted ST-FFT."""

    def construct(self) -> None:
        self.camera.background_color = BG
        time = np.linspace(0.0, 1.0, 500)
        frequency_drift = 60.0 + 4.0 * time
        title = Text(
            "M9.1  |  MICRO-RED NAVAL: DERIVA 60 → 64 Hz",
            font_size=23,
            color=SIGNAL,
        ).to_edge(UP, buff=0.24)
        axes = Axes(
            x_range=[0, 1, 0.2],
            y_range=[59, 65, 1],
            x_length=7.2,
            y_length=3.7,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.1, "include_numbers": False},
        ).move_to([-1.9, 0.0, 0])
        drift = _curve(axes, time, frequency_drift, THERMAL, 3.0)
        window_grid = VGroup()
        for center in np.arange(0.1, 1.0, 0.1):
            window_grid.add(
                DashedLine(
                    axes.c2p(center, 59),
                    axes.c2p(center, 65),
                    color=GRID,
                    dash_length=0.06,
                    stroke_width=0.7,
                )
            )
        metrics = VGroup(
            MathTex(r"f_s=5\,\mathrm{kHz}", color=SIGNAL).scale(0.56),
            MathTex(r"T_W=0.02\,\mathrm{s}", color=THERMAL).scale(0.56),
            MathTex(r"\Delta f=1/T_W=50\,\mathrm{Hz}", color=WHITE).scale(0.52),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to([3.3, 1.2, 0])
        contrast = VGroup(
            Text("Matrix Pencil", font_size=17, color=RED_C),
            Text("degrada a fs bajo", font_size=13, color=AXIS),
            Text("S-TPAS / L-TPAS", font_size=17, color=GEM_COLOR),
            Text("ST-FFT adaptada por autovalores", font_size=12, color=AXIS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.1).move_to([3.3, -1.0, 0])
        note = Text(
            "Deriva y frecuencia de muestreo: datos fuente; curva lineal: esquema temporal S1.",
            font_size=12,
            color=AXIS,
        ).to_edge(DOWN, buff=0.12)
        perform_analytic_scene(
            self, "M9.1", title=title, axes=(axes,),
            paths=(drift,), visuals=(window_grid,),
            equations=(metrics, contrast), notes=(note,), accent=THERMAL,
        )


class M92MseSincLeakageCorrection(MovingCameraScene):
    """M9.2 — five MSE spectral peaks and analytical correction of a rectangular-window sinc kernel."""

    def construct(self) -> None:
        self.camera.background_color = BG
        offsets = np.linspace(-5000.0, 5000.0, 1000)
        response = rectangular_window_sinc_response(offsets, 100.0 / 500000.0)
        title = Text(
            "M9.2  |  POLARIMETRÍA MSE · CORRECCIÓN SINC",
            font_size=23,
            color=SIGNAL,
        ).to_edge(UP, buff=0.24)
        axes = Axes(
            x_range=[-5000, 5000, 2500],
            y_range=[-0.3, 1.1, 0.5],
            x_length=7.0,
            y_length=3.2,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-2.0, 0.1, 0])
        sinc_curve = _curve(axes, offsets, response, GEM_COLOR, 2.5)
        peak_labels = VGroup()
        for idx in range(5):
            x0 = -4.0 + idx * 2.0
            peak_labels.add(
                MathTex(rf"f_{{{idx+1}}}", color=THERMAL).scale(0.48).move_to([x0, 0.8, 0])
            )
        params = VGroup(
            MathTex(r"f_s=500\,\mathrm{kHz},\quad M=100", color=SIGNAL).scale(0.55),
            MathTex(r"f_r=f_s/M=5\,\mathrm{kHz}", color=THERMAL).scale(0.55),
            MathTex(r"f_{\mathrm{lock-in}}=500\,\mathrm{Hz}", color=AXIS).scale(0.50),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to([3.1, 1.0, 0])
        gamma = MathTex(
            r"\gamma=\frac12\arctan\left(\frac{A_{2f_1}}{A_{2f_2}}\right)-\frac\pi8",
            color=WHITE,
        ).scale(0.52).move_to([3.1, -0.45, 0])
        note = Text(
            "Cinco picos: esquema de identificación; posiciones exactas no especificadas en el guion.",
            font_size=11,
            color=AXIS,
        ).to_edge(DOWN, buff=0.12)
        perform_analytic_scene(
            self, "M9.2", title=title, axes=(axes,),
            paths=(sinc_curve,), equations=(params, gamma),
            labels=(peak_labels,), notes=(note,), accent=GEM_COLOR,
        )


class M93QuaternionStokesBearingDiagnosis(MovingCameraScene):
    """M9.3 — Concordia vector, QFT cross-spectrum and Stokes-like fault modulation."""

    def construct(self) -> None:
        self.camera.background_color = BG
        time = np.linspace(0.0, 0.4, 1600)
        carrier = 50.0
        modulation = 3.45
        u = np.cos(2.0 * np.pi * carrier * time) * (1.0 + 0.10 * np.cos(2.0 * np.pi * modulation * time))
        v = np.sin(2.0 * np.pi * carrier * time) * (1.0 - 0.08 * np.cos(2.0 * np.pi * modulation * time))
        title = Text(
            "M9.3  |  QFT Y PARÁMETROS DE STOKES",
            font_size=24,
            color=SIGNAL,
        ).to_edge(UP, buff=0.25)
        axes = Axes(
            x_range=[-1.3, 1.3, 0.5],
            y_range=[-1.3, 1.3, 0.5],
            x_length=4.7,
            y_length=4.3,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-3.2, -0.05, 0])
        orbit = _curve(axes, u, v, GEM_COLOR, 2.3)
        orbit_center = Dot(axes.c2p(0.0, 0.0), radius=0.06, color=WHITE)
        p_uu = np.array([1.2, 1.0, 0.8])
        p_vv = np.array([0.8, 1.0, 1.2])
        p_uv = np.array([0.2 + 0.3j, 0.1 + 0.5j, -0.1 + 0.4j])
        s0, s1, s2, s3 = stokes_spectral_parameters(p_uu, p_vv, p_uv)
        stokes = VGroup(
            MathTex(r"S_0=P_{uu}+P_{vv}", color=SIGNAL).scale(0.55),
            MathTex(r"S_1=P_{uu}-P_{vv}", color=THERMAL).scale(0.55),
            MathTex(r"S_2=2\Re(P_{uv})", color=GEM_COLOR).scale(0.55),
            MathTex(r"S_3=2\Im(P_{uv})", color=MODE_COLORS[2]).scale(0.55),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to([2.7, 1.1, 0])
        values = MathTex(
            rf"S_0={s0[1]:.1f},\quad{{}}S_1={s1[1]:.1f},\quad{{}}"
            rf"S_2={s2[1]:.1f},\quad{{}}S_3={s3[1]:.1f}",
            color=WHITE,
        ).scale(0.45).move_to([2.7, -0.65, 0])
        meta = VGroup(
            MathTex(r"f_0=50\,\mathrm{Hz},\quad f_s=4\,\mathrm{kHz}", color=SIGNAL).scale(0.50),
            MathTex(r"f_0+3.45=53.45\,\mathrm{Hz}", color=THERMAL).scale(0.55),
            MathTex(r"T=60\,\mathrm{s},\quad \mathrm{accuracy}=94.2\%", color=GEM_COLOR).scale(0.48),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to([2.7, -1.65, 0])
        note = Text(
            "Orbitas y espectro cruzado: ejemplo sintético S1; cifras operativas: fuente.",
            font_size=12,
            color=AXIS,
        ).to_edge(DOWN, buff=0.12)
        perform_analytic_scene(
            self, "M9.3", title=title, axes=(axes,),
            paths=(orbit,), visuals=(orbit_center,),
            equations=(stokes, values, meta), notes=(note,), accent=GEM_COLOR,
        )


class M94FbgGeneratorSubbandMonitoring(MovingCameraScene):
    """M9.4 — optical FBG sensing and the two source-reported spectral sub-bands."""

    def construct(self) -> None:
        self.camera.background_color = BG
        title = Text(
            "M9.4  |  GENERADOR 370 MVA · SENSORES FBG",
            font_size=23,
            color=SIGNAL,
        ).to_edge(UP, buff=0.24)
        body = Polygon(
            [-4.6, -1.1, 0],
            [-1.3, -1.1, 0],
            [-1.3, 1.1, 0],
            [-4.6, 1.1, 0],
            color=GRID,
            fill_color=GRID,
            fill_opacity=0.25,
            stroke_width=1.6,
        )
        fbg_lines = VGroup(
            *[
                Line(
                    [-4.2 + k * 0.45, -0.85, 0],
                    [-4.2 + k * 0.45, 0.85, 0],
                    color=GEM_COLOR,
                    stroke_width=2.1,
                )
                for k in range(7)
            ]
        )
        labels = VGroup(
            Text("ESTATOR", font_size=15, color=AXIS).move_to([-3.0, 1.45, 0]),
            Text("FBG", font_size=14, color=GEM_COLOR).move_to([-3.0, -1.5, 0]),
            Text("370 MVA", font_size=20, color=THERMAL).move_to([-3.0, 0.0, 0]),
        )
        band_axes = Axes(
            x_range=[0, 500, 100],
            y_range=[0, 1.0, 0.25],
            x_length=5.7,
            y_length=2.5,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([2.3, 0.4, 0])
        broad_band = Line(band_axes.c2p(2, 0.8), band_axes.c2p(500, 0.8), color=THERMAL, stroke_width=7.0)
        narrow_band = Line(band_axes.c2p(2, 0.35), band_axes.c2p(21, 0.35), color=GEM_COLOR, stroke_width=7.0)
        mains = DashedLine(
            band_axes.c2p(60, 0.0),
            band_axes.c2p(60, 1.0),
            color=WHITE,
            dash_length=0.06,
            stroke_width=1.2,
        )
        subband_labels = VGroup(
            MathTex(r"50\,\mathrm{Hz}:\ 2-500\,\mathrm{Hz}", color=THERMAL).scale(0.55),
            MathTex(r"2\,\mathrm{Hz}:\ 2-21\,\mathrm{Hz}", color=GEM_COLOR).scale(0.55),
            MathTex(r"f_s=1000\,\mathrm{Hz},\quad \mathrm{segmento}=1\,\mathrm{min}", color=SIGNAL).scale(0.50),
        ).arrange(DOWN, buff=0.18).move_to([1.7, -1.65, 0])
        perform_analytic_scene(
            self, "M9.4", title=title, axes=(band_axes,),
            paths=(broad_band, narrow_band), visuals=(body, fbg_lines, mains),
            equations=(labels, subband_labels), accent=THERMAL,
        )


class M95PmsmChirpIdentification(MovingCameraScene):
    """M9.5 — a 50–500 Hz chirp excites the PMSM while a continuous model is fitted."""

    def construct(self) -> None:
        self.camera.background_color = BG
        time = np.linspace(0.0, 0.8192, 1600)
        f0, f1 = 50.0, 500.0
        phase = 2.0 * np.pi * (f0 * time + 0.5 * (f1 - f0) / time[-1] * time**2)
        chirp = np.sin(phase)
        title = Text(
            "M9.5  |  IDENTIFICACIÓN FRECUENCIAL PMSM",
            font_size=23,
            color=SIGNAL,
        ).to_edge(UP, buff=0.24)
        axes = Axes(
            x_range=[0, 0.8192, 0.2],
            y_range=[-1.2, 1.2, 0.5],
            x_length=9.6,
            y_length=2.6,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([0.0, 0.65, 0])
        curve = _curve(axes, time, chirp, GEM_COLOR, 1.8)
        params = VGroup(
            MathTex(r"f_s=10\,\mathrm{kHz},\quad\Delta t=100\,\mu\mathrm{s}", color=SIGNAL).scale(0.55),
            MathTex(r"T_B=819.2\,\mathrm{ms}=8192/f_s", color=THERMAL).scale(0.55),
            MathTex(r"f_{\mathrm{chirp}}=50-500\,\mathrm{Hz}", color=GEM_COLOR).scale(0.55),
        ).arrange(RIGHT, buff=0.45).move_to([0.0, -1.35, 0])
        objective = MathTex(
            r"\min_\theta\sum_k\left|20\log_{10}|H_m|"
            r"-20\log_{10}|H(i\omega_k;\theta)|\right|^2",
            color=SIGNAL,
        ).scale(0.58).move_to([0.0, -2.25, 0])
        note = Text(
            "Banda del chirp y filtro: datos fuente; señal dibujada: excitación ideal S1.",
            font_size=12,
            color=AXIS,
        ).to_edge(DOWN, buff=0.12)
        perform_analytic_scene(
            self, "M9.5", title=title, axes=(axes,),
            paths=(curve,), equations=(params, objective),
            notes=(note,), accent=GEM_COLOR,
        )


class M96WindSpectrumAndRfWakeFields(MovingCameraScene):
    """M9.6 — fractional wind transfer and the complex RF-cavity pole pair."""

    def construct(self) -> None:
        self.camera.background_color = BG
        omega = np.linspace(0.0, 20.0, 600)
        wind = wind_transfer_function(omega, wind_scale=1.0, filter_time_constant=0.15)
        magnitude = np.abs(wind)
        poles = cavity_wake_poles(500.0)
        title = Text(
            "M9.6  |  PARQUES EÓLICOS Y CAVIDADES RF",
            font_size=23,
            color=SIGNAL,
        ).to_edge(UP, buff=0.24)
        wind_axes = Axes(
            x_range=[0, 20, 5],
            y_range=[0, 1.1, 0.25],
            x_length=4.8,
            y_length=2.7,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-2.8, 0.1, 0])
        wind_curve = _curve(wind_axes, omega, magnitude, GEM_COLOR, 2.4)
        wind_formula = MathTex(
            r"G_F(i\omega)=\frac{V_F}{(1+i\omega T_F)^{5/6}}",
            color=GEM_COLOR,
        ).scale(0.52).move_to([-2.8, 1.75, 0])
        plane = Axes(
            x_range=[-1.2, 1.2, 0.5],
            y_range=[-0.1, 0.1, 0.05],
            x_length=4.0,
            y_length=2.5,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([3.0, 0.1, 0])
        roots = VGroup(
            *[
                Dot(plane.c2p(float(p.real), float(p.imag)), radius=0.07, color=color)
                for p, color in zip(poles, (THERMAL, GEM_COLOR), strict=True)
            ]
        )
        cavity_formula = MathTex(
            r"r_\pm=\frac12\left(\frac{i}{Q}\pm\sqrt{4-\frac1{Q^2}}\right)",
            color=THERMAL,
        ).scale(0.48).move_to([3.0, 1.7, 0])
        cavity_params = MathTex(
            r"g=10\,\mathrm{cm},\quad f_r=500\,\mathrm{MHz},"
            r"\quad Q=500,\quad R_s=50\,\mathrm{k}\Omega",
            color=SIGNAL,
        ).scale(0.39).move_to([1.7, -1.55, 0])
        wind_power = MathTex(
            r"G_q(f)\propto f^{-5/3}",
            color=GEM_COLOR,
        ).scale(0.55).move_to([-2.8, -1.7, 0])
        note = Text(
            "Modelo eólico y polos RF: parámetros fuente; V_F y T_F quedan simbólicos.",
            font_size=12,
            color=AXIS,
        ).to_edge(DOWN, buff=0.1)
        perform_analytic_scene(
            self, "M9.6", title=title, axes=(wind_axes, plane),
            paths=(wind_curve,), visuals=(roots,),
            equations=(wind_formula, cavity_formula, cavity_params, wind_power),
            notes=(note,), accent=GEM_COLOR,
        )


class M101BciEegSchrodingerWavelets(MovingCameraScene):
    """M10.1 — SSVEP frequency grid, sleep/bovine EEG and Gaussian-wavelet ECG filtering."""

    def construct(self) -> None:
        self.camera.background_color = BG
        time = np.linspace(0.0, 1.0, 1200)
        ssvep = np.sin(2.0 * np.pi * 12.0 * time) * (1.0 + 0.10 * np.sin(2.0 * np.pi * 0.6 * time))
        eeg = 0.25 * np.sin(2.0 * np.pi * 7.0 * time) + 0.12 * np.sin(2.0 * np.pi * 12.0 * time)
        title = Text(
            "M10.1  |  BCI SSVEP, EEG Y WAVELETS GAUSSIANAS",
            font_size=22,
            color=SIGNAL,
        ).to_edge(UP, buff=0.23)
        ssvep_axes = Axes(
            x_range=[0, 1, 0.2],
            y_range=[-1.3, 1.3, 1],
            x_length=4.7,
            y_length=1.65,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 0.9, "include_numbers": False},
        ).move_to([-2.8, 1.35, 0])
        eeg_axes = Axes(
            x_range=[0, 1, 0.2],
            y_range=[-0.5, 0.5, 0.25],
            x_length=4.7,
            y_length=1.45,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 0.9, "include_numbers": False},
        ).move_to([-2.8, -0.75, 0])
        ssvep_curve = _curve(ssvep_axes, time, ssvep, THERMAL, 1.7)
        eeg_curve = _curve(eeg_axes, time, eeg, GEM_COLOR, 1.7)
        frequencies = np.linspace(8.0, 16.0, 500)
        spectrum = np.exp(-0.5 * ((frequencies - 12.0) / 0.22) ** 2)
        spectrum_axes = Axes(
            x_range=[8, 16, 2],
            y_range=[0, 1.1, 0.5],
            x_length=4.7,
            y_length=1.45,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 0.9, "include_numbers": False},
        ).move_to([2.8, 1.35, 0])
        spectrum_curve = _curve(spectrum_axes, frequencies, spectrum, GEM_COLOR, 2.0)
        conditions = VGroup(
            MathTex(r"f_s=250\,\mathrm{Hz},\quad f_{SSVEP}=12\,\mathrm{Hz}", color=SIGNAL).scale(0.48),
            MathTex(r"\tau=130\,\mathrm{ms},\quad T_w=0.7-1.0\,\mathrm{s}", color=THERMAL).scale(0.45),
            MathTex(r"\Delta f_{stim}=0.2\,\mathrm{Hz}\ \text{vs.}\ 0.5\,\mathrm{Hz}", color=GEM_COLOR).scale(0.43),
            MathTex(r"\mathrm{EEG\ bovino}: f_s=100\,\mathrm{Hz}", color=WHITE).scale(0.45),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to([2.8, -0.55, 0])
        schrodinger = MathTex(
            r"\partial_tu=\frac{ih}{2m|a|}\partial_x^2u",
            color=MODE_COLORS[2],
        ).scale(0.59).move_to([2.8, -2.2, 0])
        note = Text(
            "Zero-padding densifica la malla; no aumenta la resolución Rayleigh. Trazas ilustrativas S1.",
            font_size=11,
            color=AXIS,
        ).to_edge(DOWN, buff=0.1)
        perform_analytic_scene(
            self, "M10.1", title=title, axes=(ssvep_axes, eeg_axes, spectrum_axes),
            paths=(ssvep_curve, eeg_curve, spectrum_curve),
            equations=(conditions, schrodinger), notes=(note,), accent=THERMAL,
        )


class M102OneBitDitherCrossings(MovingCameraScene):
    """M10.2 — one-bit comparator with dither and direct sign-change time extraction."""

    def construct(self) -> None:
        self.camera.background_color = BG
        n = np.arange(128)
        signal = 0.8 * np.sin(2.0 * np.pi * 0.075 * n) + 0.15 * np.sin(2.0 * np.pi * 0.19 * n)
        dither = 0.18 * np.sin(2.0 * np.pi * 0.37 * n + 0.4)
        quantized = one_bit_dither_quantize(signal, dither)
        change_indices = np.flatnonzero(np.diff(quantized) != 0) + 1
        title = Text(
            "M10.2  |  PERIODograma DE 1 BIT CON DITHER",
            font_size=23,
            color=SIGNAL,
        ).to_edge(UP, buff=0.24)
        axes = Axes(
            x_range=[0, 127, 16],
            y_range=[-1.4, 1.4, 1],
            x_length=10.0,
            y_length=3.0,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([0.0, 0.2, 0])
        signal_curve = _curve(axes, n.astype(float), signal, THERMAL, 1.8)
        dithered = signal + dither
        dither_curve = _curve(axes, n.astype(float), dithered, GRID, 1.0)
        quantized_stems = VGroup()
        for k, value in enumerate(quantized):
            quantized_stems.add(
                Line(
                    axes.c2p(float(k), 0.0),
                    axes.c2p(float(k), float(value)),
                    color=GEM_COLOR,
                    stroke_width=1.5,
                )
            )
        transitions = VGroup(
            *[
                Dot(axes.c2p(float(k), float(quantized[k])), radius=0.045, color=RED_C)
                for k in change_indices
            ]
        )
        formulas = VGroup(
            MathTex(r"y[n]=\operatorname{sign}(x[n]+d[n])\in\{-1,+1\}", color=SIGNAL).scale(0.55),
            MathTex(r"d[n]\sim\mathcal U[-A,A]", color=THERMAL).scale(0.55),
            MathTex(r"t_i^Z:\ \text{instantes de cambio de signo}", color=GEM_COLOR).scale(0.52),
            MathTex(r"H_{cos},\ H_{sin}\quad\text{sin autocorrelacion previa}", color=WHITE).scale(0.48),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.16).move_to([0.0, -2.25, 0])
        count = MathTex(
            rf"N=128,\quad N_Z={len(change_indices)}",
            color=RED_C,
        ).scale(0.52).move_to([4.2, 1.6, 0])
        note = Text(
            "Señal/dither sintéticos S1; el método directo por cruces es el método fuente.",
            font_size=12,
            color=AXIS,
        ).to_edge(DOWN, buff=0.10)
        perform_analytic_scene(
            self, "M10.2", title=title, axes=(axes,),
            paths=(signal_curve, dither_curve),
            visuals=(quantized_stems, transitions),
            equations=(formulas, count), notes=(note,), accent=GEM_COLOR,
        )


class M103RoadIfftAndMrSuspension(MovingCameraScene):
    """M10.3 — spatial-to-temporal road spectrum and suspension modal bands."""

    def construct(self) -> None:
        self.camera.background_color = BG
        spatial = np.linspace(0.02, 2.0, 600)
        road_psd = 1.0 / (1.0 + spatial) ** (5.0 / 3.0)
        acceleration_20 = vehicle_acceleration_psd(spatial, 20.0, road_psd)
        acceleration_10 = vehicle_acceleration_psd(spatial, 10.0, road_psd)
        title = Text(
            "M10.3  |  DINÁMICA VEHICULAR: ESPACIO → TIEMPO",
            font_size=23,
            color=SIGNAL,
        ).to_edge(UP, buff=0.24)
        axes = Axes(
            x_range=[0, 2.0, 0.5],
            y_range=[0, 1.0, 0.25],
            x_length=5.4,
            y_length=2.7,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-2.8, 0.3, 0])
        norm20 = acceleration_20 / np.max(acceleration_20)
        norm10 = acceleration_10 / np.max(acceleration_20)
        curve20 = _curve(axes, spatial, norm20, THERMAL, 2.4)
        curve10 = _curve(axes, spatial, norm10, GEM_COLOR, 2.0)
        road_formula = MathTex(
            r"f=vn,\quad P_{aa}(vn)=(2\pi n)^4v^3G_q(n)",
            color=SIGNAL,
        ).scale(0.55).move_to([-2.8, 2.1, 0])
        modal_axes = Axes(
            x_range=[0, 16, 4],
            y_range=[0, 1.1, 0.5],
            x_length=4.8,
            y_length=2.7,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([2.8, 0.3, 0])
        body_peak = Dot(modal_axes.c2p(1.64, 0.95), radius=0.08, color=THERMAL)
        wheel_peak = VGroup(
            *[
                Dot(modal_axes.c2p(freq, 0.8), radius=0.07, color=GEM_COLOR)
                for freq in (10.0, 12.5, 15.0)
            ]
        )
        modal_labels = VGroup(
            MathTex(r"f_s=1.64\,\mathrm{Hz}", color=THERMAL).scale(0.5),
            MathTex(r"f_u\approx10-15\,\mathrm{Hz}", color=GEM_COLOR).scale(0.5),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.14).move_to([2.8, -1.75, 0])
        note = Text(
            "v³: ley de escala exacta del guion; velocidades y formas espectrales: esquema S1.",
            font_size=12,
            color=AXIS,
        ).to_edge(DOWN, buff=0.10)
        perform_analytic_scene(
            self, "M10.3", title=title, axes=(axes, modal_axes),
            paths=(curve20, curve10), visuals=(body_peak, wheel_peak),
            equations=(road_formula, modal_labels), notes=(note,), accent=THERMAL,
        )


class M104ComplexKSpaceBayesianReconstruction(MovingCameraScene):
    """M10.4 — undersampled complex k-space and the stated 510-second fMRI acquisition."""

    def construct(self) -> None:
        self.camera.background_color = BG
        title = Text(
            "M10.4  |  fMRI EN ESPACIO-k COMPLEJO Y TOMOGRAFÍA",
            font_size=22,
            color=SIGNAL,
        ).to_edge(UP, buff=0.24)
        grid = VGroup()
        for row in range(9):
            for column in range(11):
                color = GEM_COLOR if (row + 2 * column) % 4 == 0 else GRID
                grid.add(
                    Dot(
                        [-4.5 + 0.32 * column, 0.65 - 0.32 * row, 0],
                        radius=0.035,
                        color=color,
                    )
                )
        kspace_label = Text("k-SPACE SUBMUESTREADO", font_size=15, color=GEM_COLOR).move_to([-2.9, 2.1, 0])
        arrows = VGroup(
            Arrow([-0.7, 0.4, 0], [0.5, 0.4, 0], buff=0, color=THERMAL, stroke_width=2.1),
            Arrow([0.5, 0.4, 0], [1.4, 0.4, 0], buff=0, color=THERMAL, stroke_width=2.1),
        )
        params = VGroup(
            MathTex(r"TR=1\,\mathrm{s},\quad n_{TR}=510", color=SIGNAL).scale(0.57),
            MathTex(r"490\ \mathrm{imagenes\ analizadas}", color=GEM_COLOR).scale(0.52),
            MathTex(r"\mathrm{BGRAPPA\ bayesiano}", color=THERMAL).scale(0.56),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to([2.95, 1.05, 0])
        photoacoustic = MathTex(
            r"P=\frac{k_z''}{k}",
            color=SIGNAL,
        ).scale(0.85).move_to([2.95, -1.0, 0])
        hotelling = MathTex(
            r"\mathrm{FBP}\quad+\quad\text{observador de Hotelling}",
            color=THERMAL,
        ).scale(0.48).move_to([2.95, -1.9, 0])
        note = Text(
            "Rejilla esquemática; TR y conteos de adquisición: datos fuente.",
            font_size=12,
            color=AXIS,
        ).to_edge(DOWN, buff=0.12)
        perform_analytic_scene(
            self, "M10.4", title=title, paths=tuple(arrows),
            visuals=(grid, kspace_label),
            equations=(params, photoacoustic, hotelling), notes=(note,),
            accent=THERMAL,
        )


class M105MimoSarTerahertzImaging(MovingCameraScene):
    """M10.5 — exact bistatic MIMO-SAR vertical wavenumber and Stolt-free Taylor expansion."""

    def construct(self) -> None:
        self.camera.background_color = BG
        k = np.array([2.0 * np.pi * 100e9 / 299792458.0])
        kxt = np.array([0.25 * k[0]])
        kxr = np.array([0.18 * k[0]])
        ky = np.array([0.12 * k[0]])
        kz = mimo_sar_vertical_wavenumber(k, kxt, kxr, ky)
        title = Text(
            "M10.5  |  MIMO-SAR 3D Y RECONSTRUCCIÓN THz",
            font_size=22,
            color=SIGNAL,
        ).to_edge(UP, buff=0.24)
        bands = Axes(
            x_range=[75, 110, 5],
            y_range=[0, 1.1, 0.5],
            x_length=5.3,
            y_length=2.8,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-2.8, 0.45, 0])
        band_rect = Polygon(
            bands.c2p(75, 0),
            bands.c2p(110, 0),
            bands.c2p(110, 0.8),
            bands.c2p(75, 0.8),
            stroke_color=GEM_COLOR,
            fill_color=GEM_COLOR,
            fill_opacity=0.25,
        )
        band_label = MathTex(r"75-110\,\mathrm{GHz}", color=GEM_COLOR).scale(0.55).move_to([-2.8, 2.2, 0])
        formula = MathTex(
            r"\hat k_z=\sqrt{k^2-k_{xt}^2}+\sqrt{k^2-k_{xr}^2-k_y^2}",
            color=SIGNAL,
        ).scale(0.52).move_to([2.8, 1.55, 0])
        numeric = MathTex(
            rf"\hat k_z={kz[0].real:.2f}{kz[0].imag:+.2e}i\,\mathrm{{rad/m}}",
            color=THERMAL,
        ).scale(0.48).move_to([2.8, 0.65, 0])
        methods = VGroup(
            Text("Gao et al. (2020): expansión de Taylor", font_size=14, color=GEM_COLOR),
            Text("evita interpolación tridimensional de Stolt", font_size=12, color=AXIS),
            Text("Shang et al. (2019): l1-magic + IFD", font_size=14, color=THERMAL),
            Text("reconstrucción en 0.3 THz", font_size=12, color=AXIS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([2.8, -1.45, 0])
        note = Text(
            "Componentes k elegidos para evaluar la ecuación; no son medidas de radar del artículo.",
            font_size=11,
            color=AXIS,
        ).to_edge(DOWN, buff=0.1)
        perform_analytic_scene(
            self, "M10.5", title=title, axes=(bands,),
            paths=(band_rect,), equations=(band_label, formula, numeric, methods),
            notes=(note,), accent=GEM_COLOR,
        )


class M106CoherentDiffractionRasmOam(MovingCameraScene):
    """M10.6 — CDI conditioning, adaptive angular spectrum, EDOF OAM and nanolithography."""

    def construct(self) -> None:
        self.camera.background_color = BG
        title = Text(
            "M10.6  |  CDI, RASM, OAM Y NANOLITOGRAFÍA",
            font_size=23,
            color=SIGNAL,
        ).to_edge(UP, buff=0.24)
        singular_index = np.arange(0, 24, dtype=float)
        singular_values = np.exp(-0.18 * singular_index)
        axes = Axes(
            x_range=[0, 24, 6],
            y_range=[0, 1.05, 0.25],
            x_length=4.8,
            y_length=2.5,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-3.0, 0.55, 0])
        singular_curve = _curve(axes, singular_index, singular_values, RED_C, 2.3)
        cdi_formula = MathTex(r"\sigma_k\sim e^{-c k_0}", color=RED_C).scale(0.57).move_to([-3.0, 2.0, 0])
        beamstop = Circle(radius=0.27, color=RED_C, fill_color=RED_C, fill_opacity=0.8).move_to([-3.0, -1.0, 0])
        comparison = VGroup(
            Text("RASM", font_size=22, color=GEM_COLOR),
            Text("remuestreo angular adaptativo", font_size=12, color=AXIS),
            Text("BEASM", font_size=22, color=THERMAL),
            Text("paso angular fijo", font_size=12, color=AXIS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.08).move_to([2.4, 1.25, 0])
        oam = VGroup(
            MathTex(r"\mathrm{EDOF}=20\,\mathrm{mm}", color=GEM_COLOR).scale(0.55),
            MathTex(r"\mathrm{lente\ plana}:14\times", color=THERMAL).scale(0.55),
            MathTex(r"\mathrm{nano}:300\times300\,\mathrm{mm}", color=SIGNAL).scale(0.5),
            MathTex(r"f_{min}=0.35\,\mathrm{mm}^{-1}", color=WHITE).scale(0.5),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to([2.5, -1.3, 0])
        note = Text(
            "Curva singular ilustrativa; 20 mm, 14× y parámetros nano: valores fuente.",
            font_size=11,
            color=AXIS,
        ).to_edge(DOWN, buff=0.10)
        perform_analytic_scene(
            self, "M10.6", title=title, axes=(axes,),
            paths=(singular_curve,), visuals=(beamstop,),
            equations=(cdi_formula, comparison, oam), notes=(note,), accent=RED_C,
        )


class M111NlseTdseFractionalDiffusion(MovingCameraScene):
    """M11.1 — spectral evolution of NLSE, variable-mass TDSE and lattice diffusion."""

    def construct(self) -> None:
        self.camera.background_color = BG
        x = np.linspace(-8.0, 8.0, 800)
        soliton = 1.3 / np.cosh(0.8 * x)
        title = Text(
            "M11.1  |  EDPs DISPERSIVAS Y CUÁNTICAS",
            font_size=24,
            color=SIGNAL,
        ).to_edge(UP, buff=0.23)
        axes = Axes(
            x_range=[-8, 8, 4],
            y_range=[0, 1.5, 0.5],
            x_length=5.2,
            y_length=2.4,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-3.0, 1.1, 0])
        soliton_curve = _curve(axes, x, soliton, GEM_COLOR, 2.5)
        nlse = MathTex(
            r"i\partial_tu+\partial_x^2u=\pm|u|^2u",
            color=GEM_COLOR,
        ).scale(0.58).move_to([-3.0, 2.25, 0])
        tdse = MathTex(
            r"i\partial_t\psi=-\partial_x\left(\frac{1}{2m(x)}\partial_x\psi\right)+V\psi",
            color=THERMAL,
        ).scale(0.48).move_to([2.4, 1.85, 0])
        layers = VGroup()
        for idx in range(8):
            layers.add(
                Polygon(
                    [0.2 + idx * 0.28, -0.5, 0],
                    [0.48 + idx * 0.28, -0.5, 0],
                    [0.48 + idx * 0.28, 0.65, 0],
                    [0.2 + idx * 0.28, 0.65, 0],
                    stroke_width=0,
                    fill_color=MODE_COLORS[2],
                    fill_opacity=0.08 + 0.07 * idx,
                )
            )
        pml_label = Text("PML · capas absorbentes", font_size=14, color=MODE_COLORS[2]).move_to([1.1, 0.95, 0])
        algorithm = VGroup(
            MathTex(r"O(N\log N)", color=SIGNAL).scale(0.62),
            Text("Littlewood–Paley · integrador H¹", font_size=13, color=AXIS),
            Text("Krylov / WKBJ · masa variable · PML", font_size=13, color=AXIS),
            Text("difusión fraccionaria en ℓᵖ(ℤ)", font_size=13, color=AXIS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.14).move_to([2.3, -1.2, 0])
        note = Text(
            "Perfil solitónico S1; operadores y métodos: ecuaciones y categorías del guion.",
            font_size=12,
            color=AXIS,
        ).to_edge(DOWN, buff=0.11)
        perform_analytic_scene(
            self, "M11.1", title=title, axes=(axes,),
            paths=(soliton_curve,), visuals=(layers,),
            equations=(nlse, tdse, pml_label, algorithm), notes=(note,), accent=GEM_COLOR,
        )


class M112DrudeAndVonNeumann(MovingCameraScene):
    """M11.2 — Drude interface resonance and the exact von Neumann stability threshold."""

    def construct(self) -> None:
        self.camera.background_color = BG
        gamma = np.linspace(0.5, 8.0, 500)
        threshold = np.array([von_neumann_sigma_threshold(float(value)) for value in gamma])
        title = Text(
            "M11.2  |  METAMATERIALES DE DRUDE Y VON NEUMANN",
            font_size=23,
            color=SIGNAL,
        ).to_edge(UP, buff=0.24)
        axes = Axes(
            x_range=[0.5, 8.0, 1.5],
            y_range=[-0.3, 0.25, 0.1],
            x_length=5.0,
            y_length=2.9,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-2.8, 0.2, 0])
        threshold_curve = _curve(axes, gamma, threshold, GEM_COLOR, 2.4)
        interface = Line([-0.1, -1.0, 0], [-0.1, 1.2, 0], color=THERMAL, stroke_width=2.0)
        eps_left = MathTex(r"\varepsilon_-/\varepsilon_0=1", color=AXIS).scale(0.47).move_to([-1.1, 0.9, 0])
        eps_right = MathTex(r"\varepsilon_+/\varepsilon_0=-1", color=THERMAL).scale(0.47).move_to([1.4, 0.9, 0])
        resonance = MathTex(
            r"\mu_+/\mu_0=-1,\quad A(t)\propto t",
            color=THERMAL,
        ).scale(0.60).move_to([0.7, 0.0, 0])
        stability = MathTex(
            r"\rho(G(\xi))\le1\iff"
            r"\sigma\ge\frac14-\frac1{4\gamma}",
            color=GEM_COLOR,
        ).scale(0.58).move_to([-2.8, -1.75, 0])
        embedded = Text(
            "±Ωp · autovalor embebido de multiplicidad infinita",
            font_size=12,
            color=WHITE,
        ).move_to([2.5, -1.65, 0])
        note = Text(
            "La curva usa el umbral fuente; el cruce εr = μr = −1 señala la resonancia de interfaz.",
            font_size=11,
            color=AXIS,
        ).to_edge(DOWN, buff=0.10)
        perform_analytic_scene(
            self, "M11.2", title=title, axes=(axes,),
            paths=(threshold_curve,), visuals=(interface,),
            equations=(eps_left, eps_right, resonance, stability, embedded),
            notes=(note,), accent=THERMAL,
        )


class M113ResiduesWaterWavesAndStructures(MovingCameraScene):
    """M11.3 — real propagating poles, imaginary evanescent modes and structural residue models."""

    def construct(self) -> None:
        self.camera.background_color = BG
        k = np.linspace(0.0, 6.0, 600)
        depth = 1.0
        gravity = 9.81
        dispersion = np.sqrt(gravity * k * np.tanh(k * depth))
        title = Text(
            "M11.3  |  RESIDUOS EN HIDRODINÁMICA Y MECÁNICA",
            font_size=23,
            color=SIGNAL,
        ).to_edge(UP, buff=0.24)
        axes = Axes(
            x_range=[-3, 6, 1.5],
            y_range=[0, 8, 2],
            x_length=5.0,
            y_length=2.8,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-2.8, 0.3, 0])
        dispersion_curve = _curve(axes, k, dispersion, GEM_COLOR, 2.4)
        dispersion_formula = MathTex(
            r"\omega^2=gk\tanh(kh)",
            color=GEM_COLOR,
        ).scale(0.58).move_to([-2.8, 2.0, 0])
        evanescent = MathTex(
            r"\omega^2=-gk_n\tan(k_nh),\quad e^{-k_n|x|}",
            color=THERMAL,
        ).scale(0.54).move_to([2.6, 1.75, 0])
        models = VGroup(
            Text("Flügge: cascarón cilíndrico · orden 8", font_size=13, color=SIGNAL),
            MathTex(r"v_{cr,ex}=v_{cr}\sqrt{1+\eta_P-\eta_N}", color=GEM_COLOR).scale(0.52),
            Text("Pasternak: velocidad crítica de viga", font_size=13, color=AXIS),
            Text("SLIM: flujo magnético cuasi-3D", font_size=13, color=THERMAL),
            Text("Grafo estrella / variedades armónicas", font_size=13, color=AXIS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.14).move_to([2.6, -0.5, 0])
        real_poles = VGroup(
            Dot(axes.c2p(2.2, 0.0), radius=0.06, color=GEM_COLOR),
            Dot(axes.c2p(-2.2, 0.0), radius=0.06, color=GEM_COLOR),
        )
        note = Text(
            "Curva de dispersión con h=1 m: esquema; el resto conserva fórmulas y referencias del guion.",
            font_size=11,
            color=AXIS,
        ).to_edge(DOWN, buff=0.10)
        perform_analytic_scene(
            self, "M11.3", title=title, axes=(axes,),
            paths=(dispersion_curve,), visuals=(real_poles,),
            equations=(dispersion_formula, evanescent, models),
            notes=(note,), accent=GEM_COLOR,
        )


class M114DirectedGraphFourierPhase(MovingCameraScene):
    """M11.4 — acyclic directed components create Jordan blocks; added edges restore cycles."""

    def construct(self) -> None:
        self.camera.background_color = BG
        title = Text(
            "M11.4  |  GFT / GHT EN GRAFOS DIRIGIDOS",
            font_size=24,
            color=SIGNAL,
        ).to_edge(UP, buff=0.24)
        count = 12
        angles = np.linspace(0.0, 2.0 * np.pi, count, endpoint=False)
        nodes = np.column_stack([2.1 * np.cos(angles), 1.55 * np.sin(angles)])
        node_dots = VGroup(
            *[
                Dot([float(point[0] - 1.3), float(point[1]), 0], radius=0.09, color=THERMAL)
                for point in nodes
            ]
        )
        directed_edges = VGroup()
        added_edges = VGroup()
        for idx in range(count - 1):
            start = np.array([nodes[idx, 0] - 1.3, nodes[idx, 1], 0])
            end = np.array([nodes[idx + 1, 0] - 1.3, nodes[idx + 1, 1], 0])
            directed_edges.add(Arrow(start, end, buff=0.13, color=GRID, stroke_width=1.2))
        for idx in range(count):
            start = np.array([nodes[idx, 0] - 1.3, nodes[idx, 1], 0])
            end = np.array([nodes[(idx + 4) % count, 0] - 1.3, nodes[(idx + 4) % count, 1], 0])
            added_edges.add(Arrow(start, end, buff=0.13, color=GEM_COLOR, stroke_width=1.4))
        equation = MathTex(
            r"A'=UJU^{-1},\quad \hat x=U^{-1}x",
            color=SIGNAL,
        ).scale(0.58).move_to([2.7, 1.45, 0])
        hilbert = MathTex(
            r"\hat H[k,k]=-j\,\operatorname{sgn}(\Im\lambda_k)",
            color=THERMAL,
        ).scale(0.48).move_to([2.7, 0.65, 0])
        analytic = MathTex(
            r"\tilde x=U(I+j\hat H)\hat x",
            color=GEM_COLOR,
        ).scale(0.58).move_to([2.7, -0.05, 0])
        counts = VGroup(
            MathTex(r"1970\ \mathrm{aristas}", color=AXIS).scale(0.52),
            MathTex(r"+252\ \mathrm{aristas\ anadidas}", color=GEM_COLOR).scale(0.52),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to([2.7, -1.0, 0])
        note = Text(
            "Grafo de roseta esquemático; los conteos corresponden a la red Midtown Manhattan del corpus.",
            font_size=11,
            color=AXIS,
        ).to_edge(DOWN, buff=0.10)
        self.add(title, directed_edges, node_dots)
        self.play(*[Create(edge) for edge in added_edges], run_time=1.5)
        self.play(FadeIn(equation), FadeIn(hilbert), FadeIn(analytic), FadeIn(counts), FadeIn(note), run_time=0.8)
        self.wait(0.8)


class M121GaborHeisenberg2DConcentration(MovingCameraScene):
    """M12.1 — Gaussian equality in the uncertainty bound and two-dimensional boundary concentration."""

    def construct(self) -> None:
        self.camera.background_color = BG
        time = np.linspace(-4.0, 4.0, 800)
        time_scale = 1.0
        frequency_scale = 1.0
        sigma_t = time_scale / np.sqrt(2.0)
        sigma_w = frequency_scale / np.sqrt(2.0)
        gaussian_t = np.exp(-time**2 / (2.0 * time_scale**2))
        omega = np.linspace(-4.0, 4.0, 800)
        gaussian_w = np.exp(-omega**2 / (2.0 * frequency_scale**2))
        title = Text(
            "M12.1  |  INCERTIDUMBRE Y CONCENTRACIÓN 2D",
            font_size=24,
            color=SIGNAL,
        ).to_edge(UP, buff=0.24)
        t_axes = Axes(
            x_range=[-4, 4, 2],
            y_range=[0, 1.1, 0.5],
            x_length=4.4,
            y_length=2.2,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-2.9, 0.8, 0])
        w_axes = Axes(
            x_range=[-4, 4, 2],
            y_range=[0, 1.1, 0.5],
            x_length=4.4,
            y_length=2.2,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([2.9, 0.8, 0])
        t_curve = _curve(t_axes, time, gaussian_t, THERMAL, 2.4)
        w_curve = _curve(w_axes, omega, gaussian_w, GEM_COLOR, 2.4)
        uncertainty = MathTex(
            r"\sigma_t\sigma_\omega\ge\frac12,\quad"
            r"\sigma_t\sigma_f\ge\frac1{4\pi}",
            color=SIGNAL,
        ).scale(0.68).move_to([0.0, -1.05, 0])
        equality = MathTex(
            rf"\sigma_t={sigma_t:.3f},\quad\sigma_\omega={sigma_w:.3f},\quad"
            rf"\sigma_t\sigma_\omega={sigma_t*sigma_w:.3f}",
            color=GEM_COLOR,
        ).scale(0.55).move_to([0.0, -1.85, 0])
        concentration = MathTex(
            r"\#M_\varepsilon(S)\lesssim"
            r"|\partial E|\,|\partial F|\cdot\operatorname{polylog}(1/\varepsilon)",
            color=THERMAL,
        ).scale(0.47).move_to([0.0, -2.65, 0])
        note = Text(
            "La igualdad se alcanza con pulsos gaussianos; la cota 2D requiere fronteras Ahlfors regulares.",
            font_size=11,
            color=AXIS,
        ).to_edge(DOWN, buff=0.10)
        perform_analytic_scene(
            self, "M12.1", title=title, axes=(t_axes, w_axes),
            paths=(t_curve, w_curve),
            equations=(uncertainty, equality, concentration),
            notes=(note,), accent=THERMAL,
        )


class M122ScientificTransparencyInventory(MovingCameraScene):
    """M12.2 — distinguish source-verified results, classical framework and documented corpus gaps."""

    def construct(self) -> None:
        self.camera.background_color = BG
        title = Text(
            "M12.2  |  TRANSPARENCIA CIENTÍFICA Y LAGUNAS",
            font_size=24,
            color=SIGNAL,
        ).to_edge(UP, buff=0.24)
        totals = VGroup(
            MathTex(r"61\ \mathrm{fuentes}", color=SIGNAL).scale(0.82),
            MathTex(r"57\ \mathrm{PDFs}+4\ \mathrm{imagenes}", color=GEM_COLOR).scale(0.56),
        ).arrange(DOWN, buff=0.12).move_to([0.0, 2.0, 0])
        columns = [
            ("FUENTE PRIMARIA", GEM_COLOR, [
                "ecuaciones verificadas",
                "artículos y cifras con trazabilidad",
                "mediciones del corpus",
            ]),
            ("MARCO CLÁSICO", THERMAL, [
                "propiedades operacionales",
                "LTI · DFT / FFT · STFT",
                "cuantización y espacio de estados",
            ]),
            ("LAGUNA DEL CORPUS", RED_C, [
                "calor y Gibbs / normas",
                "elipses, Frenet y longitud de arco",
                "ROC / BIBO / fase lineal FIR",
                "Gabor–Heisenberg",
            ]),
        ]
        cards = VGroup()
        for idx, (heading, color, lines) in enumerate(columns):
            x0 = -3.7 + idx * 3.7
            outline = Polygon(
                [x0 - 1.55, -2.1, 0],
                [x0 + 1.55, -2.1, 0],
                [x0 + 1.55, 1.2, 0],
                [x0 - 1.55, 1.2, 0],
                color=color,
                stroke_width=1.4,
                fill_color=color,
                fill_opacity=0.06,
            )
            texts = VGroup(
                Text(heading, font_size=15, color=color),
                *[Text(line, font_size=12, color=AXIS) for line in lines],
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.22).move_to([x0, -0.4, 0])
            cards.add(VGroup(outline, texts))
        note = Text(
            "Las lagunas se declaran explícitamente; no se rellenan atribuyendo resultados a fuentes que no los contienen.",
            font_size=12,
            color=WHITE,
        ).to_edge(DOWN, buff=0.11)
        perform_analytic_scene(
            self, "M12.2", title=title, visuals=(totals, cards),
            notes=(note,), focus_targets=tuple(cards), accent=RED_C,
        )


class M123UnifiedRepresentationOrbit(MovingCameraScene):
    """M12.3 — unified route from Fourier series to Z transform, returning to the heat equation."""

    def construct(self) -> None:
        self.camera.background_color = BG
        title = Text(
            "M12.3  |  CIERRE ORBITAL UNIFICADO",
            font_size=25,
            color=SIGNAL,
        ).to_edge(UP, buff=0.26)
        labels = [
            ("SERIES", -5.0, 0.9, THERMAL),
            ("TF CONTINUA", -3.0, 1.8, GEM_COLOR),
            ("DTFT", -0.7, 1.8, WHITE),
            ("DFT / FFT", 1.6, 1.8, THERMAL),
            ("STFT", 4.1, 0.9, GEM_COLOR),
            ("TRANSFORMADA Z", 2.2, -1.3, MODE_COLORS[2]),
        ]
        nodes = VGroup()
        for label, x, y, color in labels:
            node = Polygon(
                [x - 0.9, y - 0.42, 0],
                [x + 0.9, y - 0.42, 0],
                [x + 0.9, y + 0.42, 0],
                [x - 0.9, y + 0.42, 0],
                color=color,
                stroke_width=1.8,
                fill_color=color,
                fill_opacity=0.12,
            )
            text_label = Text(label, font_size=14, color=color).move_to([x, y, 0])
            nodes.add(VGroup(node, text_label))
        coords = [(x, y) for _, x, y, _ in labels]
        edges = VGroup()
        for idx in range(len(coords) - 1):
            x0, y0 = coords[idx]
            x1, y1 = coords[idx + 1]
            edges.add(
                Arrow(
                    [x0 + np.sign(x1 - x0) * 0.95, y0, 0],
                    [x1 - np.sign(x1 - x0) * 0.95, y1, 0],
                    buff=0.1,
                    color=AXIS,
                    stroke_width=1.7,
                )
            )
        return_arrow = Arrow(
            [2.1, -1.8, 0],
            [-4.7, 0.2, 0],
            buff=0.1,
            color=THERMAL,
            stroke_width=1.7,
        )
        core = MathTex(
            r"\mathcal F:\ L^2(\mathbb R)\leftrightarrow\ell^2(\mathbb Z),\quad"
            r"\quad{}U_N:\ \ell^2(\mathbb Z)\leftrightarrow X(z),\quad"
            r"|z|=1\subset\mathrm{ROC}",
            color=SIGNAL,
        ).scale(0.53).move_to([0.0, -2.55, 0])
        heat = MathTex(
            r"\partial_tu=\alpha\partial_{xx}u"
            r"\quad\longrightarrow\quad{}"
            r"u(x,t)\sim\sum_n b_ne^{-\alpha(n\pi/L)^2t}",
            color=THERMAL,
        ).scale(0.50).move_to([0.0, -3.25, 0])
        perform_analytic_scene(
            self, "M12.3", title=title, paths=tuple(edges),
            visuals=(nodes, return_arrow), equations=(core, heat), accent=THERMAL,
        )


class M43SEMGEMStoryboard(MovingCameraScene):
    """M4.3 — causal comparison storyboard; not a numerical reproduction of Fig. 5."""

    def construct(self) -> None:
        self.camera.background_color = BG
        x_values = np.linspace(-5.0, 8.0, 1600)
        time = ValueTracker(0.0)
        x_axis = Axes(
            x_range=[-5, 8, 1],
            y_range=[-1.35, 1.35, 1],
            x_length=9.8,
            y_length=2.7,
            tips=False,
            axis_config={"color": AXIS, "stroke_width": 1.2, "include_numbers": False},
        ).move_to([-0.15, 0.35, 0])

        def gem_profile(t: float) -> np.ndarray:
            # Normalized travelling Gaussian packet; c=sqrt(T/mu)=1 m/s.
            center = -3.6 + t
            incident = np.exp(-0.5 * ((x_values - center) / 0.50) ** 2) * np.cos(6.0 * (x_values - center))
            post = max(0.0, 1.0 - np.exp(-max(t - 4.0, 0.0) / 1.5))
            tail = 0.32 * post * np.exp(-np.maximum(x_values, 0.0) / 2.6) * np.cos(
                2.4 * x_values - 1.35 * max(t - 4.0, 0.0)
            )
            return incident + tail

        def sem_profile(t: float) -> np.ndarray:
            # Conceptual 18-pole truncation: deliberately qualitative, not fitted residues.
            gem = gem_profile(t)
            gate = max(0.0, min(1.0, (t - 3.6) / 1.4))
            modal_tail = 0.30 * gate * np.exp(-np.maximum(x_values, 0.0) / 2.8) * np.cos(
                2.35 * x_values - 1.30 * max(t - 4.0, 0.0)
            )
            pre_front_artifact = (1.0 - gate) * 0.24 * np.exp(
                -0.5 * ((x_values - (-2.7 + 0.55 * t)) / 1.15) ** 2
            ) * np.sin(3.2 * (x_values + 0.25 * t))
            return gem - 0.32 * gate * np.exp(-np.maximum(x_values, 0.0) / 2.6) * np.cos(
                2.4 * x_values - 1.35 * max(t - 4.0, 0.0)
            ) + modal_tail + pre_front_artifact

        gem_curve = always_redraw(
            lambda: _curve(x_axis, x_values, gem_profile(time.get_value()), GEM_COLOR, 2.8)
        )
        sem_curve = always_redraw(
            lambda: DashedVMobject(
                _curve(x_axis, x_values, sem_profile(time.get_value()), SEM_COLOR, 2.4),
                num_dashes=190,
            )
        )
        title = Text("M4.3  |  EXPANSIÓN GENERALIZADA GEM vs. RESIDUOS SEM", font_size=22, color=SIGNAL).to_edge(UP, buff=0.25)
        source_parameters = MathTex(
            r"L=5\,\mathrm m,\quad M=1\,\mathrm{kg},\quad \mu=1\,\mathrm{kg\,m^{-1}},\quad T=1\,\mathrm N",
            color=AXIS,
        ).scale(0.53).move_to([0, 2.1, 0])
        wave_speed = MathTex(r"c=\sqrt{T/\mu}=1\,\mathrm{m\,s^{-1}}", color=AXIS).scale(0.5).move_to([0, 1.75, 0])

        anchor = Line(x_axis.c2p(-5.0, -0.75), x_axis.c2p(-5.0, 0.75), color=WHITE, stroke_width=3.0)
        anchor_cap = Line(x_axis.c2p(-5.25, -0.75), x_axis.c2p(-4.75, -0.75), color=WHITE, stroke_width=2.0)
        mass = Circle(radius=0.18, color=THERMAL, stroke_width=2.4).move_to(x_axis.c2p(0.0, 0.0))
        mass_label = MathTex(r"M", color=THERMAL).scale(0.55).next_to(mass, UP, buff=0.08)
        resolvent_equation = MathTex(
            r"\begin{bmatrix}u(x,t)\\iv(x,t)\end{bmatrix}"
            r"=-\frac{i}{2\pi}\int_{\mathbb R}e^{-i\omega t}"
            r"(P-\omega)^{-1}f(x)\,d\omega",
            color=SIGNAL,
        ).scale(0.39).move_to([0.0, -2.82, 0])
        labels = VGroup(
            MathTex(r"\mathrm{GEM}", color=GEM_COLOR).scale(0.55).move_to([-3.2, -1.75, 0]),
            MathTex(r"\mathrm{SEM:\ 18\ polos}\quad(-9\leq j\leq8)", color=SEM_COLOR).scale(0.47).move_to([3.0, -1.75, 0]),
            Text("t = 0, 5, 10, 15 s", font_size=17, color=AXIS).move_to([0, -2.25, 0]),
        )
        time_readout = always_redraw(
            lambda: MathTex(rf"t={time.get_value():.1f}\,\mathrm{{s}}", color=WHITE)
            .scale(0.55)
            .move_to([5.0, 1.78, 0])
        )
        epistemic_note = Text(
            "S1 · ESQUEMA CUALITATIVO · polos/residuos no ajustados",
            font_size=14,
            color=THERMAL,
        ).to_edge(DOWN, buff=0.20)

        # The lower-half-plane pole cloud is topological only; no spectral coordinates are asserted.
        pole_axes = Axes(
            x_range=[-2.2, 2.2, 1],
            y_range=[-2.0, 0.25, 1],
            x_length=2.3,
            y_length=1.25,
            tips=False,
            axis_config={"color": GRID, "stroke_width": 0.8, "include_numbers": False},
        ).move_to([5.0, -0.05, 0])
        pole_dots = VGroup()
        for index, _j in enumerate(range(-9, 9)):
            x = -1.75 + 3.5 * index / 17.0
            y = -0.45 - 1.15 * (0.5 + 0.5 * np.sin((index + 1) * 1.7))
            pole_dots.add(Dot(pole_axes.c2p(x, y), radius=0.028, color=SEM_COLOR))
        pole_caption = MathTex(r"\operatorname{Im}(\omega_j)<0", color=SEM_COLOR).scale(0.42).next_to(pole_axes, DOWN, buff=0.02)
        pole_group = VGroup(pole_axes, pole_dots, pole_caption)

        self.add(
            title,
            source_parameters,
            wave_speed,
            x_axis,
            anchor,
            anchor_cap,
            mass,
            mass_label,
            resolvent_equation,
            gem_curve,
            sem_curve,
            labels,
            time_readout,
            epistemic_note,
            pole_group,
        )
        for snapshot in (0.0, 5.0, 10.0, 15.0):
            self.play(time.animate.set_value(snapshot), run_time=1.5, rate_func=linear)
            self.wait(0.35)


install_timed_scene_pacing(globals())
