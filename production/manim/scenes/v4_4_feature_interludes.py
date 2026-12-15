"""DFT-STUDIO V4.4 feature-film transition and demonstration scenes.

These are original Manim interludes driven by the mathematical themes of the
source dossier. They contain no stock imagery or third-party music.
"""

from __future__ import annotations

import numpy as np
from manim import (
    BLUE_C,
    GREEN_C,
    TAU,
    TEAL_C,
    UP,
    WHITE,
    YELLOW_C,
    Axes,
    Circle,
    ComplexPlane,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    Line,
    MathTex,
    MoveAlongPath,
    Rectangle,
    Scene,
    TracedPath,
    always_redraw,
    ValueTracker,
    Transform,
    VGroup,
    VMobject,
    linear,
)

from dft_studio.production.vector_only_manim import build_vector_only_phasor_chain
from dft_studio.visualization.phasor_dynamics import (
    crank_slider_displacement,
    lissajous_curve,
    lissajous_fourier_coefficients,
)

BACKGROUND = "#07111D"
TRANSITION_DURATION_SECONDS = 10.0
DEMONSTRATION_DURATION_SECONDS = 48.0


def _trace_path(scene: Scene, path: VMobject, seconds: float, color: str) -> None:
    """Animate a marker along a mathematical trajectory and retain a short trail."""
    marker = Dot(path.point_from_proportion(0.0), radius=0.065, color=color)
    trail = TracedPath(
        marker.get_center,
        dissipating_time=2.2,
        stroke_color=color,
        stroke_width=2.8,
    )
    scene.add(trail, marker)
    scene.play(
        MoveAlongPath(marker, path, rate_func=linear),
        run_time=seconds,
        rate_func=linear,
    )
    scene.remove(marker, trail)


def _trace_paths(
    scene: Scene,
    paths: tuple[VMobject, ...],
    seconds: float,
    color: str,
) -> None:
    """Animate independent FFT branches simultaneously, preserving their geometry."""
    markers = [
        Dot(path.point_from_proportion(0.0), radius=0.05, color=color)
        for path in paths
    ]
    trails = [
        TracedPath(
            marker.get_center,
            dissipating_time=1.8,
            stroke_color=color,
            stroke_width=2.2,
        )
        for marker in markers
    ]
    scene.add(*markers, *trails)
    scene.play(
        *[
            MoveAlongPath(marker, path, rate_func=linear)
            for marker, path in zip(markers, paths, strict=True)
        ],
        run_time=seconds,
        rate_func=linear,
    )
    scene.remove(*markers, *trails)


INTERLUDE_SPECS = (
    ("D01FourierPartialSums", "demonstration", 48.0),
    ("D02FftButterfly", "demonstration", 48.0),
    ("D03PoleCrossing", "demonstration", 48.0),
    ("D04DispersiveWavePacket", "demonstration", 48.0),
    ("D05ProgressiveReconstruction", "demonstration", 48.0),
    ("T01HeatToHilbert", "transition", 10.0),
    ("T02HilbertToContinuousFourier", "transition", 10.0),
    ("T03LtiToResidues", "transition", 10.0),
    ("T04ResiduesToSampling", "transition", 10.0),
    ("T05SamplingToFft", "transition", 10.0),
    ("T06FftToContour", "transition", 10.0),
    ("T07ContourToZPlane", "transition", 10.0),
    ("T08FiltersToPowerSystems", "transition", 10.0),
    ("T09PowerToBiosignals", "transition", 10.0),
    ("T10ImagingToDispersiveWaves", "transition", 10.0),
    ("T11DispersiveWavesToUncertainty", "transition", 10.0),
    ("T12UncertaintyToUnifiedOrbit", "transition", 10.0),
)


class _EquationBridge(Scene):
    """Ten-second mathematical bridge with a continuous visual transformation."""

    LEFT_FORMULA = r"\sum_{n=1}^{N} b_n\sin(n\omega_0t)"
    RIGHT_FORMULA = r"\mathcal{F}\{x(t)\}=X(\omega)"

    def construct(self) -> None:
        self.camera.background_color = BACKGROUND
        left = MathTex(self.LEFT_FORMULA, color=WHITE, font_size=42)
        right = MathTex(self.RIGHT_FORMULA, color=WHITE, font_size=42)
        left.scale_to_fit_width(11.5)
        right.scale_to_fit_width(11.5)
        self.play(FadeIn(left), run_time=1.0)
        self.wait(1.0)
        self.play(Transform(left, right), run_time=5.0)
        self.wait(2.0)
        self.play(FadeOut(left), run_time=1.0)


