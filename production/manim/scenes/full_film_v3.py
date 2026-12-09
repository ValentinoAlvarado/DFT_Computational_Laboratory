"""DFT-STUDIO V3 picture master with animated 4D complex fields.

Every shot renders a Manim parametric 3D surface derived from an SO(4)
projection, two live orthographic graphs, cyclic complex-domain coloring,
and equation-only LaTeX overlays. A family-specific smooth time law drives
the signal, Julia luminance texture, SO(4) rotation and camera path.
"""
from __future__ import annotations

import json
import math
import os
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator
from manim import (
    BLACK,
    DOWN,
    DEGREES,
    LEFT,
    RIGHT,
    UP,
    WHITE,
    Axes,
    FadeIn,
    FadeOut,
    MathTex,
    Surface,
    ThreeDAxes,
    ThreeDScene,
    ValueTracker,
    VGroup,
    VMobject,
    Write,
    linear,
)

from dft_studio.mathematics.fourier_contour import (
    contour_rmse,
    discrete_fourier_spectrum,
    fourier_partial_sum,
)
from dft_studio.mathematics.complex_domain import ComplexPlaneGrid
from dft_studio.mathematics.complex_projection import complex_projection_frame
from dft_studio.mathematics.complex_visualization import (
    domain_coloring,
    sample_complex_field,
    scalar_contour_lines,
)
from dft_studio.mathematics.temporal_functions import (
    temporal_coordinate,
    temporal_law_for_family,
)
from dft_studio.mathematics.symbolic_complex import (
    complex_residues,
    lambdify_complex_expression,
)
import sympy as sp
from dft_studio.mathematics.phasors import (
    complex_phasor_locus,
    complex_phasor_vectors,
    interpolate_phasor_coefficients,
)
from production.manim.tex_text import escape_tex_text as _escape_tex_text

ROOT = Path(__file__).resolve().parents[3]
CATALOG_PATH = ROOT / "production" / "manim" / "film_v3_shot_catalog.json"
FORMULA_PATH = ROOT / "production" / "manim" / "shot_math_v3.json"
ASSET_DIR = ROOT / "assets" / "digital-twin" / "nautilus"
NAUTILUS_SVG = ASSET_DIR / "nautilus_outer_silhouette_v3.svg"
NAUTILUS_PHOTO_B64 = ASSET_DIR / "nautilus_source_primary.webp.b64"
NAUTILUS_PHOTO = ROOT / "outputs" / "DFT_STUDIO_V3_FULL_FILM" / "_assets" / "nautilus_source_primary.webp"

INK = "#F1F3F5"
MUTED = "#82909D"
GRID = "#42505C"
HEAT = "#D9A66F"
POS = "#62D6E7"
NEG = "#E7A05B"
COEF = "#D9C17E"
RECON = "#71D4B2"
ERROR = "#DC7894"
VIOLET = "#A99BE7"
GREEN_TEAL = "#76C8B1"
BACKGROUND = BLACK

ACT_CLASSES = (1, 2, 3, 4, 5, 6)


def _catalog() -> dict:
    if not CATALOG_PATH.is_file():
        raise FileNotFoundError(CATALOG_PATH)
    data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    shots = data.get("shots", [])
    ids = [item["shot_id"] for item in shots]
    if len(ids) != 45 or len(set(ids)) != 45:
        raise ValueError(f"V3 catalog must contain 45 unique shot IDs; got {len(ids)}.")
    return data


def _formulas() -> dict[str, str]:
    if not FORMULA_PATH.is_file():
        raise FileNotFoundError(FORMULA_PATH)
    data = json.loads(FORMULA_PATH.read_text(encoding="utf-8"))
    formulas = data.get("formulas", {})
    if len(formulas) != 45:
        raise ValueError("All 45 screenplay shots must have a TeX formula entry.")
    return formulas


def _responsive_formula(expression: str) -> str:
    """Break long equations at semantic TeX separators before scaling."""
    fragments = [item.strip() for item in expression.split(r",\quad") if item.strip()]
    if len(fragments) > 1:
        return r"\begin{aligned}" + r"\\[0.14em]".join(fragments) + r"\end{aligned}"
    return expression


