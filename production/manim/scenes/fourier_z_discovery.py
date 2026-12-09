"""Twelve-scene discovery film for the EE-410 Fourier/Z-transform corpus.

The script is treated as the scientific and narrative specification. Visual
abstractions are labelled as such in the production manifest where the supplied
script does not contain the underlying numerical or geographic data.
"""

from __future__ import annotations

import os
from pathlib import Path

import numpy as np
from manim import (
    DEGREES,
    DOWN,
    LEFT,
    ORIGIN,
    RESAMPLING_ALGORITHMS,
    RIGHT,
    UP,
    Arrow,
    Axes,
    Circle,
    ComplexPlane,
    Create,
    DashedLine,
    Dot,
    Ellipse,
    FadeIn,
    FadeOut,
    Group,
    ImageMobject,
    LaggedStart,
    Line,
    MathTex,
    MovingCameraScene,
    Rectangle,
    Sphere,
    Surface,
    SVGMobject,
    ThreeDScene,
    Transform,
    ValueTracker,
    VGroup,
    VMobject,
    Write,
    always_redraw,
    linear,
    smooth,
)
from scipy.interpolate import RegularGridInterpolator
from scipy.signal import stft

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy
from dft_studio.cinema.fourier_z_discovery import (
    build_dpss_model,
    build_graph_fourier_model,
    build_kspace_model,
    build_maf_model,
    build_nautilus_fourier_model,
    build_quaternion_stokes_model,
    build_unitary_dft_model,
)
from dft_studio.mathematics.complex_domain import ComplexPlaneGrid
from dft_studio.mathematics.complex_projection import complex_projection_frame
from dft_studio.mathematics.gibbs import GibbsPhenomenon

BG = "#070B13"
INK = "#EEF3F7"
MUTED = "#8C9BAF"
CYAN = "#58D7E5"
AMBER = "#F1B866"
VIOLET = "#A99CEB"
BLUE = "#668FEA"
RED = "#EF6A70"
GREEN = "#7FD4A6"
PREVIEW = os.environ.get("DFT_STUDIO_DISCOVERY_PREVIEW", "0") == "1"


def _rt(seconds: float) -> float:
    return max(0.18, seconds * 0.06) if PREVIEW else seconds


def _root() -> Path:
    return Path(__file__).resolve().parents[3]


def _curve(points: np.ndarray, color: str = CYAN, width: float = 2.8) -> VMobject:
    values = np.asarray(points, dtype=np.float64)
    if values.ndim != 2 or values.shape[1] != 3 or values.shape[0] < 2:
        raise ValueError("A scene curve requires an (n, 3) point array.")
    result = VMobject()
    result.set_points_smoothly(values)
    result.set_stroke(color=color, width=width)
    return result


def _complex_curve(
    values: np.ndarray,
    *,
    scale: float = 2.4,
    color: str = CYAN,
    y_sign: float = -1.0,
) -> VMobject:
    samples = np.asarray(values, dtype=np.complex128)
    points = np.column_stack(
        (
            scale * samples.real,
            y_sign * scale * samples.imag,
            np.zeros(samples.size, dtype=np.float64),
        )
    )
    return _curve(points, color=color)


def _phase_rgb(values: np.ndarray) -> np.ndarray:
    phase = (np.angle(np.asarray(values, dtype=np.complex128)) + np.pi) / (2.0 * np.pi)
    hue = 2.0 * np.pi * phase
    brightness = np.ones_like(hue)
    red = brightness * (0.5 + 0.5 * np.cos(hue))
    green = brightness * (0.5 + 0.5 * np.cos(hue - 2.0 * np.pi / 3.0))
    blue = brightness * (0.5 + 0.5 * np.cos(hue + 2.0 * np.pi / 3.0))
    rgb = np.stack((red, green, blue), axis=-1)
    return np.asarray(np.clip(rgb * 255.0, 0.0, 255.0), dtype=np.uint8)


def _heat_rgb(values: np.ndarray) -> np.ndarray:
    data = np.asarray(values, dtype=np.float64)
    finite = np.isfinite(data)
    if not np.any(finite):
        raise ValueError("Cannot render a heat map without finite values.")
    low = float(np.min(data[finite]))
    high = float(np.max(data[finite]))
    scaled = np.zeros_like(data) if high <= low else np.clip((data - low) / (high - low), 0.0, 1.0)
    red = np.clip(1.7 * scaled - 0.25, 0.0, 1.0)
    green = np.clip(1.35 - 1.55 * np.abs(scaled - 0.58), 0.0, 1.0)
    blue = np.clip(1.0 - 1.35 * scaled, 0.0, 1.0)
    return np.asarray(np.stack((red, green, blue), axis=-1) * 255.0, dtype=np.uint8)


def _surface_from_grid(
    x_values: np.ndarray,
    y_values: np.ndarray,
    heights: np.ndarray,
    *,
    scale_z: float = 0.35,
    resolution: tuple[int, int] = (32, 32),
) -> Surface:
    x_axis = np.asarray(x_values, dtype=np.float64)
    y_axis = np.asarray(y_values, dtype=np.float64)
    z_values = np.asarray(heights, dtype=np.float64)
    if z_values.shape != (y_axis.size, x_axis.size):
        raise ValueError("Surface height array must have shape (len(y), len(x)).")
    z_values = np.nan_to_num(z_values, nan=0.0, posinf=0.0, neginf=0.0)
    interpolator = RegularGridInterpolator(
        (y_axis, x_axis),
        z_values,
        bounds_error=False,
        fill_value=None,
    )

    def point(u: float, v: float) -> np.ndarray:
        x = x_axis[0] + float(u) * (x_axis[-1] - x_axis[0])
        y = y_axis[0] + float(v) * (y_axis[-1] - y_axis[0])
        height = float(interpolator(np.asarray([[y, x]]))[0])
        return np.asarray([x, y, scale_z * height], dtype=np.float64)

    return Surface(
        point,
        u_range=[0.0, 1.0],
        v_range=[0.0, 1.0],
        resolution=resolution,
        checkerboard_colors=False,
        fill_opacity=0.92,
        stroke_color="#111A2B",
        stroke_width=0.12,
    )


class DiscoveryScene(ThreeDScene):
    """Shared typographic and temporal system for the twelve-scene film."""

    def setup(self) -> None:
        super().setup()
        self.camera.background_color = BG

    def formula(self, *expressions: str, font_size: float = 39) -> VGroup:
        lines = VGroup(
            *(MathTex(expression, font_size=font_size, color=INK) for expression in expressions)
        )
        for line in lines:
            if line.width > 12.25:
                line.scale_to_fit_width(12.25)
        lines.arrange(DOWN, buff=0.12)
        lines.to_edge(DOWN, buff=0.25)
        self.add_fixed_in_frame_mobjects(lines)
        return lines

    def remove_formula(self, group: VGroup) -> None:
        self.play(FadeOut(group), run_time=_rt(0.45))
        self.remove_fixed_in_frame_mobjects(group)

    def pause(self, seconds: float) -> None:
        self.wait(_rt(seconds))