class T01HeatToHilbert(_EquationBridge):
    LEFT_FORMULA = (
        r"u(x,t)=\sum_{n=1}^{\infty}b_n"
        r"\sin\!\left(\frac{n\pi x}{L}\right)e^{-\alpha n^2t}"
    )
    RIGHT_FORMULA = r"\langle f,g\rangle=\int_a^b f(x)\overline{g(x)}\,dx"


class T02HilbertToContinuousFourier(_EquationBridge):
    LEFT_FORMULA = r"f_N=\sum_{k=-N}^{N}c_ke^{jk\omega_0t}"
    RIGHT_FORMULA = r"F(\omega)=\int_{-\infty}^{\infty}f(t)e^{-j\omega t}\,dt"


class T03LtiToResidues(_EquationBridge):
    LEFT_FORMULA = r"y(t)=h(t)*x(t)"
    RIGHT_FORMULA = r"f(z)=\sum_{k=1}^{m}\frac{a_{-k}}{(z-z_0)^k}+g(z)"


class T04ResiduesToSampling(_EquationBridge):
    LEFT_FORMULA = r"\oint_{\Gamma}f(z)\,dz=2\pi j\sum_k\operatorname{Res}(f,z_k)"
    RIGHT_FORMULA = r"X_s(f)=f_s\sum_{k=-\infty}^{\infty}X(f-kf_s)"


class T05SamplingToFft(_EquationBridge):
    LEFT_FORMULA = r"f_a=|f-kf_s|,\qquad f_a\leq\frac{f_s}{2}"
    RIGHT_FORMULA = r"X_N[k]=E_N[k]+W_N^kO_N[k]"


class T06FftToContour(_EquationBridge):
    LEFT_FORMULA = r"X[k]=\sum_{n=0}^{N-1}x[n]e^{-j2\pi kn/N}"
    RIGHT_FORMULA = r"z(s)=\sum_{k=-K}^{K}c_ke^{jk\omega s}"


class T07ContourToZPlane(_EquationBridge):
    LEFT_FORMULA = r"z(s)=\sum_{k=-K}^{K}c_ke^{jk\omega s}"
    RIGHT_FORMULA = r"z=e^{sT_s},\qquad s=j\omega\Rightarrow |z|=1"


class T08FiltersToPowerSystems(_EquationBridge):
    LEFT_FORMULA = r"H(e^{j\Omega})=\frac{B(e^{j\Omega})}{A(e^{j\Omega})}"
    RIGHT_FORMULA = r"S=P+jQ,\qquad P=VI\cos\varphi"


class T09PowerToBiosignals(_EquationBridge):
    LEFT_FORMULA = r"\mathbf{S}=(S_0,S_1,S_2,S_3)"
    RIGHT_FORMULA = r"x(t)=A\cos(2\pi f_{\mathrm{SSVEP}}t+\phi)"


class T10ImagingToDispersiveWaves(_EquationBridge):
    LEFT_FORMULA = r"K(\mathbf{k})=|K(\mathbf{k})|e^{j\phi(\mathbf{k})}"
    RIGHT_FORMULA = r"\omega^2=gk\tanh(kh)"


class T11DispersiveWavesToUncertainty(_EquationBridge):
    LEFT_FORMULA = r"\omega(k)=\sqrt{c^2k^2+\beta k^4}"
    RIGHT_FORMULA = r"\sigma_t\sigma_\omega\geq\frac{1}{2}"


class T12UncertaintyToUnifiedOrbit(_EquationBridge):
    LEFT_FORMULA = r"\sigma_t\sigma_\omega\geq\frac{1}{2}"
    RIGHT_FORMULA = r"z(t)=A(t)e^{j\phi(t)},\qquad \dot{\phi}(t)=\omega(t)"


class D01FourierPartialSums(Scene):
    """Forty-eight-second progressive Fourier partial-sum demonstration."""

    def construct(self) -> None:
        self.camera.background_color = BACKGROUND
        axes = Axes(
            x_range=[-np.pi, np.pi, np.pi / 2],
            y_range=[-1.5, 1.5, 1],
            x_length=10,
            y_length=4.2,
            axis_config={"color": BLUE_C},
        )
        formula = MathTex(
            r"S_N(x)=\frac{4}{\pi}\sum_{m=0}^{N-1}"
            r"\frac{\sin((2m+1)x)}{2m+1}",
            color=WHITE,
            font_size=32,
        ).to_edge(UP)

        def partial_sum(x: float, terms: int) -> float:
            return float(
                4.0
                / np.pi
                * sum(
                    np.sin((2 * index + 1) * x) / (2 * index + 1)
                    for index in range(terms)
                )
            )

        self.play(Create(axes), FadeIn(formula), run_time=3.0)
        curve = axes.plot(
            lambda x: partial_sum(x, 1),
            x_range=[-np.pi, np.pi],
            color=TEAL_C,
        )
        self.play(Create(curve), run_time=3.0)
        for terms in (3, 7, 15, 31):
            next_curve = axes.plot(
                lambda x, count=terms: partial_sum(x, count),
                x_range=[-np.pi, np.pi],
                color=TEAL_C,
            )
            self.play(Transform(curve, next_curve), run_time=8.0)
        _trace_path(self, curve, 10.0, YELLOW_C)