def _polyline(points: np.ndarray, color: str = INK, width: float = 1.5) -> VMobject:
    values = np.asarray(points, dtype=float)
    if values.ndim != 2 or values.shape[0] < 2 or values.shape[1] not in (2, 3):
        raise ValueError("A mathematical polyline requires an N×2 or N×3 array.")
    if values.shape[1] == 2:
        values = np.column_stack((values, np.zeros(len(values))))
    result = VMobject()
    result.set_points_as_corners(values)
    result.set_stroke(color=color, width=width)
    return result


def _axes(
    x_range: tuple[float, float] = (-math.pi, math.pi),
    y_range: tuple[float, float] = (-1.35, 1.35),
    x_length: float = 8.8,
    y_length: float = 3.8,
) -> Axes:
    return Axes(
        x_range=[x_range[0], x_range[1], (x_range[1] - x_range[0]) / 4],
        y_range=[y_range[0], y_range[1], (y_range[1] - y_range[0]) / 4],
        x_length=x_length,
        y_length=y_length,
        axis_config={"color": MUTED, "stroke_width": 0.85},
        tips=False,
    ).shift(UP * 0.15)


def _nautilus_points() -> np.ndarray:
    if not NAUTILUS_SVG.is_file():
        raise FileNotFoundError(NAUTILUS_SVG)
    root = ET.parse(NAUTILUS_SVG).getroot()
    path = next((node for node in root.iter() if node.tag.endswith("path")), None)
    if path is None:
        raise ValueError("Nautilus source SVG does not contain a path.")
    commands = set(re.findall(r"[A-Za-z]", path.attrib.get("d", "")))
    if not commands.issubset({"M", "L", "Z"}):
        raise ValueError(f"Unsupported Nautilus path commands: {commands}")
    numbers = [float(value) for value in re.findall(r"-?\d+(?:\.\d+)?", path.attrib.get("d", ""))]
    if len(numbers) < 8 or len(numbers) % 2:
        raise ValueError("Nautilus SVG path is malformed.")
    points = np.asarray(numbers, dtype=float).reshape(-1, 2)
    points[:, 0] -= 750.0
    points[:, 1] = 512.0 - points[:, 1]
    return points


def _nautilus_samples(count: int = 4096) -> np.ndarray:
    points = _nautilus_points()
    closed = np.vstack((points, points[0]))
    lengths = np.linalg.norm(np.diff(closed, axis=0), axis=1)
    cumulative = np.concatenate(([0.0], np.cumsum(lengths)))
    targets = np.linspace(0.0, cumulative[-1], count, endpoint=False)
    x = np.interp(targets, cumulative, closed[:, 0])
    y = np.interp(targets, cumulative, closed[:, 1])
    return x + 1j * y


def _nautilus_photo() -> Path:
    import base64
    import hashlib

    digest = "f1e9194f662148e2aedd5bc97d13a768c8910007e8becacad6be460752f29184"
    encoded = NAUTILUS_PHOTO_B64.read_text(encoding="ascii").strip()
    data = base64.b64decode(encoded, validate=True)
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Nautilus source photograph checksum mismatch.")
    NAUTILUS_PHOTO.parent.mkdir(parents=True, exist_ok=True)
    if not NAUTILUS_PHOTO.exists() or hashlib.sha256(NAUTILUS_PHOTO.read_bytes()).hexdigest() != digest:
        NAUTILUS_PHOTO.write_bytes(data)
    return NAUTILUS_PHOTO