class S01NautilusContour(DiscoveryScene):
    """A 2-D biological outline reveals why arclength is the useful parameter."""

    def construct(self) -> None:
        sample_count = 1024 if PREVIEW else 2048
        model = build_nautilus_fourier_model(sample_count=sample_count)
        svg_path = _root() / "assets/digital-twin/nautilus/nautilus_outer_silhouette_v3.svg"
        source = SVGMobject(str(svg_path)).set_stroke(color="#B8C4D3", width=1.4, opacity=0.48)
        source.scale_to_fit_width(6.3).move_to(UP * 0.28)
        source.set_fill(opacity=0.0)
        self.play(Create(source), run_time=_rt(5.0))

        # Fit the sampled Fourier contour to the SVG using one isotropic scale
        # and one translation, both derived from their geometric bounding boxes.
        samples_xy = np.column_stack((model.samples.real, -model.samples.imag))
        sample_min = samples_xy.min(axis=0)
        sample_max = samples_xy.max(axis=0)
        sample_dimensions = sample_max - sample_min
        source_dimensions = np.array([source.width, source.height], dtype=np.float64)
        if np.any(sample_dimensions <= np.finfo(np.float64).eps):
            raise ValueError("The sampled Nautilus contour has a degenerate bounding box.")

        # Least-squares isotropic fit: argmin_a ||a*d_sample - d_source||_2^2.
        contour_scale = float(
            np.dot(source_dimensions, sample_dimensions)
            / np.dot(sample_dimensions, sample_dimensions)
        )
        sample_bbox_center = np.array(
            [
                0.5 * (sample_min[0] + sample_max[0]),
                0.5 * (sample_min[1] + sample_max[1]),
                0.0,
            ],
            dtype=np.float64,
        )
        contour_shift = source.get_center() - contour_scale * sample_bbox_center

        reconstructed = _complex_curve(
            model.reconstructions[1],
            scale=contour_scale,
            color=AMBER,
        ).shift(contour_shift)
        formula = self.formula(
            r"z(s)=x(s)+iy(s),\qquad |z'(s)|=1",
            r"c_k=\frac{1}{N}\sum_{n=0}^{N-1}z[n]e^{-i2\pi kn/N}",
            r"\kappa(s)=\operatorname{Im}(\overline{z'(s)}z''(s))",
            font_size=33,
        )
        self.play(Create(reconstructed), Write(formula), run_time=_rt(4.0))
        for order in (3, 9, 32, 256):
            target = _complex_curve(
                model.reconstructions[order],
                scale=contour_scale,
                color=AMBER,
            ).shift(contour_shift)
            self.play(
                Transform(reconstructed, target),
                run_time=_rt(5.0),
                rate_func=smooth,
            )
            self.pause(2.0)
        rmse = model.rmse[256]
        residual = MathTex(
            rf"\operatorname{{RMSE}}(256)={rmse:.2e}",
            font_size=33,
            color=GREEN,
        ).to_edge(UP, buff=0.32)
        self.add_fixed_in_frame_mobjects(residual)
        self.play(FadeIn(residual), run_time=_rt(1.0))
        self.pause(4.0)

        arclength_parameter = ValueTracker(0.0)
        contour_marker = Dot(
            reconstructed.point_from_proportion(0.0),
            color=GREEN,
            radius=0.075,
        )
        contour_marker.add_updater(
            lambda marker: marker.move_to(
                reconstructed.point_from_proportion(arclength_parameter.get_value())
            )
        )
        self.add(contour_marker)
        sweep_seconds = 182.55 / 4.0
        for endpoint in (1.0, 0.0, 1.0, 0.0):
            self.play(
                arclength_parameter.animate.set_value(endpoint),
                run_time=_rt(sweep_seconds),
                rate_func=linear,
            )
        contour_marker.clear_updaters()
        self.remove_formula(formula)
        self.play(
            FadeOut(Group(source, reconstructed, residual, contour_marker)),
            run_time=_rt(2.0),
        )


class S02GibbsProjection(DiscoveryScene):
    """L2 energy convergence coexists with a persistent local Gibbs overshoot."""

    def construct(self) -> None:
        phenomenon = GibbsPhenomenon(amplitude=1.0)
        x_values = np.linspace(-np.pi, np.pi, 1401)
        axes = Axes(
            x_range=[-np.pi, np.pi, np.pi / 2],
            y_range=[-1.35, 1.35, 0.5],
            x_length=10.7,
            y_length=3.8,
            tips=False,
            axis_config={"color": MUTED, "stroke_width": 1.2},
        ).shift(UP * 0.98)
        upper = axes.plot(lambda x: 1.0, x_range=[-np.pi, np.pi], color=MUTED, stroke_width=1.2)
        lower = axes.plot(lambda x: -1.0, x_range=[-np.pi, np.pi], color=MUTED, stroke_width=1.2)
        self.play(Create(axes), Create(upper), Create(lower), run_time=_rt(4.0))

        current = None
        for cutoff, color in ((3, AMBER), (15, CYAN), (101, VIOLET)):
            samples = phenomenon.partial_sum(x_values, cutoff)
            graph = axes.plot_line_graph(
                x_values=x_values,
                y_values=samples,
                add_vertex_dots=False,
                line_color=color,
                stroke_width=2.8,
            )
            if current is None:
                self.play(Create(graph), run_time=_rt(5.0))
            else:
                self.play(Transform(current, graph), run_time=_rt(5.0), rate_func=smooth)
            current = graph
            self.pause(2.0)

        overshoot = phenomenon.asymptotic_overshoot_fraction()
        formula = self.formula(
            r"\|x-S_N\|_{L^2}\longrightarrow0",
            rf"\lim_{{N\to\infty}}\frac{{\Delta_{{\max}}}}{{\Delta}}={overshoot:.6f}",
            r"\limsup_{N\to\infty}\|x-S_N\|_{L^\infty}>0",
            r"\int_{\mathbb R}|x(t)|^2dt=\frac{1}{2\pi}\int_{\mathbb R}|X(\omega)|^2d\omega",
            font_size=26,
        )
        self.play(Write(formula), run_time=_rt(3.0))
        self.pause(7.0)

        refinement_seconds = 119.05 / 4.0
        for cutoff in (201, 301, 401, 101):
            refined_samples = phenomenon.partial_sum(x_values, cutoff)
            refined_graph = axes.plot_line_graph(
                x_values=x_values,
                y_values=refined_samples,
                add_vertex_dots=False,
                line_color=VIOLET if cutoff != 101 else CYAN,
                stroke_width=2.8,
            )
            self.play(
                Transform(current, refined_graph),
                run_time=_rt(refinement_seconds),
                rate_func=smooth,
            )
        self.remove_formula(formula)
        self.play(FadeOut(Group(axes, upper, lower, current)), run_time=_rt(1.5))


class S03CauchyLaurentResidues(DiscoveryScene):
    """Complex analyticity turns contour deformation into a finite residue sum."""

    def construct(self) -> None:
        torch = get_torch()
        device = get_device()
        x = torch.linspace(-2.3, 2.3, 160, dtype=torch.float64, device=device)
        y = torch.linspace(-2.0, 2.0, 128, dtype=torch.float64, device=device)
        xx, yy = torch.meshgrid(x, y, indexing="xy")
        z = torch.complex(xx, yy)
        field = 1.0 / ((z - 1j) * (z - 1.0 - 1j))
        field_np = np.asarray(to_numpy(field), dtype=np.complex128)
        phase_image = ImageMobject(_phase_rgb(field_np))
        phase_image.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        phase_image.set_width(6.0).move_to(LEFT * 2.6 + UP * 0.35)
        projection_grid = ComplexPlaneGrid(
            real_min=-1.5,
            real_max=1.5,
            imag_min=-1.25,
            imag_max=1.25,
            columns=80 if PREVIEW else 128,
            rows=64 if PREVIEW else 96,
        )
        projected_frame = complex_projection_frame(
            "complex_residues",
            projection_grid,
            0.35,
        )
        projected = projected_frame.projection3d
        coordinates = projected_frame.coordinates
        projection_x = coordinates.real[0, :]
        projection_y = coordinates.imag[:, 0]
        projection_interpolator = RegularGridInterpolator(
            (projection_y, projection_x),
            projected,
            bounds_error=False,
            fill_value=None,
        )

        def projected_point(u: float, v: float) -> np.ndarray:
            x_value = projection_x[0] + u * (projection_x[-1] - projection_x[0])
            y_value = projection_y[0] + v * (projection_y[-1] - projection_y[0])
            point = projection_interpolator(np.asarray([[y_value, x_value]]))[0]
            return 1.42 * point + np.asarray([2.9, 0.55, 0.0])

        projection_surface = Surface(
            projected_point,
            u_range=[0.0, 1.0],
            v_range=[0.0, 1.0],
            resolution=(28, 24),
            checkerboard_colors=False,
            fill_opacity=0.88,
            stroke_color="#10192A",
            stroke_width=0.12,
        )
        self.set_camera_orientation(phi=68 * DEGREES, theta=-48 * DEGREES, zoom=0.94)
        self.play(FadeIn(phase_image), Create(projection_surface), run_time=_rt(7.0))

        plane = (
            ComplexPlane(
                x_range=[-2.5, 2.5, 1.0],
                y_range=[-2.0, 2.0, 1.0],
                background_line_style={"stroke_opacity": 0.18},
            )
            .scale(0.88)
            .shift(LEFT * 2.6 + UP * 0.35)
        )
        poles = VGroup(
            Dot(plane.n2p(1j), color=RED, radius=0.075),
            Dot(plane.n2p(1.0 + 1j), color=RED, radius=0.075),
        )
        loops = VGroup(
            Circle(radius=0.30, color=AMBER).move_to(plane.n2p(1j)),
            Circle(radius=0.30, color=AMBER).move_to(plane.n2p(1.0 + 1j)),
        )
        contour = Circle(radius=1.72, color=GREEN).move_to(plane.n2p(0))
        formula = self.formula(
            r"u_x=v_y,\qquad u_y=-v_x",
            r"\oint_C F(z)\,dz=2\pi i\sum_k\operatorname{Res}(F,z_k)",
            r"\operatorname{Res}(F,z_k)=b_{-1}",
            r"\mathcal E_4(z)=(\Re z,\Im z,\Re X(z),\Im X(z))\in\mathbb R^4",
            r"\pi_3:\mathbb R^4\to\mathbb R^3",
            font_size=24,
        )
        self.add(plane, poles, loops, contour)
        self.play(Write(formula), Create(contour), run_time=_rt(3.0))
        self.play(
            contour.animate.scale(0.74).set_color(AMBER),
            run_time=_rt(6.0),
            rate_func=smooth,
        )
        self.pause(5.0)

        contour_parameter = ValueTracker(0.0)
        contour_marker = Dot(
            contour.point_from_proportion(0.0),
            color=GREEN,
            radius=0.085,
        )
        contour_marker.add_updater(
            lambda marker: marker.move_to(
                contour.point_from_proportion(contour_parameter.get_value())
            )
        )
        self.add(contour_marker)
        sweep_seconds = 178.55 / 4.0
        for endpoint in (1.0, 0.0, 1.0, 0.0):
            self.play(
                contour_parameter.animate.set_value(endpoint),
                run_time=_rt(sweep_seconds),
                rate_func=linear,
            )
        contour_marker.clear_updaters()
        self.remove_formula(formula)
        self.play(
            FadeOut(
                Group(
                    phase_image,
                    projection_surface,
                    plane,
                    poles,
                    loops,
                    contour,
                    contour_marker,
                )
            ),
            run_time=_rt(2.0),
        )