class D02FftButterfly(Scene):
    """Forty-eight-second 8-point Cooley-Tukey butterfly demonstration."""

    def construct(self) -> None:
        self.camera.background_color = BACKGROUND
        formula = MathTex(
            r"X_N[k]=E_N[k]+W_N^kO_N[k]",
            color=WHITE,
            font_size=38,
        ).to_edge(UP)

        y_values = np.linspace(1.4, -1.4, 8)
        columns = [
            [
                Dot(np.array([-5.1 + 3.4 * column, y, 0]), radius=0.055)
                for y in y_values
            ]
            for column in range(4)
        ]
        self.play(FadeIn(formula), FadeIn(VGroup(*columns[0])), run_time=3.0)
        stage_paths: list[tuple[VMobject, ...]] = []

        for stage, shift in enumerate((1, 2, 4)):
            edges = VGroup()
            for index in range(8):
                targets = {index, index ^ shift}
                for target in targets:
                    edges.add(
                        Line(
                            columns[stage][index].get_center(),
                            columns[stage + 1][target].get_center(),
                            color=YELLOW_C if target != index else GREEN_C,
                            stroke_width=1.8,
                        )
                    )
            self.play(
                Create(edges),
                FadeIn(VGroup(*columns[stage + 1])),
                run_time=2.0,
            )
            selected = tuple(edges[index] for index in (0, 2, 4))
            stage_paths.append(selected)
            _trace_path(self, selected[0], 5.0, YELLOW_C)

        for paths in stage_paths:
            _trace_paths(self, paths, 8.0, GREEN_C)


class D03PoleCrossing(Scene):
    """Forty-eight-second pole motion through the unit-circle stability boundary."""

    def construct(self) -> None:
        self.camera.background_color = BACKGROUND
        plane = ComplexPlane(
            x_range=[-1.6, 1.6, 0.5],
            y_range=[-1.6, 1.6, 0.5],
            x_length=6.0,
            y_length=6.0,
            background_line_style={"stroke_color": BLUE_C, "stroke_opacity": 0.4},
        )
        center = plane.n2p(0 + 0j)
        radius = float(np.linalg.norm(plane.n2p(1 + 0j) - center))
        boundary = Circle(radius=radius, color=TEAL_C, stroke_width=3).move_to(
            center
        )
        pole = Dot(plane.n2p(0.65 + 0j), color=YELLOW_C, radius=0.09)
        formula = MathTex(r"|z|=1", color=WHITE, font_size=40).to_edge(UP)
        self.play(
            Create(plane),
            Create(boundary),
            FadeIn(pole),
            FadeIn(formula),
            run_time=4.0,
        )
        self.play(pole.animate.move_to(plane.n2p(0.95 + 0j)), run_time=16.0)
        self.play(pole.animate.move_to(plane.n2p(1.05 + 0j)), run_time=2.0)
        self.play(pole.animate.move_to(plane.n2p(1.25 + 0j)), run_time=16.0)
        exterior_orbit = Circle(radius=1.25 * radius, color=YELLOW_C, stroke_opacity=0.35)
        exterior_orbit.move_to(center)
        self.add(exterior_orbit)
        _trace_path(self, exterior_orbit, 10.0, YELLOW_C)