class FullFilmAct(ThreeDScene):
    """Base scene for one act; each shot is a chronological full-frame setup."""

    act_number = 1

    def construct(self) -> None:
        self.camera.background_color = BACKGROUND
        self.set_camera_orientation(
            phi=68 * DEGREES,
            theta=-52 * DEGREES,
            zoom=0.82,
        )
        self._camera_theta = -52 * DEGREES
        self._camera_phi = 68 * DEGREES
        self._shot_index = 0
        catalog = _catalog()
        formulas = _formulas()
        shots = [shot for shot in catalog["shots"] if shot["act_number"] == self.act_number]
        if not shots:
            raise ValueError(f"No screenplay shots found for Act {self.act_number}.")
        for shot in shots:
            self._render_shot(shot, formulas[shot["shot_id"]])

    def _render_shot(self, shot: dict, formula: str) -> None:
        preview_mode = os.environ.get("DFT_STUDIO_PREVIEW") == "1"
        if preview_mode:
            duration = 14.0
        else:
            timing = shot["timing_estimate"]
            duration = (
                float(timing["estimated_narration_seconds_at_165_wpm"])
                + float(timing["contemplative_pause_seconds"])
                + float(timing["allocated_transition_seconds"])
            )
            duration = max(12.0, duration)

        tracker = ValueTracker(0.0)
        equation = MathTex(_responsive_formula(formula), font_size=34, color=WHITE)
        maximum_width = 9.4
        maximum_height = 0.92
        scale_factor = min(
            1.0,
            maximum_width / max(equation.width, 1e-9),
            maximum_height / max(equation.height, 1e-9),
        )
        if scale_factor < 1.0:
            equation.scale(scale_factor)
        equation.to_edge(DOWN, buff=0.22)

        # The 3D manifold and its two orthographic plots are generated from one
        # shared frame cache. The only fixed typography is mathematical.
        surface_group, projection_group = self._complex_projection_visual(shot, tracker)
        equation.to_edge(DOWN, buff=0.22)
        equation_top_limit = float(projection_group.get_bottom()[1]) - 0.18
        equation_available_height = equation_top_limit - float(equation.get_bottom()[1])
        if equation_available_height <= 0.20:
            raise RuntimeError(
                f"Shot {shot['shot_id']}: projection plots leave no equation band."
            )
        if equation.height > equation_available_height:
            equation.scale(equation_available_height / equation.height)
            equation.to_edge(DOWN, buff=0.22)
        if float(equation.get_top()[1]) >= equation_top_limit:
            raise RuntimeError(
                f"Shot {shot['shot_id']}: equation collides with an orthographic plot."
            )
        self.add(surface_group)
        self.add_fixed_in_frame_mobjects(projection_group, equation)

        intro_duration = 0.9
        exit_duration = 0.4
        motion_duration = max(1.0, duration - intro_duration - exit_duration)
        self.play(
            FadeIn(surface_group),
            FadeIn(projection_group),
            Write(equation),
            run_time=intro_duration,
        )

        family = str(shot["visual_family"])
        law = temporal_law_for_family(family)
        shot_phase = 2.0 * math.pi * (self._shot_index % 9) / 9.0
        camera_theta = self._camera_theta + (0.30 + 0.22 * math.cos(shot_phase))
        camera_phi = (66.0 + 8.0 * math.sin(shot_phase + 0.4)) * DEGREES
        camera_rate = lambda alpha: temporal_coordinate(float(alpha), law)

        self.move_camera(
            theta=camera_theta,
            phi=camera_phi,
            zoom=0.82 + 0.035 * math.sin(shot_phase),
            run_time=motion_duration,
            added_anims=[tracker.animate.set_value(1.0)],
            rate_func=camera_rate,
        )
        self._camera_theta = camera_theta
        self._camera_phi = camera_phi
        self._shot_index += 1

        self.play(
            FadeOut(surface_group),
            FadeOut(projection_group),
            FadeOut(equation),
            run_time=exit_duration,
        )
        self.remove_fixed_in_frame_mobjects(projection_group, equation)
        self.remove(surface_group, projection_group, equation)

    def _complex_projection_visual(
        self,
        shot: dict,
        tracker: ValueTracker,
    ) -> tuple[VGroup, VGroup]:
        """Plot the SO(4) complex manifold as one 3D surface plus two 2D graphs."""
        family = str(shot["visual_family"])
        grid = ComplexPlaneGrid(
            real_min=-0.8,
            real_max=0.8,
            imag_min=-np.pi,
            imag_max=np.pi,
            columns=41,
            rows=27,
        )

        contour_samples = None
        if family in {
            "epicycle_reconstruction",
            "nautilus_source_boundary",
            "nautilus_contour",
            "nautilus_arclength_sampling",
            "nautilus_dft",
            "nautilus_epicycles",
            "nautilus_full_cycle",
        }:
            contour_samples = _nautilus_samples(4096)

        frame_cache: dict[str, object] = {"tick": -1, "frame": None}

        def current_frame():
            tick = int(round(tracker.get_value() * 360.0))
            if tick != frame_cache["tick"]:
                frame_cache["frame"] = complex_projection_frame(
                    family,
                    grid,
                    tracker.get_value(),
                    contour_samples=contour_samples,
                )
                frame_cache["tick"] = tick
            return frame_cache["frame"]

        def color_hex(rgba: np.ndarray) -> str:
            rgb = np.asarray(np.clip(rgba[:3], 0.0, 1.0) * 255.0, dtype=np.uint8)
            return "#" + "".join(f"{int(channel):02X}" for channel in rgb)

        three_d_axes = ThreeDAxes(
            x_range=[-2.8, 2.8, 0.7],
            y_range=[-2.8, 2.8, 0.7],
            z_range=[-2.8, 2.8, 0.7],
            x_length=7.15,
            y_length=5.15,
            z_length=3.55,
            axis_config={"color": "#59677F", "stroke_width": 0.55},
            tips=False,
        ).move_to(LEFT * 1.95 + UP * 0.25)

        surface_resolution = (13, 17)

        def contour_levels(frame) -> tuple[dict, dict, np.ndarray, np.ndarray]:
            real_axis, imag_axis = grid.axes()
            magnitude_field = np.log1p(np.abs(frame.field))
            finite_magnitude = magnitude_field[frame.valid]
            magnitude_levels = np.unique(
                np.quantile(finite_magnitude, [0.35, 0.52, 0.69, 0.84])
            )
            fractal_levels = np.asarray([0.24, 0.40, 0.56, 0.72, 0.88])
            magnitude_lines = scalar_contour_lines(
                magnitude_field,
                real_axis,
                imag_axis,
                magnitude_levels,
                valid=frame.valid,
                minimum_vertices=4,
            )
            fractal_lines = scalar_contour_lines(
                frame.fractal_texture,
                real_axis,
                imag_axis,
                fractal_levels,
                valid=frame.valid,
                minimum_vertices=4,
            )
            return magnitude_lines, fractal_lines, real_axis, imag_axis

        def build_surface():
            frame = current_frame()
            real_axis, imag_axis = grid.axes()
            interpolator = RegularGridInterpolator(
                (imag_axis, real_axis),
                frame.projection3d,
                method="linear",
                bounds_error=False,
                fill_value=None,
            )

            def manifold(u: float, v: float) -> np.ndarray:
                projected = interpolator(np.asarray([[v, u]], dtype=np.float64))[0]
                return three_d_axes.c2p(*projected)

            surface = Surface(
                manifold,
                u_range=[grid.real_min, grid.real_max],
                v_range=[grid.imag_min, grid.imag_max],
                resolution=surface_resolution,
                fill_opacity=0.93,
                checkerboard_colors=False,
                stroke_color="#11182A",
                stroke_width=0.16,
            )

            face_colors: list[str] = []
            u_cells, v_cells = surface_resolution[0] - 1, surface_resolution[1] - 1
            for row in range(u_cells):
                sample_row = int(round((row + 0.5) * (frame.rgba.shape[0] - 1) / u_cells))
                for column in range(v_cells):
                    sample_column = int(
                        round((column + 0.5) * (frame.rgba.shape[1] - 1) / v_cells)
                    )
                    face_colors.append(color_hex(frame.rgba[sample_row, sample_column]))

            if len(surface.submobjects) == len(face_colors):
                for face, color in zip(surface.submobjects, face_colors, strict=True):
                    face.set_fill(color, opacity=0.94)
                    face.set_stroke(color="#080B18", opacity=0.24, width=0.12)
            else:
                surface.set_fill_by_value(
                    axes=three_d_axes,
                    colorscale=[
                        "#180C45",
                        "#343C93",
                        "#2378A5",
                        "#28B7A5",
                        "#F2D35E",
                        "#E46B42",
                        "#A82B72",
                    ],
                    axis=2,
                )

            magnitude_lines, fractal_lines, _, _ = contour_levels(frame)
            contour_group = VGroup()
            contour_palette = [
                "#69F0E5",
                "#8BE9FD",
                "#C8A2FF",
                "#F7A8D8",
                "#FFD166",
            ]

            def append_contours(line_map: dict, palette_offset: int = 0) -> None:
                for level_index, paths in enumerate(line_map.values()):
                    color = contour_palette[
                        (level_index + palette_offset) % len(contour_palette)
                    ]
                    for path in paths:
                        query = np.column_stack((path[:, 1], path[:, 0]))
                        projected = interpolator(query)
                        vertices = np.asarray(
                            [three_d_axes.c2p(*point) for point in projected],
                            dtype=np.float64,
                        )
                        if vertices.shape[0] < 2:
                            continue
                        curve = VMobject()
                        curve.set_points_as_corners(vertices)
                        curve.set_stroke(color=color, width=0.95, opacity=0.98)
                        contour_group.add(curve)

            append_contours(magnitude_lines)
            append_contours(fractal_lines, palette_offset=2)
            return VGroup(surface, contour_group)

        dynamic_surface = build_surface()
        surface_state = {"tick": frame_cache["tick"]}

        def update_surface(mobject):
            tick = int(round(tracker.get_value() * 360.0))
            if tick != surface_state["tick"]:
                mobject.become(build_surface())
                surface_state["tick"] = tick

        dynamic_surface.add_updater(update_surface)
        surface_group = VGroup(three_d_axes, dynamic_surface)

        def build_projection_panel(
            view_name: str,
            symbol: str,
            panel_center: np.ndarray,
        ) -> VGroup:
            frame = current_frame()
            values = frame.projections[view_name]
            real_axis, imag_axis = grid.axes()
            projected_interpolator = RegularGridInterpolator(
                (imag_axis, real_axis),
                values,
                method="linear",
                bounds_error=False,
                fill_value=None,
            )
            chart_axes = Axes(
                x_range=[-2.8, 2.8, 1.0],
                y_range=[-2.8, 2.8, 1.0],
                x_length=3.25,
                y_length=1.70,
                axis_config={
                    "color": "#53627A",
                    "stroke_width": 0.45,
                    "include_ticks": False,
                },
                tips=False,
            )
            curves = VGroup()
            selected_rows = np.unique(
                np.linspace(0, values.shape[0] - 1, 9, dtype=int)
            )
            for row in selected_rows:
                valid = frame.valid[row]
                points = values[row, valid]
                if points.shape[0] < 2:
                    continue
                color = color_hex(frame.rgba[row, frame.rgba.shape[1] // 2])
                curves.add(
                    chart_axes.plot_line_graph(
                        x_values=points[:, 0],
                        y_values=points[:, 1],
                        line_color=color,
                        add_vertex_dots=False,
                        stroke_width=0.9,
                    )
                )

            magnitude_lines, fractal_lines, _, _ = contour_levels(frame)
            contour_palette = [
                "#69F0E5",
                "#8BE9FD",
                "#C8A2FF",
                "#F7A8D8",
                "#FFD166",
            ]
            contour_index = 0
            for line_map in (magnitude_lines, fractal_lines):
                for paths in line_map.values():
                    color = contour_palette[contour_index % len(contour_palette)]
                    contour_index += 1
                    for path in paths:
                        query = np.column_stack((path[:, 1], path[:, 0]))
                        projected = projected_interpolator(query)
                        vertices = np.asarray(
                            [chart_axes.c2p(*point) for point in projected],
                            dtype=np.float64,
                        )
                        if vertices.shape[0] < 2:
                            continue
                        contour = VMobject()
                        contour.set_points_as_corners(vertices)
                        contour.set_stroke(color=color, width=1.0, opacity=0.98)
                        curves.add(contour)

            operator = MathTex(symbol, font_size=20, color=WHITE)
            operator.next_to(chart_axes, UP, buff=0.06)
            return VGroup(chart_axes, curves, operator).move_to(panel_center)

        def dynamic_projection_panel(
            view_name: str,
            symbol: str,
            panel_center: np.ndarray,
        ) -> VGroup:
            panel = build_projection_panel(view_name, symbol, panel_center)
            state = {"tick": frame_cache["tick"]}

            def update_panel(mobject):
                tick = int(round(tracker.get_value() * 360.0))
                if tick != state["tick"]:
                    mobject.become(
                        build_projection_panel(view_name, symbol, panel_center)
                    )
                    state["tick"] = tick

            panel.add_updater(update_panel)
            return panel

        projection_group = VGroup(
            dynamic_projection_panel(
                "xy",
                r"\Pi_{xy}",
                RIGHT * 4.72 + UP * 1.72,
            ),
            dynamic_projection_panel(
                "re_im",
                r"\Pi_{\Re F,\Im F}",
                RIGHT * 4.72 + DOWN * 1.55,
            ),
        )
        return surface_group, projection_group

class ActI(FullFilmAct):
    act_number = 1


class ActII(FullFilmAct):
    act_number = 2


class ActIII(FullFilmAct):
    act_number = 3


class ActIV(FullFilmAct):
    act_number = 4


class ActV(FullFilmAct):
    act_number = 5


class ActVI(FullFilmAct):
    act_number = 6