class S04SEMDrudeSpectralZones(DiscoveryScene):
    """Resonance poles and embedded spectral modes expose the limits of SEM."""

    def construct(self) -> None:
        self.set_camera_orientation(phi=0.01 * DEGREES, theta=-90 * DEGREES)
        axes = Axes(
            x_range=[-5, 5, 2],
            y_range=[-1.4, 1.4, 0.7],
            x_length=6.0,
            y_length=2.6,
            tips=False,
            axis_config={"color": MUTED},
        ).shift(LEFT * 3.1 + UP * 0.6)
        x = np.linspace(-5.0, 5.0, 700)
        gem = np.exp(-0.42 * x**2) * np.cos(5.5 * x)
        sem = gem * (1.0 - 0.22 * np.exp(-0.8 * x**2) * np.sin(15.0 * x))
        gem_curve = axes.plot_line_graph(
            x_values=x, y_values=gem, add_vertex_dots=False, line_color=CYAN
        )
        sem_curve = axes.plot_line_graph(
            x_values=x, y_values=sem, add_vertex_dots=False, line_color=RED
        )
        gem_label = MathTex(r"u_{\mathrm{GEM}}", color=CYAN, font_size=31).move_to(
            LEFT * 5.0 + UP * 2.0
        )
        sem_label = MathTex(r"u_{\mathrm{SEM}}", color=RED, font_size=31).move_to(
            LEFT * 2.2 + UP * 2.0
        )
        self.play(
            Create(axes),
            Create(gem_curve),
            Create(sem_curve),
            FadeIn(gem_label, sem_label),
            run_time=_rt(6.0),
        )

        zones = VGroup()
        zone_labels = (
            r"\Lambda_{dd}",
            r"\Lambda_{de}",
            r"\Lambda_{di}",
            r"\Lambda_{ei}",
            r"\Lambda_{ee}",
        )
        for index, label in enumerate(zone_labels):
            block = Rectangle(width=1.55, height=1.45)
            block.set_fill([BLUE, CYAN, VIOLET, AMBER, RED][index], opacity=0.24)
            block.set_stroke([BLUE, CYAN, VIOLET, AMBER, RED][index], width=1.4)
            block.move_to(RIGHT * (0.12 + 1.68 * index) + UP * 0.55)
            zones.add(block, MathTex(label, font_size=27).move_to(block.get_center()))
        self.play(LaggedStart(*(FadeIn(item) for item in zones), lag_ratio=0.12), run_time=_rt(4.0))
        omega_e = ValueTracker(1.25)
        omega_m = ValueTracker(0.9)
        mismatch = always_redraw(
            lambda: Line(
                RIGHT * 0.4 + DOWN * 1.55,
                RIGHT * (0.4 + 2.3 * abs(omega_e.get_value() - omega_m.get_value())) + DOWN * 1.55,
                color=RED,
                stroke_width=5,
            )
        )
        formula = self.formula(
            r"\varepsilon_\lambda^+=\varepsilon_0\!\left(1-\frac{\Omega_e^2}{\lambda^2}\right)",
            r"\mu_\lambda^+=\mu_0\!\left(1-\frac{\Omega_m^2}{\lambda^2}\right)",
            r"W_{k,\lambda}=\frac{\theta^-_{k,\lambda}}{\mu^-_\lambda}+\frac{\theta^+_{k,\lambda}}{\mu^+_\lambda}=0",
            r"\Omega_e\to\Omega_m\quad\Longrightarrow\quad\lambda=\pm\Omega_p",
            font_size=29,
        )
        self.add(mismatch)
        self.play(Write(formula), run_time=_rt(3.0))
        self.play(
            omega_e.animate.set_value(1.0),
            omega_m.animate.set_value(1.0),
            run_time=_rt(12.0),
            rate_func=smooth,
        )
        self.pause(5.0)

        def resonance_marker(tracker: ValueTracker, sign: float, color: str):
            return always_redraw(
                lambda: Line(
                    axes.c2p(sign * tracker.get_value(), -1.15),
                    axes.c2p(sign * tracker.get_value(), 1.15),
                    color=color,
                    stroke_width=2.2,
                )
            )

        resonance_markers = VGroup(
            resonance_marker(omega_e, 1.0, CYAN),
            resonance_marker(omega_e, -1.0, CYAN),
            resonance_marker(omega_m, 1.0, RED),
            resonance_marker(omega_m, -1.0, RED),
        )
        self.add(resonance_markers)

        sweep_seconds = 174.55 / 4.0
        for electric, magnetic in (
            (1.32, 0.68),
            (1.0, 1.0),
            (0.72, 1.28),
            (1.0, 1.0),
        ):
            self.play(
                omega_e.animate.set_value(electric),
                omega_m.animate.set_value(magnetic),
                run_time=_rt(sweep_seconds),
                rate_func=smooth,
            )
        self.remove_formula(formula)
        self.play(
            FadeOut(
                Group(
                    axes,
                    gem_curve,
                    sem_curve,
                    gem_label,
                    sem_label,
                    zones,
                    mismatch,
                    resonance_markers,
                )
            ),
            run_time=_rt(2.0),
        )


