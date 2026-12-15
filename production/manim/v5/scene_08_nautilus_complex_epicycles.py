"""Scene 08 — Nautilus: arc-length geometry, Frenet frame and Fourier epicycles.

The five-shot timeline is exactly 205 s (12,300 frames at 60 fps). The scene
uses the versioned source WebP and the repository's simplified, source-derived
SVG outline. It labels the latter honestly: the exact single-component binary
mask named by the master script is not present in the shared branch.
"""
# ruff: noqa: E501
from __future__ import annotations

import base64
import io
from pathlib import Path

import numpy as np
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UL,
    UP,
    Arrow,
    Axes,
    Circle,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    Group,
    GrowArrow,
    ImageMobject,
    Line,
    MathTex,
    Polygon,
    Scene,
    ShowPassingFlash,
    Text,
    Transform,
    VGroup,
    VMobject,
    Write,
)
from PIL import Image

from dft_studio.experiments.scene_08_nautilus import (
    SCENE_DURATION_SECONDS,
    SCENE_FPS,
    SCENE_FRAME_COUNT,
    SHOT_DURATIONS_SECONDS,
    SHOT_FRAME_COUNTS,
    NautilusAnalysis,
    analyze_nautilus_contour,
    select_epicycle_terms,
)

ROOT = Path(__file__).resolve().parents[3]
ASSET_DIR = ROOT / "assets" / "digital-twin" / "nautilus"
SVG_PATH = ASSET_DIR / "nautilus_outer_silhouette_v3.svg"
SOURCE_WEBP_B64 = ASSET_DIR / "nautilus_source_primary.webp.b64"

BACKGROUND = "#0B101B"
GRID = "#26394C"
IVORY = "#F8FAFC"
CYAN = "#38BDF8"
AMBER = "#F59E0B"
EMERALD = "#10B981"
CORAL = "#F43F5E"
MUTED = "#94A3B8"
VIOLET = "#A78BFA"



def _decode_source_image() -> Image.Image:
    """Decode the repository's binary WebP source, without synthesizing pixels."""
    if not SOURCE_WEBP_B64.is_file():
        raise FileNotFoundError(f"Missing versioned Nautilus source: {SOURCE_WEBP_B64}")
    encoded = b"".join(SOURCE_WEBP_B64.read_bytes().split())
    payload = base64.b64decode(encoded, validate=True)
    image = Image.open(io.BytesIO(payload)).convert("RGB")
    image.load()
    return image


def _plane_points(points_xy: np.ndarray, *, scale: float, center: np.ndarray) -> list[np.ndarray]:
    """Map image coordinates (y down) into a mathematical plane (y up)."""
    points = np.asarray(points_xy, dtype=np.float64)
    return [
        np.array([scale * (point[0] - 750.0), scale * (512.0 - point[1]), 0.0]) + center
        for point in points
    ]


def _curve_xy(
    points_xy: np.ndarray,
    *,
    scale: float,
    center: np.ndarray,
    color: str = IVORY,
    width: float = 2.2,
    opacity: float = 1.0,
    close: bool = True,
) -> VMobject:
    points = _plane_points(points_xy, scale=scale, center=center)
    if close:
        points.append(points[0])
    result = VMobject()
    result.set_points_as_corners(points)
    result.set_stroke(color=color, width=width, opacity=opacity)
    return result


def _curve_complex(
    values: np.ndarray,
    *,
    scale: float,
    center: np.ndarray,
    color: str = EMERALD,
    width: float = 2.3,
    opacity: float = 1.0,
    close: bool = False,
) -> VMobject:
    z = np.asarray(values, dtype=np.complex128)
    points = [center + np.array([scale * value.real, scale * value.imag, 0.0]) for value in z]
    if close:
        points.append(points[0])
    result = VMobject()
    result.set_points_as_corners(points)
    result.set_stroke(color=color, width=width, opacity=opacity)
    return result