class D04DispersiveWavePacket(Scene):
    """Forty-eight-second wave-packet evolution under changing dispersion."""

    def construct(self) -> None:
        self.camera.background_color = BACKGROUND
        axes = Axes(
            x_range=[-5, 5, 1],
            y_range=[-1.1, 1.1, 0.5],
            x_length=10,
            y_length=4.0,
            axis_config={"color": BLUE_C},
        )
        formula = MathTex(
            r"\psi(x,t)=A(x,t)e^{j\theta(x,t)}",
            color=WHITE,
            font_size=38,
        ).to_edge(UP)

        def packet(x: float, center: float, width: float, phase: float) -> float:
            envelope = np.exp(-0.5 * ((x - center) / width) ** 2)
            return float(envelope * np.cos(5.0 * x - phase))

        states = (
            (0.0, 0.7, 0.0),
            (0.8, 0.85, 0.8),
            (1.6, 1.0, 1.6),
            (2.4, 1.2, 2.4),
            (3.2, 1.4, 3.2),
        )
        self.play(Create(axes), FadeIn(formula), run_time=3.0)
        center, width, phase = states[0]
        curve = axes.plot(
            lambda x: packet(x, center, width, phase),
            x_range=[-5, 5],
            color=TEAL_C,
        )
        self.play(Create(curve), run_time=3.0)
        for center, width, phase in states[1:]:
            next_curve = axes.plot(
                lambda x, c=center, w=width, p=phase: packet(x, c, w, p),
                x_range=[-5, 5],
                color=TEAL_C,
            )
            self.play(Transform(curve, next_curve), run_time=8.0)
        _trace_path(self, curve, 10.0, YELLOW_C)