class S05MobiusDPSS(DiscoveryScene):
    """Slepian concentration connects sampling limits to Möbius invariance."""

    def construct(self) -> None:
        count = 1000
        model = build_dpss_model(sample_count=count, half_bandwidth=1.0 / 8.0)
        self.set_camera_orientation(phi=0.01 * DEGREES, theta=-90 * DEGREES)
        axes = Axes(
            x_range=[0, count, 200],
            y_range=[0, 1.08, 0.25],
            x_length=10.2,
            y_length=3.8,
            tips=False,
            axis_config={"color": MUTED},
        ).shift(UP * 0.4)
        graph = axes.plot_line_graph(
            x_values=np.arange(count),
            y_values=model.eigenvalues,
            add_vertex_dots=False,
            line_color=CYAN,
            stroke_width=2.6,
        )
        cutoff = int(round(model.effective_dimension))
        cliff = DashedLine(
            axes.c2p(cutoff, 0.0),
            axes.c2p(cutoff, 1.0),
            color=AMBER,
            stroke_width=2.0,
        )
        formula = self.formula(
            rf"2NW={2 * model.time_bandwidth:.0f}",
            rf"\sum_k\lambda_k={model.effective_dimension:.3f}",
            rf"\#\{{k:\epsilon<\lambda_k<1-\epsilon\}}={model.transition_count}",
            r"Z_k(\varphi(E),\varphi(F))=Z_k(E,F)",
            font_size=33,
        )
        self.play(Create(axes), Create(graph), Create(cliff), run_time=_rt(7.0))
        self.play(Write(formula), run_time=_rt(3.0))
        self.pause(8.0)
        self.remove_formula(formula)
        self.play(FadeOut(Group(axes, graph, cliff)), run_time=_rt(1.5))

        plane = ComplexPlane(
            x_range=[-2.4, 2.4, 1.0],
            y_range=[-1.8, 1.8, 1.0],
            background_line_style={"stroke_opacity": 0.22},
        ).scale(0.95)
        source_intervals = VGroup(
            Line(plane.n2p(-2.0), plane.n2p(-1.1), color=CYAN, stroke_width=7),
            Line(plane.n2p(0.9), plane.n2p(1.8), color=AMBER, stroke_width=7),
        )
        target_intervals = VGroup(
            Line(plane.n2p(-1.8), plane.n2p(-0.8), color=CYAN, stroke_width=7),
            Line(plane.n2p(0.8), plane.n2p(1.8), color=AMBER, stroke_width=7),
        )
        mobius_formula = self.formula(
            r"\varphi(z)=\frac{\beta_1z+\beta_2}{\beta_3z+\beta_4}",
            r"Z_k(E,F)=Z_k(\varphi(E),\varphi(F))",
            r"\varphi(E)=[-\alpha,-1],\quad\varphi(F)=[1,\alpha]",
            font_size=34,
        )
        self.play(Create(plane), FadeIn(source_intervals), run_time=_rt(3.0))
        self.play(
            Transform(source_intervals, target_intervals), Write(mobius_formula), run_time=_rt(8.0)
        )
        self.pause(5.0)

        interval_parameter = ValueTracker(0.0)
        left_marker = Dot(plane.n2p(-1.8), color=CYAN, radius=0.09)
        right_marker = Dot(plane.n2p(0.8), color=AMBER, radius=0.09)
        left_marker.add_updater(
            lambda marker: marker.move_to(plane.n2p(-1.8 + interval_parameter.get_value()))
        )
        right_marker.add_updater(
            lambda marker: marker.move_to(plane.n2p(0.8 + interval_parameter.get_value()))
        )
        self.add(left_marker, right_marker)

        sweep_seconds = 159.1 / 6.0
        for target in (1.0, 0.0, 1.0, 0.0, 1.0, 0.0):
            self.play(
                interval_parameter.animate.set_value(target),
                run_time=_rt(sweep_seconds),
                rate_func=linear,
            )
        left_marker.clear_updaters()
        right_marker.clear_updaters()
        self.remove_formula(mobius_formula)
        self.play(FadeOut(Group(plane, source_intervals)), run_time=_rt(1.5))