def _epicycle_snapshot(
    model: NautilusAnalysis,
    *,
    parameter: float,
    center: np.ndarray,
    scale: float,
    count: int = 513,
) -> tuple[VGroup, np.ndarray]:
    """Draw a complete signed chain; every selected mode contributes one vector."""
    indices, coefficients = select_epicycle_terms(model.fourier_indices, model.coefficients, count)
    group = VGroup()
    current = 0j
    palette = (CYAN, AMBER, VIOLET, EMERALD, "#60A5FA", "#F472B6")
    for index, (harmonic, coefficient) in enumerate(zip(indices, coefficients, strict=True)):
        vector = coefficient * np.exp(2j * np.pi * int(harmonic) * parameter)
        end = current + vector
        start_point = center + np.array([scale * current.real, scale * current.imag, 0.0])
        end_point = center + np.array([scale * end.real, scale * end.imag, 0.0])
        radius = abs(vector) * scale
        color = palette[index % len(palette)] if harmonic >= 0 else AMBER
        if radius >= 0.006:
            orbit = Circle(radius=radius, color=color, stroke_width=0.55)
            orbit.move_to(start_point)
            orbit.set_stroke(opacity=0.18)
            group.add(orbit)
        vector_line = Line(start_point, end_point, color=color, stroke_width=0.9)
        vector_line.set_stroke(opacity=0.72)
        group.add(vector_line)
        current = end
    endpoint = center + np.array([scale * current.real, scale * current.imag, 0.0])
    group.add(Dot(endpoint, radius=0.035, color=IVORY))
    return group, endpoint


