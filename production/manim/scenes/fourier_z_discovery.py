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
    ImageMobject,
    Line,
    MathTex,
    ParametricFunction,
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
    linear,
    smooth,
)
from scipy.interpolate import RegularGridInterpolator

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
from dft_studio.mathematics.gibbs import GibbsPhenomenon

BG = "#070B13"
INK = "#EEF3F7"
MUTED = "#8C9BAF"
CYAN = "#58D7E5"
AMBER = "#F1B866"
VIOLET = "#A99CEB"
RED = "#EF6A70"
GREEN = "#7FD4A6"
BLUE = "#668FEA"
PREVIEW = os.environ.get("DFT_STUDIO_DISCOVERY_PREVIEW", "0") == "1"
DEVICE = os.environ.get("DFT_STUDIO_DEVICE", "cuda").strip().lower()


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
    saturation = np.ones_like(hue)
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
        lines = VGroup(*(MathTex(expression, font_size=font_size, color=INK) for expression in expressions))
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
        source.scale_to_fit_width(6.3).move_to(ORIGIN)
        source.set_fill(opacity=0.0)
        self.play(Create(source), run_time=_rt(5.0))

        reconstructed = _complex_curve(model.reconstructions[1], scale=2.95, color=AMBER)
        formula = self.formula(
            r"z(s)=x(s)+iy(s),\qquad |z'(s)|=1",
            r"c_k=\frac{1}{N}\sum_{n=0}^{N-1}z[n]e^{-i2\pi kn/N}",
            font_size=36,
        )
        self.play(Create(reconstructed), Write(formula), run_time=_rt(4.0))
        for order in (3, 9, 32, 256):
            target = _complex_curve(model.reconstructions[order], scale=2.95, color=AMBER)
            self.play(Transform(reconstructed, target), run_time=_rt(5.0), rate_func=smooth)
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
        self.remove_formula(formula)
        self.play(FadeOut(VGroup(source, reconstructed, residual)), run_time=_rt(2.0))


class S02GibbsProjection(DiscoveryScene):
    """L2 energy convergence coexists with a persistent local Gibbs overshoot."""

    def construct(self) -> None:
        phenomenon = GibbsPhenomenon(amplitude=1.0)
        x_values = np.linspace(-np.pi, np.pi, 1401)
        axes = Axes(
            x_range=[-np.pi, np.pi, np.pi / 2],
            y_range=[-1.35, 1.35, 0.5],
            x_length=10.7,
            y_length=4.4,
            tips=False,
            axis_config={"color": MUTED, "stroke_width": 1.2},
        ).shift(UP * 0.25)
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
            font_size=34,
        )
        self.play(Write(formula), run_time=_rt(3.0))
        self.pause(7.0)
        self.remove_formula(formula)
        self.play(FadeOut(VGroup(axes, upper, lower, current)), run_time=_rt(1.5))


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
        x_np = np.asarray(to_numpy(x), dtype=np.float64)
        y_np = np.asarray(to_numpy(y), dtype=np.float64)
        phase_image = ImageMobject(_phase_rgb(field_np)).set_resampling_algorithm("bilinear")
        phase_image.set_width(6.5).move_to(LEFT * 2.6)
        magnitude = np.log1p(np.abs(field_np))
        magnitude_surface = _surface_from_grid(
            x_np,
            y_np,
            magnitude.T,
            scale_z=0.65,
            resolution=(34, 30),
        ).shift(RIGHT * 3.1 + DOWN * 0.05)
        self.set_camera_orientation(phi=68 * DEGREES, theta=-48 * DEGREES, zoom=0.94)
        self.play(FadeIn(phase_image), Create(magnitude_surface), run_time=_rt(7.0))

        plane = ComplexPlane(
            x_range=[-2.5, 2.5, 1.0],
            y_range=[-2.0, 2.0, 1.0],
            background_line_style={"stroke_opacity": 0.18},
        ).scale(0.88).shift(LEFT * 2.6)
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
            font_size=34,
        )
        self.add(plane, poles, loops, contour)
        self.play(Write(formula), Create(contour), run_time=_rt(3.0))
        self.play(
            contour.animate.scale(0.74).set_color(AMBER),
            run_time=_rt(6.0),
            rate_func=smooth,
        )
        self.pause(5.0)
        self.remove_formula(formula)
        self.play(
            FadeOut(VGroup(phase_image, magnitude_surface, plane, poles, loops, contour)),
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
        gem_curve = axes.plot_line_graph(x_values=x, y_values=gem, add_vertex_dots=False, line_color=CYAN)
        sem_curve = axes.plot_line_graph(x_values=x, y_values=sem, add_vertex_dots=False, line_color=RED)
        gem_label = MathTex(r"u_{\mathrm{GEM}}", color=CYAN, font_size=31).move_to(LEFT * 5.0 + UP * 2.0)
        sem_label = MathTex(r"u_{\mathrm{SEM}}", color=RED, font_size=31).move_to(LEFT * 2.2 + UP * 2.0)
        self.play(Create(axes), Create(gem_curve), Create(sem_curve), FadeIn(gem_label, sem_label), run_time=_rt(6.0))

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
            r"\Omega_e\to\Omega_m\quad\Longrightarrow\quad\lambda=\pm\Omega_p",
            font_size=32,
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
        self.remove_formula(formula)
        self.play(FadeOut(VGroup(axes, gem_curve, sem_curve, gem_label, sem_label, zones, mismatch)), run_time=_rt(2.0))