class S06DFTButterflies(DiscoveryScene):
    """The DFT as a unitary operator, FFT factorization and time-frequency geometry."""

    def construct(self) -> None:
        matrix, residual = build_unitary_dft_model(8)
        phase_image = ImageMobject(_phase_rgb(matrix))
        phase_image.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
        phase_image.set_width(3.25).move_to(LEFT * 4.1 + UP * 0.25)
        plane = (
            ComplexPlane(
                x_range=[-1.5, 1.5, 0.5],
                y_range=[-1.5, 1.5, 0.5],
                background_line_style={"stroke_opacity": 0.24},
            )
            .scale(0.78)
            .move_to(RIGHT * 3.65 + UP * 0.25)
        )
        origin = plane.n2p(0)
        radius = np.linalg.norm(plane.n2p(1 + 0j) - origin)
        unit_circle = Circle(radius=radius, color=MUTED).move_to(origin)
        roots = VGroup(
            *[
                Dot(plane.n2p(np.exp(-2j * np.pi * index / 8)), color=CYAN, radius=0.06)
                for index in range(8)
            ]
        )
        formula = self.formula(
            r"\mathbf U_N=\frac{1}{\sqrt N}\mathbf W_N",
            r"\mathbf U_N^H\mathbf U_N=\mathbf I_N",
            rf"\|\mathbf U_8^H\mathbf U_8-\mathbf I\|_F={residual:.1e}",
            r"z(\theta)=\rho e^{j\theta},\quad |z|=\rho,\quad\arg z=\theta",
            font_size=33,
        )
        self.play(FadeIn(phase_image), Create(plane), Create(unit_circle), run_time=_rt(5.0))
        self.play(LaggedStart(*(FadeIn(root) for root in roots), lag_ratio=0.1), run_time=_rt(3.0))
        self.play(Write(formula), run_time=_rt(3.0))
        phase_parameter = ValueTracker(0.0)
        modulus = ValueTracker(0.55)
        phasor = always_redraw(
            lambda: Arrow(
                origin,
                plane.n2p(modulus.get_value() * np.exp(2j * np.pi * phase_parameter.get_value())),
                buff=0,
                color=AMBER,
                stroke_width=4.2,
            )
        )
        phasor_tip = always_redraw(
            lambda: Dot(
                plane.n2p(modulus.get_value() * np.exp(2j * np.pi * phase_parameter.get_value())),
                color=GREEN,
                radius=0.075,
            )
        )
        self.add(phasor, phasor_tip)
        self.play(
            phase_parameter.animate.set_value(1.0),
            modulus.animate.set_value(1.2),
            run_time=_rt(5.0),
            rate_func=linear,
        )
        self.remove_formula(formula)
        self.play(
            FadeOut(Group(phase_image, plane, unit_circle, roots, phasor, phasor_tip)),
            run_time=_rt(1.5),
        )

        node_positions: dict[tuple[int, int], np.ndarray] = {}
        network = VGroup()
        for stage in range(4):
            x_coord = -4.5 + 3.0 * stage
            for node in range(8):
                y_coord = 2.0 - 0.57 * node
                node_positions[(stage, node)] = np.asarray([x_coord, y_coord, 0.0])
                network.add(Dot(node_positions[(stage, node)], color=AMBER, radius=0.055))
        edges = VGroup()
        for stage in range(3):
            span = 2**stage
            for block in range(0, 8, 2 * span):
                for offset in range(span):
                    first = block + offset
                    second = first + span
                    for source, target in (
                        (first, first),
                        (first, second),
                        (second, first),
                        (second, second),
                    ):
                        edges.add(
                            Line(
                                node_positions[(stage, source)],
                                node_positions[(stage + 1, target)],
                                color=CYAN if source == target else VIOLET,
                                stroke_width=1.15,
                                stroke_opacity=0.62,
                            )
                        )
        fft_formula = self.formula(
            r"X[k]=E[k]+W_N^kO[k]",
            r"X[k+N/2]=E[k]-W_N^kO[k]",
            r"\mathcal O(N^2)\longrightarrow\mathcal O(N\log_2N)",
            r"\Delta f=\frac{f_s}{N},\qquad f_k=\frac{kf_s}{N}",
            font_size=31,
        )
        self.play(Create(edges), FadeIn(network), run_time=_rt(7.0))
        self.play(Write(fft_formula), run_time=_rt(3.0))
        self.pause(7.0)

        pulses = VGroup(
            *[Dot(node_positions[(0, node)], color=GREEN, radius=0.085) for node in range(8)]
        )
        self.add(pulses)
        pulse_indices = list(range(8))
        pulse_sweep = (96.55 - 2.0) / 6.0
        for direction in (1, -1):
            stages = range(3) if direction > 0 else range(2, -1, -1)
            for stage in stages:
                next_indices = [index ^ (1 << stage) for index in pulse_indices]
                self.play(
                    *[
                        pulse.animate.move_to(
                            node_positions[(stage + 1 if direction > 0 else stage, next_index)]
                        )
                        for pulse, next_index in zip(pulses, next_indices, strict=True)
                    ],
                    run_time=_rt(pulse_sweep),
                    rate_func=linear,
                )
                pulse_indices = next_indices
        self.play(FadeOut(pulses), run_time=_rt(2.0))
        self.remove_formula(fft_formula)
        self.play(FadeOut(Group(edges, network)), run_time=_rt(1.5))

        # Short-time Fourier transform: a chirp exposes frequency as a function of time.
        sample_rate = 64.0
        sample_time = np.arange(0.0, 4.0, 1.0 / sample_rate)
        chirp_signal = np.cos(
            2.0 * np.pi * (3.0 * sample_time + 0.5 * 5.0 * sample_time**2)
        ) + 0.28 * np.cos(2.0 * np.pi * 17.0 * sample_time)
        frequencies, time_bins, spectrum = stft(
            chirp_signal,
            fs=sample_rate,
            window="hann",
            nperseg=32,
            noverlap=28,
            boundary=None,
            padded=False,
        )
        magnitude = np.abs(spectrum).T
        magnitude /= max(float(np.max(magnitude)), np.finfo(float).eps)
        phase_map = ImageMobject(_phase_rgb(spectrum))
        phase_map.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        phase_map.set_width(3.05).move_to(LEFT * 4.65 + UP * 2.25)
        phase_border = Rectangle(
            width=phase_map.width + 0.14,
            height=phase_map.height + 0.14,
            stroke_color=CYAN,
            stroke_width=1.1,
        ).move_to(phase_map.get_center())
        phase_label = MathTex(r"\arg X(t,f)", color=CYAN, font_size=24).next_to(
            phase_border, DOWN, buff=0.08
        )
        self.add_fixed_in_frame_mobjects(phase_map, phase_border, phase_label)

        def make_frequency_surface(frequency_coordinates: np.ndarray) -> Surface:
            result = _surface_from_grid(
                time_bins,
                frequency_coordinates,
                magnitude.T,
                scale_z=2.2,
                resolution=(32, 24),
            )
            result.set_fill(CYAN, opacity=0.78)
            result.set_stroke("#111A2B", opacity=0.34, width=0.08)
            return result.shift(LEFT * 1.75 + DOWN * 0.55)

        linear_frequency = frequencies / max(float(frequencies[-1]), 1.0) * 6.0
        logarithmic_frequency = (
            np.log1p(frequencies) / np.log1p(max(float(frequencies[-1]), 1.0)) * 6.0
        )
        doubled_sample_rate = frequencies / max(float(frequencies[-1]), 1.0) * 12.0
        surface = make_frequency_surface(linear_frequency)
        log_surface = make_frequency_surface(logarithmic_frequency)
        doubled_surface = make_frequency_surface(doubled_sample_rate)

        theorem_panel = Rectangle(
            width=4.45,
            height=3.9,
            stroke_color="#31445B",
            stroke_width=1.2,
            fill_color=BG,
            fill_opacity=0.96,
        ).move_to(RIGHT * 4.75 + DOWN * 0.08)
        theorem_lines = VGroup(
            MathTex(r"\mathrm{PARSEVAL}", color=AMBER, font_size=24),
            MathTex(r"\|\mathbf U_Nx\|_2^2=\|x\|_2^2", color=INK, font_size=22),
            MathTex(r"\mathrm{CORRIMIENTO}", color=AMBER, font_size=24),
            MathTex(
                r"\mathcal F_N\{x[(n-m)_N]\}[k]="
                r"e^{-j2\pi km/N}X[k]",
                color=INK,
                font_size=19,
            ),
            MathTex(r"\mathrm{CONVOLUCI\acute ON\ CIRCULAR}", color=AMBER, font_size=21),
            MathTex(
                r"\mathbf U_N(x\circledast_Ny)="
                r"\sqrt N(\mathbf U_Nx)\odot(\mathbf U_Ny)",
                color=INK,
                font_size=19,
            ),
        ).arrange(DOWN, buff=0.18)
        for line in theorem_lines:
            if line.width > 3.95:
                line.scale_to_fit_width(3.95)
        theorem_lines.move_to(theorem_panel.get_center())
        theorem_sidebar = VGroup(theorem_panel, theorem_lines)
        self.add_fixed_in_frame_mobjects(theorem_sidebar)

        frequency_header = MathTex(
            r"\mathcal S_x(t,f)=|X(t,f)|",
            color=INK,
            font_size=31,
        ).to_edge(UP, buff=0.28)
        self.add_fixed_in_frame_mobjects(frequency_header)
        self.play(
            FadeIn(phase_map, phase_border, phase_label),
            Write(frequency_header),
            run_time=_rt(6.0),
        )
        self.play(Create(surface), run_time=_rt(8.0))
        self.move_camera(
            phi=69 * DEGREES,
            theta=-48 * DEGREES,
            zoom=0.9,
            run_time=_rt(12.0),
            rate_func=smooth,
        )

        scale_caption = (
            MathTex(
                r"f_{\mathrm{lin}}=f",
                r"\qquad",
                r"f_{\log}=\log(1+f/f_0)",
                color=AMBER,
                font_size=26,
            )
            .arrange(RIGHT, buff=0.08)
            .to_edge(DOWN, buff=0.23)
        )
        self.add_fixed_in_frame_mobjects(scale_caption)
        self.move_camera(
            phi=58 * DEGREES,
            theta=-66 * DEGREES,
            zoom=0.84,
            run_time=_rt(17.0),
            rate_func=smooth,
            added_anims=[Transform(surface, log_surface)],
        )

        sample_rate_caption = (
            MathTex(
                r"f_s:64\,\mathrm{Hz}\longrightarrow128\,\mathrm{Hz}",
                r"\qquad",
                r"\Delta f=f_s/N",
                color=GREEN,
                font_size=27,
            )
            .arrange(RIGHT, buff=0.08)
            .to_edge(DOWN, buff=0.23)
        )
        self.play(
            Transform(surface, doubled_surface),
            Transform(scale_caption, sample_rate_caption),
            run_time=_rt(17.0),
            rate_func=smooth,
        )
        self.move_camera(
            phi=76 * DEGREES,
            theta=-32 * DEGREES,
            zoom=0.78,
            run_time=_rt(10.0),
            rate_func=smooth,
        )

        # The same complex STFT is a four-real-coordinate object; magnitude is a
        # 3-D projection and phase survives in the synchronized auxiliary view.
        projection_caption = (
            MathTex(
                r"(t,f,\Re X,\Im X)\in\mathbb R^4",
                r"\xrightarrow{\ \pi\ }",
                r"(t,f,|X|)\in\mathbb R^3",
                color=VIOLET,
                font_size=28,
            )
            .arrange(RIGHT, buff=0.10)
            .to_edge(DOWN, buff=0.23)
        )
        magnitude_image = ImageMobject(_heat_rgb(np.abs(spectrum)))
        magnitude_image.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        magnitude_image.set_width(6.0).move_to(LEFT * 1.25 + DOWN * 0.55)
        self.play(
            FadeOut(phase_map, phase_border, phase_label),
            FadeIn(magnitude_image),
            Transform(scale_caption, projection_caption),
            run_time=_rt(8.0),
        )
        self.move_camera(
            phi=0.01 * DEGREES,
            theta=-90 * DEGREES,
            zoom=1.0,
            run_time=_rt(12.0),
            rate_func=smooth,
        )

        frequency_cursor = ValueTracker(0.0)
        cursor = always_redraw(
            lambda: Line(
                magnitude_image.get_left()
                + RIGHT * magnitude_image.width * frequency_cursor.get_value()
                + UP * magnitude_image.height * 0.5,
                magnitude_image.get_left()
                + RIGHT * magnitude_image.width * frequency_cursor.get_value()
                + DOWN * magnitude_image.height * 0.5,
                color=AMBER,
                stroke_width=2.6,
            )
        )
        self.add(cursor)
        self.play(
            frequency_cursor.animate.set_value(1.0),
            run_time=_rt(7.0),
            rate_func=linear,
        )
        self.remove(cursor)
        self.remove_fixed_in_frame_mobjects(theorem_sidebar, frequency_header, scale_caption)
        self.play(
            FadeOut(magnitude_image),
            run_time=_rt(1.5),
        )


