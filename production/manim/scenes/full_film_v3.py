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
    BLUE,
    DOWN,
    DEGREES,
    LEFT,
    ORIGIN,
    RED,
    RIGHT,
    UP,
    WHITE,
    Arrow,
    Axes,
    Circle,
    DashedLine,
    DecimalNumber,
    Dot,
    Ellipse,
    FadeIn,
    FadeOut,
    ImageMobject,
    Line,
    MathTex,
    Surface,
    ThreeDAxes,
    ThreeDScene,
    ParametricFunction,
    Polygon,
    Rectangle,
    Square,
    SurroundingRectangle,
    Tex,
    ValueTracker,
    VGroup,
    VMobject,
    Write,
    always_redraw,
    interpolate_color,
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

    def _build_visual(self, shot: dict, tracker: ValueTracker) -> VGroup:
        family = shot["visual_family"]
        if family in {
            "thermal_diffusion", "eigenmodes", "fourier_series", "gibbs_convergence",
            "functional_spaces", "continuous_fourier_limit", "plancherel_distributions",
            "spectral_leakage_windows", "bode_fir_iir", "moving_average_notches",
            "naval_microgrid", "tokamak_mse", "pmsm_identification", "one_bit_psd",
            "vehicle_mr_suspension", "nlse_tdse", "gabor_heisenberg_uncertainty",
        }:
            return self._wave_family(family, tracker)
        if family == "nautilus_epicycles":
            return self._nautilus_family(family, tracker)
        if family in {
            "complex_phasors", "epicycle_reconstruction", "complex_residues",
            "dtft_dft_roots", "laplace_z_mapping", "roc_bibo",
            "orbital_synthesis", "quaternion_bearings", "drude_von_neumann",
        }:
            return self._complex_family(family, tracker)
        if family in {"orthogonal_projection", "bessel_parseval", "convolution_dpss"}:
            return self._projection_family(family, tracker)
        if family in {"fourier_matrix", "fft_butterflies", "directed_graph_fourier_hilbert"}:
            return self._discrete_algebra_family(family, tracker)
        if family in {"nautilus_source_boundary", "nautilus_contour", "nautilus_arclength_sampling", "nautilus_dft", "nautilus_full_cycle"}:
            return self._nautilus_family(family, tracker)
        if family in {"dirac_sampling_comb", "nyquist_aliasing", "ssvep_bci", "fbg_generator", "medical_industrial_imaging", "cdi_rasm"}:
            return self._sampling_engineering_family(family, tracker)
        if family in {"epistemic_gap_inventory"}:
            return self._gap_inventory_family(tracker)
        return self._wave_family(family, tracker)

    def _wave_family(self, family: str, tracker: ValueTracker) -> VGroup:
        x_range = (-math.pi, math.pi)
        axes = _axes(x_range, (-1.4, 1.4), x_length=9.4, y_length=3.9)
        x_values = np.linspace(x_range[0], x_range[1], 700)
        def wave(x: np.ndarray) -> np.ndarray:
            if family == "thermal_diffusion":
                t = 0.08 + 0.92 * tracker.get_value()
                result = np.zeros_like(x)
                for n in range(1, 10, 2):
                    result += (4 / (n * math.pi)) * np.sin(n * x) * np.exp(-0.16 * n * n * t)
                return result
            if family == "eigenmodes":
                t = 0.08 + 1.5 * tracker.get_value()
                return sum(np.sin(n * x) * np.exp(-0.075 * n * n * t) / n for n in range(1, 6))
            if family == "fourier_series":
                harmonic_count = 1 + int(8 * tracker.get_value())
                return (4 / math.pi) * sum(
                    np.sin(n * x) / n for n in range(1, 2 * harmonic_count, 2)
                )
            if family == "gibbs_convergence":
                count = 3 + int(28 * tracker.get_value())
                return (4 / math.pi) * sum(np.sin(n * x) / n for n in range(1, 2 * count, 2))
            if family == "functional_spaces":
                decay = 0.12 + 1.05 * tracker.get_value()
                return np.exp(-decay * np.abs(x)) * np.cos(2 * x)
            if family == "continuous_fourier_limit":
                return np.sinc(x / math.pi) * np.cos(2.2 * x)
            if family == "plancherel_distributions":
                return np.exp(-0.75 * x * x) * np.cos(2.5 * x)
            if family == "spectral_leakage_windows":
                window = 0.5 - 0.5 * np.cos(2 * math.pi * (x - x_range[0]) / (x_range[1] - x_range[0]))
                return window * np.sin(7.4 * x + 0.3)
            if family == "bode_fir_iir":
                omega = np.abs(x) + 0.1
                return 1 / np.sqrt(1 + omega ** 4)
            if family == "moving_average_notches":
                omega = x
                numerator = np.sin(4 * omega)
                denominator = 8 * np.sin(omega / 2)
                return np.abs(np.where(np.abs(denominator) < 1e-5, 1.0, numerator / denominator))
            if family == "naval_microgrid":
                return 0.7 * np.sin(4 * x) + 0.16 * np.sin(12 * x)
            if family == "tokamak_mse":
                return 0.9 * np.sin(2 * x + 0.2) * np.cos(0.4 * x)
            if family == "pmsm_identification":
                return 0.8 * np.exp(-0.12 * (x - 0.6) ** 2) - 0.65 * np.exp(-0.11 * (x + 1.0) ** 2)
            if family == "one_bit_psd":
                return np.sign(np.sin(5 * x + 0.7)) * 0.85
            if family == "vehicle_mr_suspension":
                return 0.82 * np.sin(2.2 * x) * np.exp(-0.08 * (x + 3.1))
            if family == "nlse_tdse":
                return 1.1 / np.cosh(1.2 * x) * np.cos(1.6 * x - 2 * tracker.get_value())
            if family == "gabor_heisenberg_uncertainty":
                sigma = 0.28 + 1.0 * tracker.get_value()
                return np.exp(-(x * x) / (2 * sigma * sigma))
            return np.sin(x)
        plot = lambda: axes.plot(lambda x: float(wave(np.asarray([x]))[0]), x_range=[x_range[0], x_range[1]], color=POS, stroke_width=1.75)
        if family in {
            "thermal_diffusion", "eigenmodes", "fourier_series",
            "functional_spaces", "gibbs_convergence", "nlse_tdse",
        }:
            curve = always_redraw(plot)
        else:
            curve = plot()
        marker = always_redraw(
            lambda: Dot(
                axes.c2p(
                    x_range[0] + (x_range[1] - x_range[0]) * tracker.get_value(),
                    float(wave(np.asarray([x_range[0] + (x_range[1] - x_range[0]) * tracker.get_value()]))[0]),
                ),
                radius=0.048,
                color=COEF,
            )
        )
        reference = DashedLine(axes.c2p(x_range[0], 0), axes.c2p(x_range[1], 0), color=GRID, stroke_width=0.7)
        return VGroup(axes, reference, curve, marker)

    def _complex_family(self, family: str, tracker: ValueTracker) -> VGroup:
        center = ORIGIN + UP * 0.05
        radius = 2.45
        unit = Circle(radius=radius, color=MUTED, stroke_width=1.05).move_to(center)
        real_axis = Line(center + LEFT * 4.4, center + RIGHT * 4.4, color=GRID, stroke_width=0.8)
        imag_axis = Line(center + DOWN * 3.2, center + UP * 3.2, color=GRID, stroke_width=0.8)
        if family == "epicycle_reconstruction":
            # The Nautilus SVG is the independent contour reference.  Its
            # 4096 arc-length samples are transformed to a normalized complex
            # signal; coefficients are computed from these samples, never
            # reused to manufacture the reference curve.
            samples = _nautilus_samples(4096)
            samples = samples - np.mean(samples)
            samples = samples / max(float(np.max(np.abs(samples))), 1e-12)
            modes, coefficients = discrete_fourier_spectrum(samples)
            phases = np.arange(len(samples), dtype=np.float64) / len(samples)
            selected = np.abs(modes) <= 32
            selected_modes = modes[selected]
            selected_coefficients = coefficients[selected]
            magnitude_order = np.argsort(-np.abs(selected_coefficients), kind="stable")
            selected_modes = selected_modes[magnitude_order]
            selected_coefficients = selected_coefficients[magnitude_order]
            basis = np.exp(
                2j * np.pi * np.outer(phases, selected_modes.astype(np.float64))
            )
            display_stride = 4
            display_basis = basis[::display_stride]
            model_scale = 2.25
            anchor = LEFT * 2.25 + UP * 0.58

            def to_scene_points(values: np.ndarray) -> np.ndarray:
                points = np.column_stack((
                    anchor[0] + values.real * model_scale,
                    anchor[1] + values.imag * model_scale,
                    np.zeros(len(values)),
                ))
                return np.vstack((points, points[0]))

            target_trace = _polyline(
                to_scene_points(samples[::display_stride]),
                color=MUTED,
                width=1.0,
            ).set_stroke(opacity=0.38)
            cutoffs = (1, 3, 9, 32)
            exact_rmse = [
                contour_rmse(samples, fourier_partial_sum(samples, cutoff))
                for cutoff in cutoffs
            ]

            def smoothstep(value: float) -> float:
                bounded = float(np.clip(value, 0.0, 1.0))
                return bounded * bounded * (3.0 - 2.0 * bounded)

            def coefficient_weights(progress: float) -> np.ndarray:
                weights = np.zeros(len(selected_modes), dtype=np.float64)
                for index, mode in enumerate(selected_modes):
                    order = abs(int(mode))
                    if order <= 1:
                        weights[index] = 1.0
                    elif order <= 3:
                        weights[index] = smoothstep((progress - 0.18) / 0.18)
                    elif order <= 9:
                        weights[index] = smoothstep((progress - 0.40) / 0.22)
                    else:
                        weights[index] = smoothstep((progress - 0.66) / 0.24)
                return weights

            def reconstruction(progress: float) -> tuple[np.ndarray, np.ndarray, float]:
                weights = coefficient_weights(progress)
                reconstructed = basis @ (selected_coefficients * weights)
                error = contour_rmse(samples, reconstructed)
                return weights, reconstructed, error

            def stage_position(progress: float) -> float:
                if progress < 0.18:
                    return 0.0
                if progress < 0.36:
                    return (progress - 0.18) / 0.18
                if progress < 0.40:
                    return 1.0
                if progress < 0.62:
                    return 1.0 + (progress - 0.40) / 0.22
                if progress < 0.66:
                    return 2.0
                if progress < 0.90:
                    return 2.0 + (progress - 0.66) / 0.24
                return 3.0

            def build_reconstruction_curve() -> VMobject:
                _, values, _ = reconstruction(tracker.get_value())
                return _polyline(
                    to_scene_points(values[::display_stride]),
                    color=RECON,
                    width=1.8,
                )

            reconstructed_curve = always_redraw(build_reconstruction_curve)

            def build_fourier_chain() -> VGroup:
                progress = tracker.get_value()
                weights, _, _ = reconstruction(progress)
                phase = 3.0 * progress
                point = 0.0 + 0.0j
                objects = VGroup()
                for mode, coefficient, weight in zip(
                    selected_modes, selected_coefficients, weights, strict=True
                ):
                    vector = (
                        coefficient
                        * np.exp(2j * np.pi * int(mode) * phase)
                        * float(weight)
                    )
                    endpoint = point + vector
                    start_xy = anchor + np.array([
                        point.real * model_scale,
                        point.imag * model_scale,
                        0.0,
                    ])
                    end_xy = anchor + np.array([
                        endpoint.real * model_scale,
                        endpoint.imag * model_scale,
                        0.0,
                    ])
                    vector_length = float(abs(vector) * model_scale)
                    visibility = float(np.clip((vector_length - 0.004) / 0.026, 0.0, 1.0))
                    semantic_color = POS if int(mode) >= 0 else NEG
                    circle = Circle(
                        radius=max(vector_length, 0.001),
                        color=MUTED,
                        stroke_width=0.55,
                    ).move_to(start_xy)
                    circle.set_stroke(opacity=visibility)
                    line_end = end_xy if vector_length > 0.001 else start_xy + RIGHT * 0.001
                    vector_line = Line(
                        start_xy,
                        line_end,
                        color=semantic_color,
                        stroke_width=1.05,
                    ).set_stroke(opacity=visibility)
                    objects.add(circle, vector_line)
                    point = endpoint
                tip = anchor + np.array([
                    point.real * model_scale,
                    point.imag * model_scale,
                    0.0,
                ])
                objects.add(Dot(tip, color="#FFD84D", radius=0.075))
                return objects

            chain = always_redraw(build_fourier_chain)
            graph_max = max(exact_rmse) * 1.22
            graph = Axes(
                x_range=[0, 3, 1],
                y_range=[0, graph_max, graph_max / 2.0],
                x_length=4.05,
                y_length=1.12,
                axis_config={"color": MUTED, "stroke_width": 0.75},
                tips=False,
            ).move_to(RIGHT * 2.65 + DOWN * 1.12)
            rmse_points = np.asarray([
                graph.c2p(float(index), float(error))
                for index, error in enumerate(exact_rmse)
            ])
            rmse_curve = _polyline(rmse_points, color=COEF, width=1.8)
            rmse_nodes = VGroup(*[
                Dot(point, color=COEF, radius=0.045)
                for point in rmse_points
            ])
            k_labels = VGroup(*[
                MathTex(fr"K={cutoff}", font_size=13, color=INK).next_to(
                    graph.c2p(float(index), 0.0), DOWN, buff=0.06
                )
                for index, cutoff in enumerate(cutoffs)
            ])
            rmse_title = MathTex(
                r"\operatorname{RMSE}(K)", font_size=18, color=INK
            ).next_to(graph, UP, buff=0.08).align_to(graph, LEFT)

            def build_rmse_marker() -> Dot:
                progress = tracker.get_value()
                _, _, error = reconstruction(progress)
                position = stage_position(progress)
                return Dot(
                    graph.c2p(position, error),
                    color="#FFD84D",
                    radius=0.065,
                )

            rmse_marker = always_redraw(build_rmse_marker)

            def build_rmse_readout() -> VGroup:
                _, _, error = reconstruction(tracker.get_value())
                label = MathTex(r"\operatorname{RMSE}=", font_size=15, color=INK)
                value = DecimalNumber(
                    error,
                    num_decimal_places=4,
                    font_size=16,
                    color="#FFD84D",
                )
                return VGroup(label, value).arrange(RIGHT, buff=0.08).next_to(
                    rmse_title, RIGHT, buff=0.22
                )

            rmse_readout = always_redraw(build_rmse_readout)
            return VGroup(
                target_trace,
                reconstructed_curve,
                chain,
                graph,
                rmse_curve,
                rmse_nodes,
                k_labels,
                rmse_title,
                rmse_marker,
                rmse_readout,
            )
        if family == "orbital_synthesis":
            orbital_radii = (0.62, 1.12, 1.66, 2.24, 2.86)
            orbitals = VGroup()
            tracers = VGroup()
            for index, radius in enumerate(orbital_radii):
                curve = Ellipse(
                    width=2.0 * radius,
                    height=1.35 * radius,
                    color=(POS, NEG, COEF, RECON, VIOLET)[index],
                    stroke_width=0.8 if index < 4 else 1.35,
                ).rotate(0.17 * index)
                orbitals.add(curve)
                def make_tracer(curve=curve, index=index):
                    return Dot(
                        curve.point_from_proportion((tracker.get_value() * (1.0 + 0.08 * index)) % 1.0),
                        color=(POS, NEG, COEF, RECON, VIOLET)[index],
                        radius=0.045 + 0.012 * index,
                    )
                tracers.add(always_redraw(make_tracer))
            center = Dot(ORIGIN, color=INK, radius=0.075)
            return VGroup(orbitals, tracers, center)
        if family == "complex_phasors":
            # Complex coefficients begin as a conjugate pair and evolve
            # continuously into a non-conjugate pair.  Their phases determine
            # the inclined ellipse; no arbitrary scene rotation is applied.
            positive_coefficient = 1.48 * np.exp(0.35j)
            negative_start = np.conjugate(positive_coefficient)
            negative_end = 1.02 * np.exp(1.10j)

            def coefficients() -> tuple[complex, complex]:
                return interpolate_phasor_coefficients(
                    tracker.get_value(),
                    positive_coefficient=positive_coefficient,
                    negative_start=negative_start,
                    negative_end=negative_end,
                )

            def vectors() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
                positive, negative = coefficients()
                return complex_phasor_vectors(
                    6.0 * math.pi * tracker.get_value(),
                    positive_coefficient=positive,
                    negative_coefficient=negative,
                )

            theta_samples = np.linspace(0.0, 2.0 * math.pi, 361)
            locus = always_redraw(
                lambda: _polyline(
                    center + complex_phasor_locus(
                        theta_samples,
                        positive_coefficient=coefficients()[0],
                        negative_coefficient=coefficients()[1],
                    ),
                    color=COEF,
                    width=1.35,
                )
            )
            positive_orbit = always_redraw(
                lambda: Circle(
                    radius=abs(coefficients()[0]),
                    color=POS,
                    stroke_width=0.75,
                ).move_to(center)
            )
            negative_orbit = always_redraw(
                lambda: Circle(
                    radius=abs(coefficients()[1]),
                    color=NEG,
                    stroke_width=0.75,
                ).move_to(center)
            )
            axis = Line(
                center + LEFT * 4.45,
                center + RIGHT * 4.45,
                color=POS,
                stroke_width=1.15,
            )

            def make_vector(vector: np.ndarray, color: str, width: float) -> VGroup:
                length = float(np.linalg.norm(vector))
                visible_arrow = length >= 0.035
                endpoint = center + vector if visible_arrow else center + RIGHT * 0.035
                arrow = Arrow(
                    center,
                    endpoint,
                    buff=0,
                    color=color,
                    stroke_width=width,
                    max_tip_length_to_length_ratio=0.075,
                    max_stroke_width_to_length_ratio=7,
                ).set_opacity(1.0 if visible_arrow else 0.0)
                zero_vector_marker = Dot(
                    center if not visible_arrow else endpoint,
                    color=color,
                    radius=0.035,
                ).set_opacity(0.0 if visible_arrow else 1.0)
                return VGroup(arrow, zero_vector_marker)

            positive = always_redraw(lambda: make_vector(vectors()[0], POS, 2.6))
            negative = always_redraw(lambda: make_vector(vectors()[1], NEG, 2.25))
            resultant = always_redraw(lambda: make_vector(vectors()[2], COEF, 2.4))
            yellow_endpoint = always_redraw(
                lambda: Dot(center + vectors()[2], color="#FFD84D", radius=0.095)
            )
            origin = Dot(center, color=INK, radius=0.055)
            return VGroup(
                axis,
                imag_axis,
                positive_orbit,
                negative_orbit,
                locus,
                positive,
                negative,
                resultant,
                yellow_endpoint,
                origin,
            )
        if family in {"epicycle_reconstruction", "nautilus_epicycles"}:
            first = always_redraw(
                lambda: Arrow(
                    center,
                    center + radius * np.array([math.cos(6 * math.pi * tracker.get_value()), math.sin(6 * math.pi * tracker.get_value()), 0]),
                    buff=0, color=POS, stroke_width=2.0, max_tip_length_to_length_ratio=0.06,
                )
            )
            second = always_redraw(
                lambda: Arrow(
                    center,
                    center + radius * np.array([math.cos(-6 * math.pi * tracker.get_value() + 0.55), math.sin(-6 * math.pi * tracker.get_value() + 0.55), 0]),
                    buff=0, color=NEG, stroke_width=1.7, max_tip_length_to_length_ratio=0.06,
                )
            )
            resultant = always_redraw(
                lambda: Line(first.get_end(), second.get_end(), color=COEF, stroke_width=1.35)
            )
            return VGroup(real_axis, imag_axis, unit, first, second, resultant)
        if family == "complex_residues":
            # A fully specified meromorphic example:
            # F(z)=1/((z-i)(z-(1+i))), with residues -1 and +1.
            # Its domain coloring is computed from SciPy/NumPy field samples;
            # poles, axes and contour all use the same complex-to-scene map.
            real_bounds = (-2.5, 2.5)
            imag_bounds = (-0.2, 2.6)
            field_grid = ComplexPlaneGrid(
                *real_bounds,
                *imag_bounds,
                columns=600,
                rows=336,
            )
            symbolic_z = sp.symbols("z")
            symbolic_function = 1 / (
                (symbolic_z - sp.I) * (symbolic_z - 1 - sp.I)
            )
            poles = (sp.I, 1 + sp.I)
            residues = complex_residues(symbolic_function, symbolic_z, poles)
            if not np.allclose(residues, (-1.0, 1.0), rtol=0.0, atol=1e-12):
                raise RuntimeError(
                    f"SymPy residue validation failed for the contour model: {residues}."
                )
            numerical_function = lambdify_complex_expression(
                symbolic_function,
                symbolic_z,
            )
            field = sample_complex_field(numerical_function, field_grid)
            rgba = domain_coloring(
                field.values,
                colormap="twilight",
                magnitude_quantiles=(0.02, 0.985),
                contour_bands=0,
            )
            field_image = ImageMobject(
                np.asarray(np.clip(np.flip(rgba, axis=0), 0.0, 1.0) * 255.0, dtype=np.uint8)
            )
            x_length = 7.5
            y_length = x_length * (
                (imag_bounds[1] - imag_bounds[0])
                / (real_bounds[1] - real_bounds[0])
            )
            axes = Axes(
                x_range=[real_bounds[0], real_bounds[1], 1.0],
                y_range=[imag_bounds[0], imag_bounds[1], 0.5],
                x_length=x_length,
                y_length=y_length,
                axis_config={"color": INK, "stroke_width": 0.8},
                tips=False,
            ).move_to(center)
            field_image.set_width(x_length)
            field_image.set_height(y_length)
            field_image.move_to(
                axes.c2p(
                    (real_bounds[0] + real_bounds[1]) / 2.0,
                    (imag_bounds[0] + imag_bounds[1]) / 2.0,
                )
            )
            contour = ParametricFunction(
                lambda theta: axes.c2p(
                    2.0 * math.cos(theta),
                    2.0 * math.sin(theta),
                ),
                t_range=[0.0, math.pi],
                color=COEF,
                stroke_width=1.8,
            )
            contour_closure = Line(
                axes.c2p(-2.0, 0.0),
                axes.c2p(2.0, 0.0),
                color=COEF,
                stroke_width=1.8,
            )
            pole_a = Dot(axes.c2p(0.0, 1.0), color=ERROR, radius=0.085)
            pole_b = Dot(axes.c2p(1.0, 1.0), color=ERROR, radius=0.085)
            pole_labels = VGroup(
                MathTex(r"z=i", font_size=15, color=INK).next_to(
                    pole_a, LEFT, buff=0.12
                ),
                MathTex(r"z=1+i", font_size=15, color=INK).next_to(
                    pole_b, RIGHT, buff=0.12
                ),
            )
            function_label = MathTex(
                r"\widehat f(z)=\frac{1}{(z-i)(z-1-i)}",
                font_size=18,
                color=INK,
            ).move_to(axes.c2p(0.0, 2.34))
            def contour_point(progress: float) -> np.ndarray:
                # Traverse the upper semicircle, then close along the real axis.
                arc_fraction = 0.72
                if progress <= arc_fraction:
                    theta = math.pi * progress / arc_fraction
                    return axes.c2p(2.0 * math.cos(theta), 2.0 * math.sin(theta))
                line_fraction = (progress - arc_fraction) / (1.0 - arc_fraction)
                return axes.c2p(-2.0 + 4.0 * line_fraction, 0.0)

            tracer = always_redraw(
                lambda: Dot(
                    contour_point(tracker.get_value()),
                    color=WHITE,
                    radius=0.065,
                )
            )
            return VGroup(
                field_image,
                axes,
                contour,
                contour_closure,
                pole_a,
                pole_b,
                pole_labels,
                function_label,
                tracer,
            )
        if family in {"laplace_z_mapping", "roc_bibo"}:
            stable = Circle(radius=1.55, color=RECON, stroke_width=1.6).move_to(center)
            poles = VGroup(
                Dot(center + RIGHT * 0.65, color=ERROR, radius=0.075),
                Dot(center + LEFT * 1.9, color=ERROR, radius=0.075),
                Dot(center + UP * 0.9 + LEFT * 0.3, color=ERROR, radius=0.075),
            )
            zeros = VGroup(
                Circle(radius=0.07, color=POS).move_to(center + LEFT * 0.4 + DOWN * 0.3),
                Circle(radius=0.07, color=POS).move_to(center + RIGHT * 0.35 + UP * 0.5),
            )
            moving = always_redraw(lambda: Dot(center + 2.2 * np.array([math.cos(6 * math.pi * tracker.get_value()), math.sin(6 * math.pi * tracker.get_value()), 0]), color=COEF, radius=0.055))
            return VGroup(real_axis, imag_axis, stable, poles, zeros, moving)
        if family == "quaternion_bearings":
            orbit = Ellipse(width=4.7, height=2.3, color=VIOLET, stroke_width=1.7).move_to(center)
            orbit.rotate(0.4)
            trail = always_redraw(lambda: Dot(orbit.point_from_proportion((3.0 * tracker.get_value()) % 1.0), color=COEF, radius=0.06))
            return VGroup(real_axis, imag_axis, orbit, trail)
        if family == "drude_von_neumann":
            curve = ParametricFunction(
                lambda t: np.array([t, 0.72 * math.sin(1.8 * t) * math.exp(-0.06 * t * t), 0]),
                t_range=[-3.2, 3.2], color=VIOLET, stroke_width=1.7,
            )
            dot = always_redraw(lambda: Dot(curve.point_from_proportion((3.0 * tracker.get_value()) % 1.0), color=COEF, radius=0.06))
            return VGroup(real_axis, imag_axis, unit, curve, dot)
        return VGroup(real_axis, imag_axis, unit)

    def _projection_family(self, family: str, tracker: ValueTracker) -> VGroup:
        if family == "bessel_parseval":
            bar_width = 9.30
            bar_height = 0.38
            x_left = -4.65
            y_bessel = 0.72
            y_parseval = -0.72

            bessel_track = Rectangle(
                width=bar_width, height=bar_height,
                stroke_color=INK, stroke_width=0.9,
            ).move_to([x_left + bar_width / 2, y_bessel, 0])
            parseval_track = Rectangle(
                width=bar_width, height=bar_height,
                stroke_color=INK, stroke_width=0.9,
            ).move_to([x_left + bar_width / 2, y_parseval, 0])

            bessel_fill = always_redraw(
                lambda: Rectangle(
                    width=bar_width * (0.12 + 0.56 * tracker.get_value()),
                    height=bar_height,
                    fill_color=POS, fill_opacity=0.88, stroke_width=0,
                ).move_to([
                    x_left + bar_width * (0.12 + 0.56 * tracker.get_value()) / 2,
                    y_bessel, 0,
                ])
            )
            parseval_fill = always_redraw(
                lambda: Rectangle(
                    width=bar_width * (0.08 + 0.92 * tracker.get_value()),
                    height=bar_height,
                    fill_color=RECON, fill_opacity=0.88, stroke_width=0,
                ).move_to([
                    x_left + bar_width * (0.08 + 0.92 * tracker.get_value()) / 2,
                    y_parseval, 0,
                ])
            )
            bessel_label = Tex(r"\text{BESSEL}", font_size=17, color=POS)
            bessel_label.move_to([x_left + 0.65, y_bessel + 0.48, 0])
            parseval_label = Tex(r"\text{PARSEVAL}", font_size=17, color=RECON)
            parseval_label.move_to([x_left + 0.65, y_parseval + 0.48, 0])

            residual = Rectangle(
                width=bar_width * 0.32, height=bar_height * 0.92,
                fill_color=ERROR, fill_opacity=0.13, stroke_width=0,
            ).move_to([x_left + bar_width * 0.84, y_bessel, 0])
            return VGroup(
                bessel_track, parseval_track, bessel_fill, parseval_fill,
                bessel_label, parseval_label, residual,
            )
        if family == "convolution_dpss":
            base = Line(LEFT * 4 + DOWN, RIGHT * 4 + DOWN, color=MUTED, stroke_width=1)
            a = Polygon(LEFT * 2.4 + DOWN, LEFT * 1.3 + UP * 1.8, RIGHT * 0.0 + DOWN, color=POS, fill_opacity=0.08, stroke_width=1.5)
            b = always_redraw(
                lambda: Polygon(
                    RIGHT * (-1.5 + 2.0 * tracker.get_value()) + DOWN,
                    RIGHT * (-0.4 + 2.0 * tracker.get_value()) + UP * 1.4,
                    RIGHT * (0.8 + 2.0 * tracker.get_value()) + DOWN,
                    color=NEG, fill_opacity=0.08, stroke_width=1.5,
                )
            )
            return VGroup(base, a, b)
        # Orthogonal projection onto a rotating one-dimensional subspace.
        origin = LEFT * 2.3 + DOWN * 0.35
        x_vector = np.array([2.65, 2.15, 0.0])
        x_tip = origin + x_vector

        def decomposition():
            theta = 0.12 + 0.62 * tracker.get_value()
            direction = np.array([math.cos(theta), math.sin(theta), 0.0])
            projection_vector = float(np.dot(x_vector, direction)) * direction
            projection_tip = origin + projection_vector
            return direction, projection_tip

        subspace = always_redraw(
            lambda: Line(
                origin - 3.8 * np.array([
                    math.cos(0.12 + 0.62 * tracker.get_value()),
                    math.sin(0.12 + 0.62 * tracker.get_value()), 0.0,
                ]),
                origin + 3.8 * np.array([
                    math.cos(0.12 + 0.62 * tracker.get_value()),
                    math.sin(0.12 + 0.62 * tracker.get_value()), 0.0,
                ]),
                color=MUTED, stroke_width=1.0,
            )
        )
        x_arrow = Arrow(origin, x_tip, buff=0, color=INK, stroke_width=2.0)
        x_n = always_redraw(
            lambda: Arrow(origin, decomposition()[1], buff=0, color=POS, stroke_width=2.0)
        )
        residual = always_redraw(
            lambda: Arrow(decomposition()[1], x_tip, buff=0, color=NEG, stroke_width=1.8)
        )

        def right_angle_marker():
            direction, projection_tip = decomposition()
            remainder = x_tip - projection_tip
            remainder_norm = np.linalg.norm(remainder)
            if remainder_norm < 1e-8:
                return VGroup()
            normal = remainder / remainder_norm
            corner = projection_tip - 0.18 * direction
            return VGroup(
                Line(corner, corner + 0.18 * normal, color=COEF, stroke_width=1.0),
                Line(corner + 0.18 * normal, projection_tip, color=COEF, stroke_width=1.0),
            )

        right_angle = always_redraw(right_angle_marker)
        return VGroup(subspace, x_arrow, x_n, residual, right_angle)

    def _discrete_algebra_family(self, family: str, tracker: ValueTracker) -> VGroup:
        if family == "fourier_matrix":
            cells = VGroup()
            size = 0.38
            for row in range(8):
                for col in range(8):
                    phase = 2 * math.pi * row * col / 8
                    color = interpolate_color(BLUE, RED, 0.5 + 0.5 * math.sin(phase))
                    cell = Square(side_length=size, stroke_color=GRID, stroke_width=0.45, fill_color=color, fill_opacity=0.9)
                    cell.move_to(np.array([(col - 3.5) * size, (3.5 - row) * size, 0]))
                    cells.add(cell)
            focus = always_redraw(lambda: SurroundingRectangle(cells[int(7 * tracker.get_value()) * 8:int(7 * tracker.get_value()) * 8 + 8], color=COEF, buff=0.05, stroke_width=1.2))
            return VGroup(cells, focus)
        if family == "fft_butterflies":
            dots = VGroup()
            edges = VGroup()
            stages = 4
            for stage in range(stages + 1):
                x = -4.2 + stage * 2.1
                for node in range(8):
                    y = (3.5 - node) * 0.82
                    dots.add(Dot([x, y, 0], color=INK, radius=0.045))
            for stage in range(stages):
                for node in range(8):
                    src = np.array([-4.2 + stage * 2.1, (3.5 - node) * 0.82, 0])
                    partner = node ^ (1 << stage)
                    dst = np.array([-4.2 + (stage + 1) * 2.1, (3.5 - partner) * 0.82, 0])
                    edges.add(Line(src, dst, color=POS if node < partner else NEG, stroke_width=0.9, stroke_opacity=0.8))
            tracer = always_redraw(lambda: Dot([-4.2 + 8.4 * tracker.get_value(), 1.2 * math.sin(6 * math.pi * tracker.get_value()), 0], color=COEF, radius=0.065))
            return VGroup(edges, dots, tracer)
        # Directed graph: a cycle basis with a second, denser edge layer.
        nodes = VGroup()
        edges = VGroup()
        pts = []
        for k in range(20):
            a = 2 * math.pi * k / 20
            p = np.array([2.75 * math.cos(a), 2.75 * math.sin(a), 0])
            pts.append(p)
            nodes.add(Dot(p, color=POS, radius=0.055))
        for k in range(20):
            edges.add(Line(pts[k], pts[(k + 1) % 20], color=MUTED, stroke_width=0.8))
            edges.add(Line(pts[k], pts[(k + 5) % 20], color=VIOLET, stroke_width=0.55, stroke_opacity=0.7))
        active = always_redraw(lambda: Dot(pts[int(tracker.get_value() * 19)], color=COEF, radius=0.09))
        return VGroup(edges, nodes, active)

    def _nautilus_family(self, family: str, tracker: ValueTracker) -> VGroup:
        z = _nautilus_samples()
        scale = 4.8 / max(np.max(np.abs(z.real)), np.max(np.abs(z.imag)), 1)
        centered = np.column_stack((z.real * scale, z.imag * scale, np.zeros(len(z))))
        full_curve = _polyline(centered, color=INK, width=1.55)
        if family == "nautilus_source_boundary":
            photo = ImageMobject(str(_nautilus_photo()))
            photo.scale_to_fit_width(6.0).shift(LEFT * 2.7)
            contour = full_curve.copy().scale(0.86).shift(RIGHT * 2.7)
            cursor = always_redraw(
                lambda: Dot(
                    contour.point_from_proportion((3.0 * tracker.get_value()) % 1.0),
                    color=COEF, radius=0.075,
                )
            )
            return VGroup(photo, contour, cursor)
        if family == "nautilus_contour":
            cursor = always_redraw(
                lambda: Dot(
                    full_curve.point_from_proportion((3.0 * tracker.get_value()) % 1.0),
                    color=POS, radius=0.07,
                )
            )
            return VGroup(full_curve, cursor)
        if family == "nautilus_arclength_sampling":
            sample_indices = np.linspace(0, len(centered) - 1, 128, dtype=int)
            dots = VGroup(*[Dot(centered[i], color=COEF, radius=0.025) for i in sample_indices])
            cursor = always_redraw(lambda: Dot(centered[int((3.0 * tracker.get_value() % 1.0) * (len(centered) - 1))], color=POS, radius=0.075))
            return VGroup(full_curve, dots, cursor)
        if family == "nautilus_dft":
            coefficients = np.fft.fft(z) / len(z)
            bins = np.fft.fftfreq(len(z)) * len(z)
            order = np.argsort(np.abs(coefficients))[-36:]
            bars = VGroup()
            for index, k in enumerate(order):
                height = min(2.6, 2.6 * abs(coefficients[k]) / max(abs(coefficients[order]), default=1))
                x_position = (index - 17.5) * 0.18
                bar_color = POS if bins[k] >= 0 else NEG

                def build_bar(
                    x_position=x_position,
                    height=height,
                    bar_color=bar_color,
                ):
                    grown_height = max(0.02, height * (0.06 + 0.94 * tracker.get_value()))
                    bar = Rectangle(
                        width=0.07, height=grown_height,
                        fill_color=bar_color, fill_opacity=0.9, stroke_width=0,
                    )
                    return bar.move_to(
                        np.array([x_position, -1.6 + grown_height / 2, 0])
                    )

                bars.add(always_redraw(build_bar))
            scan = always_redraw(
                lambda: Line(
                    [-3.25 + 6.5 * tracker.get_value(), -1.72, 0],
                    [-3.25 + 6.5 * tracker.get_value(), 1.15, 0],
                    color=COEF, stroke_width=0.9,
                )
            )
            return VGroup(bars, scan)
        # True head-to-tail complex epicycle chain, ordered by coefficient magnitude.
        coefficients = np.fft.fft(z) / len(z)
        bins = (np.fft.fftfreq(len(z)) * len(z)).astype(int)
        selected = np.argsort(np.abs(coefficients))[-32:][::-1]
        selected_modes = bins[selected]
        selected_coefficients = coefficients[selected]
        scale = 3.7 / max(float(np.max(np.abs(z))), 1e-12)

        def build_epicycle_chain() -> VGroup:
            phase = 3.0 * tracker.get_value()
            count = max(1, min(len(selected), 1 + int(31 * tracker.get_value())))
            point = 0.0 + 0.0j
            objects = VGroup()
            for mode, coefficient in zip(
                selected_modes[:count], selected_coefficients[:count], strict=True
            ):
                vector = coefficient * np.exp(2j * np.pi * int(mode) * phase)
                endpoint = point + vector
                start_xy = np.array([point.real * scale, point.imag * scale, 0.0])
                end_xy = np.array([endpoint.real * scale, endpoint.imag * scale, 0.0])
                radius = max(0.025, float(abs(vector) * scale))
                semantic_color = POS if int(mode) >= 0 else NEG
                circle = Circle(
                    radius=radius,
                    color=MUTED,
                    stroke_width=0.58,
                ).move_to(start_xy)
                vector_line = Line(
                    start_xy,
                    end_xy,
                    color=semantic_color,
                    stroke_width=1.15,
                )
                objects.add(circle, vector_line)
                point = endpoint
            tip = Dot(
                np.array([point.real * scale, point.imag * scale, 0.0]),
                color=COEF,
                radius=0.07,
            )
            objects.add(tip)
            return objects

        chain = always_redraw(build_epicycle_chain)
        target_trace = full_curve.copy().set_stroke(opacity=0.18, width=0.7)
        return VGroup(target_trace, chain)

    def _sampling_engineering_family(self, family: str, tracker: ValueTracker) -> VGroup:
        if family == "dirac_sampling_comb":
            axes = _axes((-4, 4), (-1.25, 1.25), x_length=9.0, y_length=3.6)
            wave = axes.plot(lambda x: np.sin(2.1 * x), x_range=[-4, 4], color=INK, stroke_width=1.3)
            impulses = VGroup()
            for n in range(-5, 6):
                x = n * 0.62
                impulses.add(Line(axes.c2p(x, 0), axes.c2p(x, 0.55), color=POS, stroke_width=1.4))
                impulses.add(Dot(axes.c2p(x, 0.55), color=POS, radius=0.035))
            marker = always_redraw(lambda: Dot(axes.c2p(-4 + 8 * tracker.get_value(), np.sin(2.1 * (-4 + 8 * tracker.get_value()))), color=COEF, radius=0.06))
            return VGroup(axes, wave, impulses, marker)
        if family == "nyquist_aliasing":
            axes = _axes((-math.pi, math.pi), (-1.2, 1.2), x_length=9, y_length=3.7)
            a = axes.plot(lambda x: np.sin(7 * x), x_range=[-math.pi, math.pi], color=POS, stroke_width=1.6)
            b = axes.plot(lambda x: np.sin(3 * x), x_range=[-math.pi, math.pi], color=NEG, stroke_width=1.3)
            samples = VGroup(*[
                Dot(axes.c2p(x, math.sin(7 * x)), color=COEF, radius=0.055)
                for x in np.linspace(-math.pi, math.pi, 11)
            ])

            def moving_comparison():
                x = -math.pi + 2 * math.pi * tracker.get_value()
                point_a = axes.c2p(x, math.sin(7 * x))
                point_b = axes.c2p(x, math.sin(3 * x))
                return VGroup(
                    Line(point_a, point_b, color=COEF, stroke_width=1.0),
                    Dot(point_a, color=POS, radius=0.075),
                    Dot(point_b, color=NEG, radius=0.075),
                )

            comparison = always_redraw(moving_comparison)
            return VGroup(axes, a, b, samples, comparison)
        if family == "ssvep_bci":
            head = Circle(radius=1.35, color=INK, stroke_width=1.25)
            electrodes = VGroup()
            for angle in np.linspace(0, 2 * math.pi, 9, endpoint=False):
                electrodes.add(Dot([1.1 * math.cos(angle), 1.1 * math.sin(angle), 0], color=POS, radius=0.075))
            pulse = always_redraw(lambda: Circle(radius=0.55 + 1.25 * tracker.get_value(), color=COEF, stroke_width=1.0, stroke_opacity=1 - tracker.get_value()).move_to(ORIGIN))
            return VGroup(head, electrodes, pulse)
        if family == "fbg_generator":
            stator = Circle(radius=2.1, color=MUTED, stroke_width=1.4)
            rotor = Circle(radius=0.85, color=INK, stroke_width=1.2)
            coils = VGroup(*[
                Circle(radius=0.12, color=POS, stroke_width=1.1).move_to([1.55 * math.cos(a), 1.55 * math.sin(a), 0])
                for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)
            ])
            ray = always_redraw(lambda: Line([0, 0, 0], [2.7 * math.cos(6 * math.pi * tracker.get_value()), 2.7 * math.sin(6 * math.pi * tracker.get_value()), 0], color=COEF, stroke_width=1.3))
            return VGroup(stator, rotor, coils, ray)
        if family in {"medical_industrial_imaging", "cdi_rasm"}:
            rings = VGroup(*[
                Circle(radius=r, color=POS if int(r * 10) % 2 else MUTED, stroke_width=0.85).move_to(ORIGIN)
                for r in np.linspace(0.45, 2.7, 7)
            ])
            scan_ray = always_redraw(
                lambda: Line(
                    ORIGIN,
                    2.8 * np.array([
                        math.cos(6 * math.pi * tracker.get_value()),
                        math.sin(6 * math.pi * tracker.get_value()),
                        0,
                    ]),
                    color=COEF, stroke_width=1.15,
                )
            )
            if family == "cdi_rasm":
                hole = Circle(radius=0.55, color=BACKGROUND, fill_color=BACKGROUND, fill_opacity=1, stroke_width=0)
                boundary = Circle(radius=0.56, color=ERROR, stroke_width=1.1)
                return VGroup(rings, hole, boundary, scan_ray)
            radial = VGroup(*[
                Line(ORIGIN, 2.8 * np.array([math.cos(a), math.sin(a), 0]), color=VIOLET, stroke_width=0.6)
                for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)
            ])
            return VGroup(rings, radial, scan_ray)
        return VGroup(Circle(radius=1.8, color=POS))

    def _gap_inventory_family(self, tracker: ValueTracker) -> VGroup:
        # Evidence inventory as a single full-frame mathematical ledger, not a dashboard.
        rows = [
            (r"\text{Ecuación del calor}", ERROR),
            (r"\text{Gabor--Heisenberg}", ERROR),
            (r"\text{Transformada Z}", COEF),
            (r"\text{Nautilus: }c_k,\ \mathrm{RMSE}(K)", VIOLET),
        ]
        group = VGroup()
        for index, (label, color) in enumerate(rows):
            y = 1.65 - index * 0.9
            line = Line(LEFT * 4.7 + UP * y, RIGHT * 4.7 + UP * y, color=GRID, stroke_width=0.6)
            tag = MathTex(label, font_size=30, color=INK).move_to(LEFT * 1.3 + UP * y)
            marker = Circle(radius=0.085, color=color, fill_color=color, fill_opacity=1).move_to(RIGHT * 4.1 + UP * y)
            group.add(line, tag, marker)

        focus = always_redraw(
            lambda: SurroundingRectangle(
                group[
                    min(3, int(tracker.get_value() * 4)) * 3:
                    min(3, int(tracker.get_value() * 4)) * 3 + 3
                ],
                color=COEF, buff=0.10, stroke_width=1.0,
            )
        )
        return VGroup(group, focus)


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