class Scene08NautilusComplexEpicycles(Scene):
    """Five-shot, strictly timed 2-D study of the Nautilus exterior boundary."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._elapsed = 0.0
        self._shot_start = 0.0
        self.model: NautilusAnalysis | None = None

    def construct(self) -> None:
        self.camera.background_color = BACKGROUND
        self.model = analyze_nautilus_contour(
            SVG_PATH,
            n_samples=4096,
            ray_count=3600,
            smoothing_sigmas_px=(1.0, 2.0, 4.0, 8.0),
        )
        self._shot_e8_1_source_boundary()
        self._shot_e8_2_centroids_polar_arclength()
        self._shot_e8_3_frenet_curvature()
        self._shot_e8_4_bilateral_epicycles()
        self._shot_e8_5_handoff_to_z_plane()
        # [SC08_RENDER] Manim rounds each timed segment to frames; this 3-frame tail restores 12,300 exactly.
        self.wait(3 / SCENE_FPS)
        if abs(self._elapsed - SCENE_DURATION_SECONDS) > 1e-8:
            raise RuntimeError(
                f"Scene 08 consumed {self._elapsed:.9f}s; expected {SCENE_DURATION_SECONDS:.9f}s"
            )
        if sum(SHOT_FRAME_COUNTS) != SCENE_FRAME_COUNT:
            raise RuntimeError("Scene 08 shot frame allocations do not sum to 12,300")

    def _play_for(self, seconds: float, *animations, **kwargs) -> None:
        if seconds <= 0.0:
            raise ValueError("animation duration must be positive")
        if animations:
            self.play(*animations, run_time=seconds, **kwargs)
        else:
            self.wait(seconds)
        self._elapsed += seconds

    def _wait_for(self, seconds: float) -> None:
        if seconds > 1e-10:
            self.wait(seconds)
            self._elapsed += seconds

    def _begin_shot(self) -> None:
        self._shot_start = self._elapsed

    def _finish_shot(self, duration: float) -> None:
        consumed = self._elapsed - self._shot_start
        remaining = duration - consumed
        if remaining < -1e-7:
            raise RuntimeError(f"Scene 08 shot exceeded its allocation by {-remaining:.6f}s")
        self._wait_for(max(0.0, remaining))

    def _heading(self, text: str, color: str = IVORY) -> Text:
        return Text(text, font_size=25, color=color).to_edge(UP, buff=0.22)

    def _shot_e8_1_source_boundary(self) -> None:
        self._begin_shot()
        assert self.model is not None
        photo = ImageMobject(np.asarray(_decode_source_image())).set_width(6.0).move_to(LEFT * 3.0)
        photo.set_opacity(0.34)
        outline = _curve_xy(
            self.model.points_xy,
            scale=6.0 / 1500.0,
            center=LEFT * 3.0,
            color=IVORY,
            width=2.8,
        )
        heading = self._heading("E8.1  |  FRONTERA EXTERIOR Y LÍMITE EPISTÉMICO")
        note = VGroup(
            MathTex(r"\Gamma\subset\mathbb R^2\cong\mathbb C", color=CYAN).scale(0.68),
            Text("Proyección fotográfica bidimensional", font_size=17, color=IVORY),
            Text("Frontera exterior; no reconstrucción anatómica 3D", font_size=14, color=MUTED),
            MathTex(r"M_{\mathrm{binaria}}:\;\text{no versionada en esta rama}", color=CORAL).scale(0.44),
            Text("El SVG disponible es una simplificación source-derived.", font_size=13, color=AMBER),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.22).move_to(RIGHT * 3.1 + DOWN * 0.12)
        self.add(heading)
        self._play_for(4.0, FadeIn(photo))
        self._play_for(10.0, Create(outline))
        self._play_for(4.0, ShowPassingFlash(outline.copy().set_stroke(CYAN, width=5.0), time_width=0.18))
        self._play_for(5.0, FadeIn(note))
        self._play_for(4.0, photo.animate.set_opacity(0.18), outline.animate.set_stroke(width=3.4))
        self._finish_shot(SHOT_DURATIONS_SECONDS[0])
        self._e81 = Group(photo, outline, note, heading)

    def _shot_e8_2_centroids_polar_arclength(self) -> None:
        self._begin_shot()
        assert self.model is not None
        self._play_for(1.4, FadeOut(self._e81))
        model = self.model
        center = LEFT * 3.0
        scale = 5.2 / 1500.0
        outline = _curve_xy(model.points_xy, scale=scale, center=center, color=IVORY, width=1.8)
        boundary = center + np.array(
            [
                scale * (model.boundary_centroid_xy[0] - 750.0),
                scale * (512.0 - model.boundary_centroid_xy[1]),
                0.0,
            ]
        )
        area = center + np.array(
            [
                scale * (model.area_centroid_xy[0] - 750.0),
                scale * (512.0 - model.area_centroid_xy[1]),
                0.0,
            ]
        )
        boundary_dot = Dot(boundary, radius=0.075, color=AMBER)
        area_dot = Dot(area, radius=0.075, color=CYAN)
        centroid_shift = Arrow(boundary, area, buff=0.08, color=IVORY, stroke_width=2.1)
        axes = VGroup()
        for covariance, color in ((model.covariance_boundary, AMBER), (model.covariance_area, CYAN)):
            values, vectors = np.linalg.eigh(covariance)
            vector = vectors[:, int(np.argmax(values))]
            direction = np.array([vector[0], -vector[1], 0.0])
            extent = 1.6
            axes.add(Line(boundary - extent * direction, boundary + extent * direction, color=color, stroke_width=1.5))
        max_ray = int(np.argmax(model.polar_rays_boundary))
        theta = 2.0 * np.pi * max_ray / model.polar_rays_boundary.size
        ray_end = boundary + 2.45 * np.array([np.cos(theta), np.sin(theta), 0.0])
        multi_ray = DashedLine(boundary, ray_end, color=CORAL, stroke_width=2.0)
        heading = self._heading("E8.2  |  CENTROIDES, INERCIA Y PARAMETRIZACIÓN")
        panel = VGroup(
            MathTex(rf"A_{{SVG}}={model.area:,.1f}\;\mathrm{{px}}^2", color=CYAN).scale(0.47),
            MathTex(rf"L_{{SVG}}={model.perimeter:,.2f}\;\mathrm{{px}}", color=IVORY).scale(0.47),
            MathTex(rf"c_{{\partial}}=({model.boundary_centroid_xy[0]:.2f},{model.boundary_centroid_xy[1]:.2f})", color=AMBER).scale(0.42),
            MathTex(rf"c_A=({model.area_centroid_xy[0]:.2f},{model.area_centroid_xy[1]:.2f})", color=CYAN).scale(0.42),
            MathTex(rf"\Delta c={model.centroid_separation_px:.2f}\;\mathrm{{px}}", color=IVORY).scale(0.48),
            MathTex(rf"\Delta\theta_{{I}}={model.inertia_axis_difference_deg:.2f}^\circ", color=AMBER).scale(0.45),
            MathTex(rf"N=4096,\quad \Delta s={model.ds:.3f}\;\mathrm{{px}}", color=EMERALD).scale(0.44),
            MathTex(rf"\text{{rayos múltiples}}:\;c_\partial={100*np.mean(model.polar_rays_boundary>1):.2f}\%,\quad c_A={100*np.mean(model.polar_rays_area>1):.2f}\%", color=CORAL).scale(0.38),
            MathTex(r"z(s)=x(s)-iy(s),\quad s\in[0,L)", color=IVORY).scale(0.5),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to(RIGHT * 3.0 + DOWN * 0.1)
        source_note = Text("Valores calculados desde el SVG simplificado, no desde la máscara binaria.", font_size=11, color=MUTED).next_to(panel, DOWN, buff=0.18)
        self.add(heading, outline, boundary_dot, area_dot)
        self._play_for(4.0, Create(outline))
        self._play_for(5.0, Create(axes), GrowArrow(centroid_shift))
        self._play_for(7.0, FadeIn(panel))
        self._play_for(5.0, Create(multi_ray), FadeIn(source_note))
        self._finish_shot(SHOT_DURATIONS_SECONDS[1])
        self._e82 = VGroup(outline, boundary_dot, area_dot, axes, centroid_shift, multi_ray, panel, source_note, heading)

    def _shot_e8_3_frenet_curvature(self) -> None:
        self._begin_shot()
        assert self.model is not None
        self._play_for(1.4, FadeOut(self._e82))
        model = self.model
        contour = _curve_complex(model.contour, scale=0.0038, center=LEFT * 3.1, color=CYAN, width=2.0, close=True)
        smooth_z = _gaussian_smooth_for_scene(model.contour, model.ds, 4.0)
        smoothed = _curve_complex(smooth_z, scale=0.0038, center=LEFT * 3.1, color=EMERALD, width=2.4, close=True)
        curvature = model.curvature_by_sigma[4.0]
        peak_index = int(np.argmax(np.abs(curvature)))
        point = LEFT * 3.1 + np.array(
            [0.0038 * model.contour[peak_index].real, 0.0038 * model.contour[peak_index].imag, 0.0]
        )
        tangent = model.frenet_tangent[peak_index]
        normal = model.frenet_normal[peak_index]
        tangent_arrow = Arrow(point, point + 0.48 * np.array([tangent.real, tangent.imag, 0.0]), buff=0, color=CYAN, stroke_width=2.5)
        normal_arrow = Arrow(point, point + 0.48 * np.array([normal.real, normal.imag, 0.0]), buff=0, color=AMBER, stroke_width=2.5)
        axes = Axes(
            x_range=[0.0, 1.0, 0.2],
            y_range=[-1.05, 1.05, 1.0],
            x_length=8.1,
            y_length=1.45,
            tips=False,
            axis_config={"color": GRID, "stroke_width": 0.8, "include_numbers": False},
        ).move_to(RIGHT * 2.5 + DOWN * 1.55)
        curvature_scale = max(float(np.quantile(np.abs(model.curvature_raw), 0.98)), 1e-9)
        raw_plot = VMobject().set_points_as_corners(
            [axes.c2p(float(t), float(np.clip(k / curvature_scale, -1.0, 1.0))) for t, k in zip(model.parameter, model.curvature_raw, strict=True)]
        ).set_stroke(MUTED, width=1.2, opacity=0.8)
        smooth_values = model.curvature_by_sigma[4.0]
        smooth_plot = VMobject().set_points_as_corners(
            [axes.c2p(float(t), float(np.clip(k / curvature_scale, -1.0, 1.0))) for t, k in zip(model.parameter, smooth_values, strict=True)]
        ).set_stroke(EMERALD, width=2.1, opacity=1.0)
        p95 = VGroup(*[
            MathTex(rf"\sigma={sigma:g}\;\mathrm{{px}}:\;P_{{95}}(|\kappa|)={model.curvature_p95_by_sigma[sigma]:.4f}\;\mathrm{{px}}^{{-1}}", color=EMERALD if sigma == 4.0 else MUTED).scale(0.37)
            for sigma in (1.0, 2.0, 4.0, 8.0)
        ]).arrange(DOWN, aligned_edge=LEFT, buff=0.10).move_to(RIGHT * 3.1 + UP * 1.25)
        formula = MathTex(
            r"T=\frac{z'}{|z'|},\quad N=iT,\quad"
            r"\kappa=\frac{\Im(\overline{z'}z'')}{|z'|^3}",
            color=IVORY,
        ).scale(0.49).to_corner(UL, buff=0.28)
        gaussian = MathTex(r"z_\sigma=\mathcal F^{-1}\{e^{-\sigma^2\omega^2/2}\mathcal F\{z\}\}", color=EMERALD).scale(0.45).next_to(formula, DOWN, aligned_edge=LEFT, buff=0.14)
        warning = Text("Truncar duro en K=32 no equivale a regularizar la curvatura.", font_size=12, color=CORAL).to_edge(DOWN, buff=0.15)
        self.add(formula, gaussian, warning)
        self._play_for(5.0, Create(contour), Create(tangent_arrow))
        self._play_for(4.0, Create(normal_arrow), FadeIn(p95))
        self._play_for(5.0, Create(axes), Create(raw_plot))
        self._play_for(6.0, Transform(raw_plot, smooth_plot))
        self._play_for(5.0, FadeIn(smoothed))
        self._finish_shot(SHOT_DURATIONS_SECONDS[2])
        self._e83 = VGroup(contour, smoothed, tangent_arrow, normal_arrow, axes, raw_plot, p95, formula, gaussian, warning)

    def _shot_e8_4_bilateral_epicycles(self) -> None:
        self._begin_shot()
        assert self.model is not None
        self._play_for(1.4, FadeOut(self._e83))
        model = self.model
        index = {int(k): complex(c) for k, c in zip(model.fourier_indices, model.coefficients, strict=True)}
        c_plus, c_minus = index[1], index[-1]
        semimajor = abs(c_plus) + abs(c_minus)
        semiminor = abs(abs(c_plus) - abs(c_minus))
        theta = 0.5 * (np.angle(c_plus) + np.angle(c_minus))
        ellipse_t = np.linspace(0.0, 1.0, 361)
        ellipse_values = c_plus * np.exp(2j * np.pi * ellipse_t) + c_minus * np.exp(-2j * np.pi * ellipse_t)
        ellipse = _curve_complex(ellipse_values, scale=0.0029, center=LEFT * 2.6, color=EMERALD, width=2.7, close=True)
        plus_vector = Arrow(LEFT * 2.6, LEFT * 2.6 + np.array([0.0029*c_plus.real, 0.0029*c_plus.imag, 0.0]), buff=0, color=CYAN, stroke_width=2.0)
        minus_vector = Arrow(LEFT * 2.6, LEFT * 2.6 + np.array([0.0029*c_minus.real, 0.0029*c_minus.imag, 0.0]), buff=0, color=AMBER, stroke_width=2.0)
        ellipse_text = VGroup(
            MathTex(rf"|c_{{+1}}|={abs(c_plus):.2f}\;\mathrm{{px}},\quad |c_{{-1}}|={abs(c_minus):.2f}\;\mathrm{{px}}", color=IVORY).scale(0.40),
            MathTex(rf"a={semimajor:.2f},\quad b={semiminor:.2f}\;\mathrm{{px}},\quad\theta={np.degrees(theta):.1f}^\circ", color=EMERALD).scale(0.40),
            MathTex(rf"|c_{{+10}}|={abs(index[10]):.2f}<|c_{{-10}}|={abs(index[-10]):.2f}", color=AMBER).scale(0.40),
            MathTex(r"c_k=\frac1N\sum_{n=0}^{N-1}z[n]e^{-i2\pi kn/N},\quad c_k\neq\overline{c_{-k}}", color=CYAN).scale(0.40),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.16).move_to(RIGHT * 3.0 + UP * 1.05)
        heading = self._heading("E8.4  |  ESPECTRO BILATERAL Y RECONSTRUCCIÓN K=256")
        self.add(heading)
        self._play_for(4.0, Create(ellipse), GrowArrow(plus_vector), GrowArrow(minus_vector))
        self._play_for(7.0, FadeIn(ellipse_text))

        # The complete signed chain is evaluated from 256 modes. Four quarter-cycle
        # snapshots make the counter-rotation legible without faking the endpoint path.
        chain_center = RIGHT * 2.6 + DOWN * 0.75
        current_chain = None
        for phase in (0.0, 0.25, 0.50, 0.75):
            next_chain, endpoint = _epicycle_snapshot(
                model,
                parameter=phase,
                center=chain_center,
                scale=0.0022,
                count=513,
            )
            if current_chain is None:
                current_chain = next_chain
                self._play_for(6.0, FadeIn(current_chain))
            else:
                self._play_for(4.0, Transform(current_chain, next_chain))
        assert current_chain is not None
        t = np.linspace(0.0, 1.0, 2048, endpoint=False)
        trace = _curve_complex(model.reconstruct(t, order=256), scale=0.0022, center=chain_center, color=EMERALD, width=2.2, close=True)
        error_lines = VGroup(*[
            MathTex(rf"K={order:>3}:\;\varepsilon_{{RMS}}={model.reconstruction_rms[order]:.3f}\;\mathrm{{px}}", color=EMERALD if order == 256 else MUTED).scale(0.34)
            for order in (1, 8, 32, 64, 128, 256)
        ]).arrange(DOWN, aligned_edge=LEFT, buff=0.06).move_to(RIGHT * 2.8 + DOWN * 2.4)
        self._play_for(6.0, Create(trace), FadeIn(error_lines))
        self._play_for(3.0, FadeOut(current_chain), FadeIn(trace))
        self._finish_shot(SHOT_DURATIONS_SECONDS[3])
        self._e84 = VGroup(ellipse, plus_vector, minus_vector, ellipse_text, current_chain, trace, error_lines, heading)

    def _shot_e8_5_handoff_to_z_plane(self) -> None:
        self._begin_shot()
        assert self.model is not None
        self._play_for(1.4, FadeOut(self._e84))
        circle_center = LEFT * 2.6
        unit_circle = Circle(radius=1.24, color=IVORY, stroke_width=2.8).move_to(circle_center)
        unit_label = MathTex(r"|z|=1", color=CYAN).scale(0.62).next_to(unit_circle, DOWN, buff=0.18)
        plane_axes = Axes(
            x_range=[-2.8, 2.8, 1.0],
            y_range=[-1.8, 1.8, 1.0],
            x_length=5.0,
            y_length=3.2,
            tips=False,
            axis_config={"color": GRID, "stroke_width": 0.9, "include_numbers": False},
        ).move_to(RIGHT * 2.35)
        left_region = Polygon(
            plane_axes.c2p(-2.8, -1.8),
            plane_axes.c2p(0.0, -1.8),
            plane_axes.c2p(0.0, 1.8),
            plane_axes.c2p(-2.8, 1.8),
            color=CYAN,
            fill_color=CYAN,
            fill_opacity=0.12,
            stroke_opacity=0.2,
        )
        imaginary_axis = DashedLine(plane_axes.c2p(0, -1.8), plane_axes.c2p(0, 1.8), color=CYAN, stroke_width=2.0)
        plane_label = MathTex(r"\Re(s)<0", color=CYAN).scale(0.62).next_to(plane_axes, UP, buff=0.16)
        handoff = Text("ESCENA 9  →  MAPEO CONFORME AL DISCO UNITARIO", font_size=15, color=AMBER).to_edge(DOWN, buff=0.18)
        final_note = MathTex(r"s\text{-plane}\quad\longrightarrow\quad\text{disco }|z|<1", color=IVORY).scale(0.54).move_to(RIGHT * 2.4 + DOWN * 2.55)
        self._play_for(5.0, Create(unit_circle), FadeIn(unit_label))
        self._play_for(8.0, Create(plane_axes), FadeIn(left_region), Create(imaginary_axis), Write(plane_label))
        self._play_for(5.0, Write(final_note))
        self._play_for(4.0, FadeIn(handoff))
        self._finish_shot(SHOT_DURATIONS_SECONDS[4])


def _gaussian_smooth_for_scene(z: np.ndarray, ds: float, sigma_px: float) -> np.ndarray:
    frequency = np.fft.fftfreq(z.size, d=ds)
    transfer = np.exp(-2.0 * np.pi**2 * sigma_px**2 * frequency**2)
    return np.fft.ifft(np.fft.fft(z) * transfer)


if __name__ == "__main__":
    print(f"Scene 08 allocation: {SCENE_DURATION_SECONDS:.1f}s / {SCENE_FRAME_COUNT:,} frames @ {SCENE_FPS} fps")
    print("Shot frames:", SHOT_FRAME_COUNTS)