class S06AuxiliaryCamera(MovingCameraScene):
    """An independent phase-map camera inserted only during the DFT frequency-scale cut."""

    def construct(self) -> None:
        self.camera.background_color = BG
        self.camera.frame.set(width=14.222).move_to(ORIGIN)
        sample_rate = 64.0
        sample_time = np.arange(0.0, 4.0, 1.0 / sample_rate)
        signal = np.cos(
            2.0 * np.pi * (3.0 * sample_time + 0.5 * 5.0 * sample_time**2)
        ) + 0.28 * np.cos(2.0 * np.pi * 17.0 * sample_time)
        frequencies, time_bins, spectrum = stft(
            signal,
            fs=sample_rate,
            window="hann",
            nperseg=32,
            noverlap=28,
            boundary=None,
            padded=False,
        )
        phase_image = ImageMobject(_phase_rgb(spectrum))
        phase_image.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        phase_image.set_width(9.6).move_to(ORIGIN)
        frame = Rectangle(
            width=phase_image.width + 0.2,
            height=phase_image.height + 0.2,
            stroke_color=CYAN,
            stroke_width=2.0,
        ).move_to(phase_image.get_center())
        title = MathTex(
            r"\arg X(t,f)",
            color=INK,
            font_size=30,
        ).to_edge(UP, buff=0.22)

        tracker = ValueTracker(0.0)
        dominant_bins = np.argmax(np.abs(spectrum), axis=0)

        def ridge_point(parameter: float) -> np.ndarray:
            position = float(np.clip(parameter, 0.0, 1.0)) * (time_bins.size - 1)
            lower = min(int(position), time_bins.size - 1)
            upper = min(lower + 1, time_bins.size - 1)
            fraction = position - lower
            frequency_bin = int(
                round((1.0 - fraction) * dominant_bins[lower] + fraction * dominant_bins[upper])
            )
            x = phase_image.get_left()[0] + phase_image.width * parameter
            y_fraction = frequency_bin / max(frequencies.size - 1, 1)
            y = phase_image.get_bottom()[1] + phase_image.height * y_fraction
            return np.asarray([x, y, 0.0])

        ridge_marker = always_redraw(
            lambda: Dot(ridge_point(tracker.get_value()), color=AMBER, radius=0.085)
        )
        scan_line = always_redraw(
            lambda: Line(
                np.asarray(
                    [
                        ridge_point(tracker.get_value())[0],
                        phase_image.get_bottom()[1],
                        0.0,
                    ]
                ),
                np.asarray(
                    [
                        ridge_point(tracker.get_value())[0],
                        phase_image.get_top()[1],
                        0.0,
                    ]
                ),
                color=AMBER,
                stroke_width=1.8,
            )
        )
        self.add(phase_image, frame, ridge_marker, scan_line, title)
        self.play(
            self.camera.frame.animate.set(width=6.4).move_to(ridge_point(0.5)),
            run_time=_rt(6.0),
            rate_func=smooth,
        )
        self.play(
            tracker.animate.set_value(1.0),
            self.camera.frame.animate.move_to(ridge_point(0.78)),
            run_time=_rt(8.0),
            rate_func=linear,
        )
        self.play(
            self.camera.frame.animate.set(width=14.222).move_to(ORIGIN),
            run_time=_rt(3.0),
            rate_func=smooth,
        )


class S07ZPlaneMAF(DiscoveryScene):
    """The unit circle, the ROC and a removable pole-zero pair govern an MAF."""

    def construct(self) -> None:
        coefficients, zeros, response, omega = build_maf_model(
            lengths=(10, 5, 10),
            frequency_count=2049 if not PREVIEW else 513,
        )
        plane = (
            ComplexPlane(
                x_range=[-1.5, 1.5, 0.5],
                y_range=[-1.5, 1.5, 0.5],
                background_line_style={"stroke_opacity": 0.22},
            )
            .scale(0.9)
            .shift(LEFT * 3.4)
        )
        origin = plane.n2p(0)
        radius = np.linalg.norm(plane.n2p(1 + 0j) - origin)
        unit_circle = Circle(radius=radius, color=AMBER).move_to(origin)
        zero_dots = VGroup(
            *[Dot(plane.n2p(complex(value)), color=CYAN, radius=0.055) for value in zeros[:24]]
        )
        zero_one = Dot(plane.n2p(1 + 0j), color=RED, radius=0.095)
        self.play(
            Create(plane), Create(unit_circle), FadeIn(zero_dots, zero_one), run_time=_rt(6.0)
        )

        bode_axes = Axes(
            x_range=[0, np.pi, np.pi / 4],
            y_range=[-180, 5, 45],
            x_length=5.5,
            y_length=3.4,
            tips=False,
            axis_config={"color": MUTED},
        ).shift(RIGHT * 3.25 + UP * 0.15)
        decibels = 20.0 * np.log10(np.maximum(np.abs(response), 1e-9))
        bode = bode_axes.plot_line_graph(
            x_values=omega,
            y_values=decibels,
            add_vertex_dots=False,
            line_color=VIOLET,
            stroke_width=2.4,
        )
        formula = self.formula(
            r"H_{\mathrm{MAF}}(z)=\frac{1}{N}\frac{1-z^{-N}}{1-z^{-1}}",
            r"\lim_{z\to1}H_{\mathrm{MAF}}(z)=1",
            r"\mathrm{BIBO}:\quad |z|=1\subseteq\mathrm{ROC}",
            font_size=35,
        )
        self.play(Create(bode_axes), Create(bode), Write(formula), run_time=_rt(6.0))
        self.pause(8.0)

        frequency = ValueTracker(0.0)
        unit_point = Dot(plane.n2p(1.0 + 0.0j), color=RED, radius=0.085)
        bode_point = Dot(
            bode_axes.c2p(0.0, float(decibels[0])),
            color=GREEN,
            radius=0.075,
        )
        radius_line = always_redraw(
            lambda: Line(
                origin,
                plane.n2p(np.exp(1j * frequency.get_value())),
                color=AMBER,
                stroke_width=2.0,
            )
        )

        def update_unit_point(marker: Dot) -> None:
            marker.move_to(plane.n2p(np.exp(1j * frequency.get_value())))

        def update_bode_point(marker: Dot) -> None:
            current_frequency = float(frequency.get_value())
            magnitude = float(np.interp(current_frequency, omega, decibels))
            marker.move_to(bode_axes.c2p(current_frequency, magnitude))

        unit_point.add_updater(update_unit_point)
        bode_point.add_updater(update_bode_point)
        self.add(radius_line, unit_point, bode_point)

        sweep_seconds = 194.55 / 4.0
        for endpoint in (np.pi, 0.0, np.pi, 0.0):
            self.play(
                frequency.animate.set_value(endpoint),
                run_time=_rt(sweep_seconds),
                rate_func=linear,
            )
        unit_point.clear_updaters()
        bode_point.clear_updaters()
        self.remove_formula(formula)
        self.play(
            FadeOut(
                Group(
                    plane,
                    unit_circle,
                    zero_dots,
                    zero_one,
                    bode_axes,
                    bode,
                    radius_line,
                    unit_point,
                    bode_point,
                )
            ),
            run_time=_rt(2.0),
        )


class S08QuaternionStokes(DiscoveryScene):
    """A coupled complex pair traces a trajectory on the Stokes sphere."""

    def construct(self) -> None:
        stokes, degree = build_quaternion_stokes_model(sample_count=1024 if not PREVIEW else 512)
        sphere = Sphere(radius=1.85, resolution=(28, 48))
        sphere.set_fill(BLUE, opacity=0.14)
        sphere.set_stroke("#8396B2", opacity=0.38, width=0.75)
        points = 1.85 * stokes
        trajectory = _curve(points, color=CYAN, width=3.0)
        tip = Dot(points[0], color=AMBER, radius=0.085)
        trajectory_parameter = ValueTracker(0.0)

        def update_tip(marker: Dot) -> None:
            location = trajectory_parameter.get_value() * (len(points) - 1)
            lower = min(int(location), len(points) - 1)
            upper = min(lower + 1, len(points) - 1)
            fraction = location - lower
            marker.move_to((1.0 - fraction) * points[lower] + fraction * points[upper])

        tip.add_updater(update_tip)
        self.set_camera_orientation(phi=67 * DEGREES, theta=-38 * DEGREES, zoom=1.0)
        formula = self.formula(
            r"\Gamma_{xx}(f)=S_0+\mathbf iS_3+\mathbf jS_1+\mathbf kS_2",
            r"\Phi(f)=\frac{\sqrt{S_1^2+S_2^2+S_3^2}}{S_0}",
            rf"\max\Phi={float(np.max(degree)):.6f}",
            r"\frac{\Delta\lambda_B}{\lambda_B}=(1-\rho_e)\epsilon_Z+(\alpha+\eta)\Delta T",
            font_size=30,
        )
        self.play(FadeIn(sphere), Create(trajectory), FadeIn(tip), run_time=_rt(7.0))
        self.play(Write(formula), run_time=_rt(3.0))
        self.move_camera(
            phi=78 * DEGREES, theta=320 * DEGREES, run_time=_rt(18.0), rate_func=linear
        )
        self.pause(8.0)
        sweep_seconds = 143.55 / 4.0
        for endpoint in (1.0, 0.0, 1.0, 0.0):
            self.play(
                trajectory_parameter.animate.set_value(endpoint),
                run_time=_rt(sweep_seconds),
                rate_func=linear,
            )
        tip.clear_updaters()
        self.remove_formula(formula)
        self.play(FadeOut(Group(sphere, trajectory, tip)), run_time=_rt(2.0))