class D05ProgressiveReconstruction(Scene):
    """Forty-eight-second Lissajous → Fourier vectors → signals → slider-crank study."""

    def construct(self) -> None:
        self.camera.background_color = BACKGROUND
        amplitude_x, amplitude_y = 1.0, 0.78
        frequency_x, frequency_y = 3, 2
        phase_x, phase_y = np.pi / 4.0, 0.13
        coefficients = lissajous_fourier_coefficients(
            amplitude_x=amplitude_x,
            amplitude_y=amplitude_y,
            frequency_x=frequency_x,
            frequency_y=frequency_y,
            phase_x=phase_x,
            phase_y=phase_y,
        )
        harmonics = tuple(sorted(coefficients, key=lambda k: (abs(k), k < 0)))
        parameters = np.linspace(0.0, 1.0, 1600, endpoint=False)
        contour_values = lissajous_curve(
            parameters,
            amplitude_x=amplitude_x,
            amplitude_y=amplitude_y,
            frequency_x=frequency_x,
            frequency_y=frequency_y,
            phase_x=phase_x,
            phase_y=phase_y,
        )

        title = MathTex(
            r"\text{LISSAJOUS}\;\longleftrightarrow\;\text{FOURIER}\;\longleftrightarrow\;\text{TIEMPO}",
            color=WHITE,
            font_size=34,
        ).to_edge(UP, buff=0.28)
        plane_axes = Axes(
            x_range=[-1.4, 1.4, 0.7],
            y_range=[-1.2, 1.2, 0.6],
            x_length=4.35,
            y_length=4.0,
            tips=False,
            axis_config={"color": BLUE_C, "stroke_width": 1.0, "include_numbers": False},
        ).move_to([-3.35, 0.35, 0])
        contour_points = [
            plane_axes.c2p(float(value.real), float(value.imag))
            for value in contour_values
        ]
        contour_points.append(contour_points[0])
        contour = VMobject()
        contour.set_points_as_corners(contour_points)
        contour.set_stroke(color=TEAL_C, width=2.4, opacity=0.30)

        phase = ValueTracker(0.0)

        def current_contour_point() -> complex:
            return complex(
                lissajous_curve(
                    np.asarray([phase.get_value() % 1.0]),
                    amplitude_x=amplitude_x,
                    amplitude_y=amplitude_y,
                    frequency_x=frequency_x,
                    frequency_y=frequency_y,
                    phase_x=phase_x,
                    phase_y=phase_y,
                )[0]
            )

        moving_point = always_redraw(
            lambda: Dot(
                plane_axes.c2p(
                    float(current_contour_point().real),
                    float(current_contour_point().imag),
                ),
                radius=0.045,
                color=WHITE,
            )
        )
        vector_chain = always_redraw(
            lambda: build_vector_only_phasor_chain(
                plane_axes,
                [
                    coefficients[k]
                    * np.exp(2j * np.pi * k * (phase.get_value() % 1.0))
                    for k in harmonics
                ],
                harmonics=harmonics,
                width=1.65,
                opacity=0.92,
                max_vectors=32,
            )
        )
        formula = MathTex(
            r"z(\tau)=A_x\cos(2\pi p\tau+\phi_x)"
            r"+jA_y\sin(2\pi q\tau+\phi_y)",
            color=WHITE,
            font_size=29,
        ).scale(0.75).move_to([-3.25, -2.55, 0])

        self.play(Create(plane_axes), FadeIn(title), FadeIn(formula), run_time=4.0)
        self.play(Create(contour), run_time=5.0)
        self.add(moving_point)
        self.play(
            Create(vector_chain),
            phase.animate.set_value(1.0),
            run_time=10.0,
            rate_func=linear,
        )

        time_axes = Axes(
            x_range=[0.0, 1.0, 0.25],
            y_range=[-1.1, 1.1, 0.55],
            x_length=5.05,
            y_length=1.85,
            tips=False,
            axis_config={"color": BLUE_C, "stroke_width": 0.9, "include_numbers": False},
        ).move_to([3.25, 1.45, 0])
        x_projection = VMobject()
        x_projection.set_points_as_corners(
            [
                time_axes.c2p(float(t), float(value))
                for t, value in zip(parameters, contour_values.real, strict=True)
            ]
        )
        x_projection.set_stroke(color=YELLOW_C, width=2.0, opacity=0.95)
        y_projection = VMobject()
        y_projection.set_points_as_corners(
            [
                time_axes.c2p(float(t), float(value))
                for t, value in zip(parameters, contour_values.imag, strict=True)
            ]
        )
        y_projection.set_stroke(color=GREEN_C, width=2.0, opacity=0.95)
        projection_formula = MathTex(
            r"x(\tau)=\Re z(\tau),\qquad y(\tau)=\Im z(\tau)",
            color=WHITE,
            font_size=25,
        ).scale(0.75).move_to([3.25, 2.65, 0])
        time_cursor = always_redraw(
            lambda: VGroup(
                Line(
                    time_axes.c2p(phase.get_value() % 1.0, -1.1),
                    time_axes.c2p(phase.get_value() % 1.0, 1.1),
                    color=WHITE,
                    stroke_width=1.0,
                ).set_opacity(0.65),
                Dot(
                    time_axes.c2p(
                        phase.get_value() % 1.0,
                        float(current_contour_point().real),
                    ),
                    radius=0.035,
                    color=YELLOW_C,
                ),
                Dot(
                    time_axes.c2p(
                        phase.get_value() % 1.0,
                        float(current_contour_point().imag),
                    ),
                    radius=0.035,
                    color=GREEN_C,
                ),
            )
        )
        self.play(
            Create(time_axes),
            Create(x_projection),
            Create(y_projection),
            FadeIn(projection_formula),
            run_time=5.0,
        )
        self.add(time_cursor)
        self.play(
            phase.animate.set_value(2.0),
            run_time=8.0,
            rate_func=linear,
        )

        crank_center = np.array([2.45, -2.15, 0.0])
        crank_radius = 0.48
        rod_length = 1.55
        rail = Line(
            crank_center + np.array([0.30, -0.34, 0.0]),
            crank_center + np.array([2.10, -0.34, 0.0]),
            color=BLUE_C,
            stroke_width=1.5,
        )
        rotor_center = Dot(crank_center, radius=0.045, color=WHITE)

        def crank_pin() -> np.ndarray:
            angle = 2.0 * np.pi * (phase.get_value() % 1.0)
            return crank_center + crank_radius * np.array(
                [np.cos(angle), np.sin(angle), 0.0]
            )

        def slider_pin() -> np.ndarray:
            angle = 2.0 * np.pi * (phase.get_value() % 1.0)
            displacement = crank_slider_displacement(
                angle,
                crank_radius=crank_radius,
                rod_length=rod_length,
            )
            return crank_center + np.array([float(displacement), 0.0, 0.0])

        crank = always_redraw(
            lambda: Line(
                crank_center,
                crank_pin(),
                color=YELLOW_C,
                stroke_width=2.4,
            )
        )
        connecting_rod = always_redraw(
            lambda: Line(
                crank_pin(),
                slider_pin(),
                color=GREEN_C,
                stroke_width=2.4,
            )
        )
        slider = always_redraw(
            lambda: Rectangle(
                width=0.38,
                height=0.28,
                stroke_color=WHITE,
                stroke_width=1.0,
                fill_color=WHITE,
                fill_opacity=0.12,
            ).move_to(slider_pin())
        )
        crank_pin_marker = always_redraw(
            lambda: Dot(crank_pin(), radius=0.04, color=YELLOW_C)
        )
        piston_formula = MathTex(
            r"x_p(\theta)=r\cos\theta+\sqrt{\ell^2-r^2\sin^2\theta}",
            color=WHITE,
            font_size=26,
        ).scale(0.7).move_to([3.65, -3.25, 0])
        self.play(
            Create(rail),
            FadeIn(rotor_center),
            FadeIn(piston_formula),
            run_time=3.0,
        )
        self.add(crank, connecting_rod, slider, crank_pin_marker)
        self.play(
            phase.animate.set_value(3.0),
            run_time=10.0,
            rate_func=linear,
        )
        self.wait(3.0)