class S09GraphHilbert(DiscoveryScene):
    """Cycle closure turns a directed Jordan chain into a diagonalizable cycle."""

    def construct(self) -> None:
        model = build_graph_fourier_model(node_count=20)
        self.set_camera_orientation(phi=0.01 * DEGREES, theta=-90 * DEGREES)
        left_center = LEFT * 3.1
        right_center = RIGHT * 2.9
        chain_nodes = VGroup()
        chain_edges = VGroup()
        cycle_nodes = VGroup()
        cycle_edges = VGroup()
        chain_positions = [
            left_center + np.asarray([0.34 * (index % 5 - 2), 0.62 * (2 - index // 5), 0.0])
            for index in range(20)
        ]
        cycle_positions = [
            right_center
            + np.asarray(
                [
                    1.35 * np.cos(2.0 * np.pi * index / 20),
                    1.35 * np.sin(2.0 * np.pi * index / 20),
                    0.0,
                ]
            )
            for index in range(20)
        ]
        for point in chain_positions:
            chain_nodes.add(Dot(point, color=RED, radius=0.052))
        for point in cycle_positions:
            cycle_nodes.add(Dot(point, color=GREEN, radius=0.052))
        for index in range(19):
            chain_edges.add(
                Arrow(
                    chain_positions[index],
                    chain_positions[index + 1],
                    buff=0.09,
                    color=RED,
                    stroke_width=1.25,
                    max_tip_length_to_length_ratio=0.18,
                )
            )
            cycle_edges.add(
                Arrow(
                    cycle_positions[index],
                    cycle_positions[(index + 1) % 20],
                    buff=0.09,
                    color=GREEN,
                    stroke_width=1.25,
                    max_tip_length_to_length_ratio=0.18,
                )
            )
        cycle_edges.add(
            Arrow(
                cycle_positions[-1],
                cycle_positions[0],
                buff=0.09,
                color=GREEN,
                stroke_width=1.25,
                max_tip_length_to_length_ratio=0.18,
            )
        )
        formula = self.formula(
            r"\mathbf A'=\mathbf U\mathbf\Lambda\mathbf U^{-1}",
            r"\widehat{\mathbf H}[k,k]= -j\,\operatorname{sgn}(\operatorname{Im}\lambda_k)",
            r"\widetilde{\mathbf x}=\mathbf x+j\mathcal H(\mathbf x)",
            font_size=33,
        )
        self.play(FadeIn(chain_edges, chain_nodes), run_time=_rt(5.0))
        self.play(FadeIn(cycle_edges[-1]), run_time=_rt(2.0))
        self.play(FadeIn(cycle_edges[:-1], cycle_nodes), run_time=_rt(4.0))
        self.play(Write(formula), run_time=_rt(3.0))
        self.pause(6.0)

        spectrum_plane = (
            ComplexPlane(
                x_range=[-1.4, 1.4, 0.5],
                y_range=[-1.4, 1.4, 0.5],
                background_line_style={"stroke_opacity": 0.18},
            )
            .scale(0.58)
            .move_to(RIGHT * 4.4 + DOWN * 2.2)
        )
        chain_spectrum = VGroup(
            *[
                Dot(spectrum_plane.n2p(value), color=RED, radius=0.027)
                for value in model.chain_eigenvalues
            ]
        )
        cycle_spectrum = VGroup(
            *[
                Dot(spectrum_plane.n2p(value), color=GREEN, radius=0.027)
                for value in model.cycle_eigenvalues
            ]
        )
        self.play(Create(spectrum_plane), FadeIn(chain_spectrum), run_time=_rt(3.0))
        self.play(Transform(chain_spectrum, cycle_spectrum), run_time=_rt(5.0))
        self.pause(5.0)

        cycle_path = VMobject()
        cycle_path.set_points_as_corners(
            np.vstack((np.asarray(cycle_positions), cycle_positions[0]))
        )
        cycle_phase = ValueTracker(0.0)
        cycle_walker = Dot(cycle_positions[0], color=AMBER, radius=0.09)
        spectral_walker = Dot(
            spectrum_plane.n2p(1.0 + 0.0j),
            color=AMBER,
            radius=0.075,
        )
        cycle_walker.add_updater(
            lambda marker: marker.move_to(cycle_path.point_from_proportion(cycle_phase.get_value()))
        )
        spectral_walker.add_updater(
            lambda marker: marker.move_to(
                spectrum_plane.n2p(np.exp(2j * np.pi * cycle_phase.get_value()))
            )
        )
        self.add(cycle_walker, spectral_walker)

        sweep_seconds = 141.55 / 4.0
        for endpoint in (1.0, 0.0, 1.0, 0.0):
            self.play(
                cycle_phase.animate.set_value(endpoint),
                run_time=_rt(sweep_seconds),
                rate_func=linear,
            )
        cycle_walker.clear_updaters()
        spectral_walker.clear_updaters()
        self.remove_formula(formula)
        self.play(
            FadeOut(
                VGroup(
                    chain_nodes,
                    chain_edges,
                    cycle_nodes,
                    cycle_edges,
                    spectrum_plane,
                    chain_spectrum,
                )
            ),
            run_time=_rt(2.0),
        )


class S10PDEVonNeumann(DiscoveryScene):
    """The spatial DFT diagonalizes translation-invariant error modes."""

    def construct(self) -> None:
        x_values = np.linspace(-2.8, 2.8, 72)
        time_values = np.linspace(0.0, 2.0, 48)
        xx, tt = np.meshgrid(x_values, time_values, indexing="xy")
        wave = np.sin(2.0 * np.pi * xx - 2.8 * tt) * np.exp(-0.16 * tt)
        surface = _surface_from_grid(
            x_values,
            time_values,
            wave,
            scale_z=1.1,
            resolution=(36, 24),
        )
        surface.set_fill(CYAN, opacity=0.62)
        surface.set_stroke("#0E1726", opacity=0.32, width=0.08)
        self.set_camera_orientation(phi=66 * DEGREES, theta=-45 * DEGREES, zoom=0.92)
        self.play(Create(surface), run_time=_rt(7.0))

        plane = (
            ComplexPlane(
                x_range=[-1.5, 1.5, 0.5],
                y_range=[-1.5, 1.5, 0.5],
                background_line_style={"stroke_opacity": 0.2},
            )
            .scale(0.83)
            .shift(RIGHT * 3.4)
        )
        origin = plane.n2p(0)
        radius = np.linalg.norm(plane.n2p(1 + 0j) - origin)
        unit_circle = Circle(radius=radius, color=AMBER).move_to(origin)
        eigenvalue = Dot(plane.n2p(0.78 + 0.12j), color=CYAN, radius=0.09)
        state = ValueTracker(0.0)

        def update_eigenvalue(mobject: Dot) -> None:
            radial = 0.78 + 0.34 * float(state.get_value())
            mobject.move_to(plane.n2p(radial * np.exp(0.42j)))

        eigenvalue.add_updater(update_eigenvalue)
        wave_time = ValueTracker(0.0)
        wave_slice = always_redraw(
            lambda: _curve(
                np.column_stack(
                    (
                        x_values,
                        np.full_like(x_values, wave_time.get_value()),
                        1.1
                        * np.sin(2.0 * np.pi * x_values - 2.8 * wave_time.get_value())
                        * np.exp(-0.16 * wave_time.get_value()),
                    )
                ),
                color=AMBER,
                width=2.2,
            )
        )
        self.add(wave_slice)
        gamma = 25.0
        threshold = 0.25 - 0.25 / gamma
        formula = self.formula(
            r"\widehat{\mathbf U}^{n+1}(\xi)=\mathbf G(\xi)\widehat{\mathbf U}^{n}(\xi)",
            r"\rho(\mathbf G(\xi))\leq1",
            rf"\sigma\geq\frac14-\frac{{1}}{{4\gamma}}={threshold:.2f}",
            r"\gamma=\frac{c^2\tau^2}{h^2}",
            r"u_{tt}=c^2u_{xx}+f,\qquad i u_t+u_{xx}+|u|^2u=0",
            font_size=31,
        )
        self.add(plane, unit_circle, eigenvalue)
        self.play(Write(formula), run_time=_rt(3.0))
        self.play(state.animate.set_value(1.0), run_time=_rt(10.0), rate_func=linear)
        self.pause(5.0)
        sweep_seconds = 199.55 / 4.0
        for eigenvalue_target, time_target in (
            (0.0, 2.0),
            (1.0, 0.0),
            (0.0, 2.0),
            (1.0, 0.0),
        ):
            self.play(
                state.animate.set_value(eigenvalue_target),
                wave_time.animate.set_value(time_target),
                run_time=_rt(sweep_seconds),
                rate_func=linear,
            )
        eigenvalue.clear_updaters()
        self.remove_formula(formula)
        self.play(
            FadeOut(Group(surface, wave_slice, plane, unit_circle, eigenvalue)),
            run_time=_rt(2.0),
        )


class S11InverseKSpace(DiscoveryScene):
    """Missing Fourier measurements become a conditioned inverse problem."""

    def construct(self) -> None:
        model = build_kspace_model(
            size=128 if not PREVIEW else 64,
            beamstop_width=15 if not PREVIEW else 9,
        )
        object_image = ImageMobject(_heat_rgb(model.object_image))
        object_image.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
        full_spectrum = ImageMobject(
            _heat_rgb(np.log1p(model.kspace_magnitude))
        ).set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
        masked_magnitude = np.where(model.observed_mask, model.kspace_magnitude, 0.0)
        observed_spectrum = ImageMobject(
            _heat_rgb(np.log1p(masked_magnitude))
        ).set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
        images = Group(object_image, full_spectrum, observed_spectrum)
        for index, image in enumerate(images):
            image.set_width(3.1).move_to(LEFT * 4.1 + RIGHT * (index * 4.1) + UP * 0.45)
        self.play(
            FadeIn(object_image),
            FadeIn(full_spectrum),
            FadeIn(observed_spectrum),
            run_time=_rt(6.0),
        )
        singular = model.cdi_singular_values
        singular_axes = Axes(
            x_range=[0, singular.size - 1, max(1, singular.size // 5)],
            y_range=[
                0,
                max(float(np.max(singular)) * 1.1, 1e-6),
                max(float(np.max(singular)) / 4.0, 1e-6),
            ],
            x_length=9.0,
            y_length=1.8,
            tips=False,
            axis_config={"color": MUTED},
        ).shift(DOWN * 1.45)
        singular_curve = singular_axes.plot_line_graph(
            x_values=np.arange(singular.size),
            y_values=singular,
            add_vertex_dots=False,
            line_color=AMBER,
            stroke_width=2.4,
        )
        formula = self.formula(
            r"f_{ec}(\nu)=W_c(\nu)f_{kc}(\nu)+\eta_c(\nu)",
            r"|\widehat\rho(\mathbf k)|^2"
            r"\approx|\widehat\rho(0)|^2e^{-\langle B\mathbf k,\mathbf k\rangle}",
            r"\kappa=\frac{\sigma_{\max}}{\sigma_{\min}}",
            r"H(f_x,z)=e^{i2\pi z\sqrt{\lambda^{-2}-f_x^2}}",
            font_size=30,
        )
        self.play(Create(singular_axes), Create(singular_curve), Write(formula), run_time=_rt(6.0))
        self.pause(8.0)

        mask_progress = ValueTracker(0.0)
        center_row = model.observed_mask.shape[0] // 2
        missing_width = int(np.count_nonzero(~model.observed_mask[center_row]))
        beamstop_side = 3.1 * missing_width / model.observed_mask.shape[0]
        beamstop_mask = always_redraw(
            lambda: Rectangle(
                width=max(0.025, beamstop_side * mask_progress.get_value()),
                height=max(0.025, beamstop_side * mask_progress.get_value()),
                fill_color=BG,
                fill_opacity=0.98,
                stroke_color=RED,
                stroke_width=1.6,
            ).move_to(full_spectrum.get_center())
        )

        singular_index = ValueTracker(0.0)
        singular_cursor = Dot(
            singular_axes.c2p(0.0, float(singular[0])),
            color=GREEN,
            radius=0.075,
        )

        def update_singular_cursor(marker: Dot) -> None:
            location = float(np.clip(singular_index.get_value(), 0.0, singular.size - 1))
            lower = min(int(location), singular.size - 1)
            upper = min(lower + 1, singular.size - 1)
            fraction = location - lower
            value = (1.0 - fraction) * singular[lower] + fraction * singular[upper]
            marker.move_to(singular_axes.c2p(location, float(value)))

        singular_cursor.add_updater(update_singular_cursor)
        self.add(beamstop_mask, singular_cursor)

        mask_sweep = 239.55 * 0.4 / 4.0
        for endpoint in (1.0, 0.0, 1.0, 0.0):
            self.play(
                mask_progress.animate.set_value(endpoint),
                run_time=_rt(mask_sweep),
                rate_func=smooth,
            )

        singular_sweep = 239.55 * 0.6 / 4.0
        for endpoint in (float(singular.size - 1), 0.0, float(singular.size - 1), 0.0):
            self.play(
                singular_index.animate.set_value(endpoint),
                run_time=_rt(singular_sweep),
                rate_func=linear,
            )
        singular_cursor.clear_updaters()
        self.remove_formula(formula)
        self.play(
            FadeOut(Group(images, singular_axes, singular_curve, beamstop_mask, singular_cursor)),
            run_time=_rt(2.0),
        )


class S12OrbitalSynthesis(DiscoveryScene):
    """The time-frequency uncertainty ellipse closes the Fourier/Z discovery arc."""

    def construct(self) -> None:
        axes = Axes(
            x_range=[-4, 4, 2],
            y_range=[-4, 4, 2],
            x_length=8.2,
            y_length=5.0,
            tips=False,
            axis_config={"color": MUTED},
        ).shift(UP * 0.2)
        ellipse = Ellipse(width=3.8, height=1.35, color=CYAN, stroke_width=3.2)
        ellipse.move_to(axes.c2p(0, 0))
        formula = self.formula(
            r"\sigma_t\sigma_\omega\geq\frac12",
            r"\Delta f_{\mathrm{Rayleigh}}=\frac{1}{NT_s}",
            r"L^2\longleftrightarrow\mathcal F"
            r"\longleftrightarrow\mathrm{FFT}\longleftrightarrow\mathcal Z",
            font_size=34,
        )
        self.play(Create(axes), Create(ellipse), run_time=_rt(5.0))
        self.play(Write(formula), run_time=_rt(3.0))
        for width, height in ((5.2, 0.99), (2.8, 1.84), (4.6, 1.12), (3.8, 1.35)):
            target = Ellipse(width=width, height=height, color=CYAN, stroke_width=3.2)
            target.move_to(axes.c2p(0, 0))
            self.play(Transform(ellipse, target), run_time=_rt(8.0), rate_func=smooth)
        self.pause(5.0)
        self.remove_formula(formula)
        self.play(FadeOut(Group(axes, ellipse)), run_time=_rt(1.5))

        naut = build_nautilus_fourier_model(
            sample_count=1024 if PREVIEW else 2048,
            orders=(1, 3, 9, 32, 256),
        )
        contour = _complex_curve(naut.reconstructions[256], scale=2.75, color=CYAN)
        roots = VGroup(
            *[
                Dot(
                    np.asarray(
                        [
                            1.15 * np.cos(2.0 * np.pi * index / 16),
                            1.15 * np.sin(2.0 * np.pi * index / 16),
                            0.0,
                        ]
                    ),
                    color=AMBER,
                    radius=0.05,
                )
                for index in range(16)
            ]
        )
        final_formula = self.formula(
            r"\mathbf U_N^H\mathbf U_N=\mathbf I",
            r"z(s)=\sum_{k\in\mathbb Z}c_ke^{ik\omega_0s}",
            font_size=37,
        )
        self.play(Create(contour), FadeIn(roots), Write(final_formula), run_time=_rt(7.0))
        self.pause(5.0)

        orbital_phase = ValueTracker(0.0)
        contour_marker = Dot(
            contour.point_from_proportion(0.0),
            color=GREEN,
            radius=0.085,
        )
        contour_marker.add_updater(
            lambda marker: marker.move_to(contour.point_from_proportion(orbital_phase.get_value()))
        )
        for index, root in enumerate(roots):
            root.add_updater(
                lambda marker, root_index=index: marker.move_to(
                    np.asarray(
                        [
                            1.15
                            * np.cos(
                                2.0 * np.pi * root_index / 16
                                + 2.0 * np.pi * orbital_phase.get_value()
                            ),
                            1.15
                            * np.sin(
                                2.0 * np.pi * root_index / 16
                                + 2.0 * np.pi * orbital_phase.get_value()
                            ),
                            0.0,
                        ]
                    )
                )
            )
        self.add(contour_marker)
        sweep_seconds = 96.1 / 4.0
        for endpoint in (1.0, 0.0, 1.0, 0.0):
            self.play(
                orbital_phase.animate.set_value(endpoint),
                run_time=_rt(sweep_seconds),
                rate_func=linear,
            )
        contour_marker.clear_updaters()
        for root in roots:
            root.clear_updaters()
        self.remove_formula(final_formula)
        self.play(FadeOut(Group(contour, roots, contour_marker)), run_time=_rt(1.5))
