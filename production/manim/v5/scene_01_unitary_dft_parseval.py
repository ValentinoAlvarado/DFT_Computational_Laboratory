"""Cinematic six-shot proof of DFT unitarity and finite Parseval."""

from __future__ import annotations

import numpy as np
from manim import (
    DEGREES,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    WHITE,
    Arrow,
    Axes,
    Circle,
    ComplexPlane,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    GrowArrow,
    LaggedStart,
    Line,
    MathTex,
    MoveAlongPath,
    Polygon,
    Prism,
    Square,
    SurroundingRectangle,
    Text,
    ThreeDAxes,
    ThreeDScene,
    Transform,
    ValueTracker,
    VGroup,
    VMobject,
    Write,
    always_redraw,
    linear,
)

from dft_studio.experiments.unitary_dft import (
    SCENE_DURATION_SECONDS,
    SHOT_DURATIONS_SECONDS,
    UnitaryDFTExperiment,
    compute_unitary_dft_experiment,
    fractional_bin_dft,
    partial_idft_reconstruction,
)

BACKGROUND = "#07111D"
GRID = "#26394C"
PHASE_PALETTE = (
    "#F45B69",
    "#F6AE2D",
    "#F9E784",
    "#7BC8A4",
    "#36A2AE",
    "#4C6FFF",
    "#8B5CF6",
    "#D66EAE",
)
CYAN = "#45C8DF"
AMBER = "#F4A261"
GREEN = "#63D6A5"
MAGENTA = "#D78BFF"


def _phase_color(value: complex) -> str:
    """Map a complex phase to a cyclic, fixed high-contrast palette."""
    phase = float(np.angle(value))
    index = int(((phase + np.pi) / (2.0 * np.pi)) * len(PHASE_PALETTE))
    return PHASE_PALETTE[index % len(PHASE_PALETTE)]


def _sample_stems(axes: Axes, values: np.ndarray) -> VGroup:
    stems = VGroup()
    for index, value in enumerate(values):
        magnitude = float(abs(value))
        point = axes.c2p(float(index) + 0.5, magnitude)
        base = axes.c2p(float(index) + 0.5, 0.0)
        color = _phase_color(complex(value))
        stems.add(
            Line(base, point, color=color, stroke_width=3.0),
            Dot(point, radius=0.045, color=color),
        )
    return stems


def _polyline(
    axes: Axes,
    values: np.ndarray,
    color: str,
    component: str = "real",
    opacity: float = 0.98,
    width: float = 2.8,
) -> VMobject:
    if component not in {"real", "imag"}:
        raise ValueError("component must be 'real' or 'imag'.")
    ordinate = np.real if component == "real" else np.imag
    points = [axes.c2p(float(index), float(ordinate(value))) for index, value in enumerate(values)]
    curve = VMobject()
    curve.set_points_as_corners(points)
    curve.set_stroke(color=color, width=width, opacity=opacity)
    return curve


class Scene01UnitaryDFTParseval(ThreeDScene):
    """Scene 1: roots of unity, orthogonality, unitarity and Parseval."""

    def construct(self) -> None:
        self.camera.background_color = BACKGROUND
        self._elapsed = 0.0
        experiment_8 = compute_unitary_dft_experiment(8)
        experiment_64 = compute_unitary_dft_experiment(64)

        self.set_camera_orientation(phi=0 * DEGREES, theta=-90 * DEGREES)
        self._shot_e1_1_roots_of_unity(experiment_8)
        self._shot_e1_2_fourier_matrix(experiment_8)
        self._shot_e1_3_orthogonality(experiment_8)
        self._shot_e1_4_gram_matrix_3d()
        self._shot_e1_5_parseval_and_reconstruction(experiment_8, experiment_64)
        self._shot_e1_6_bin_coherence_transition()

        if abs(self._elapsed - SCENE_DURATION_SECONDS) > 1e-9:
            message = f"Scene timeline is {self._elapsed:.6f}s; expected {SCENE_DURATION_SECONDS}s."
            raise RuntimeError(message)

    def _begin_shot(self) -> None:
        self._shot_start = self._elapsed

    def _play_for(self, seconds: float, *animations, **play_kwargs) -> None:
        if seconds <= 0.0:
            raise ValueError("Animation duration must be positive.")
        self.play(*animations, run_time=seconds, **play_kwargs)
        self._elapsed += seconds

    def _wait_for(self, seconds: float) -> None:
        if seconds > 0.0:
            self.wait(seconds)
            self._elapsed += seconds

    def _move_camera_for(self, seconds: float, **kwargs) -> None:
        self.move_camera(run_time=seconds, **kwargs)
        self._elapsed += seconds

    def _finish_shot(self, target_seconds: float) -> None:
        consumed = self._elapsed - self._shot_start
        remaining = target_seconds - consumed
        if remaining < -1e-8:
            raise RuntimeError(f"Shot exceeded its allocation by {-remaining:.6f}s.")
        self._wait_for(max(remaining, 0.0))

    def _shot_e1_1_roots_of_unity(
        self,
        experiment: UnitaryDFTExperiment,
    ) -> None:
        self._begin_shot()
        plane = ComplexPlane(
            x_range=[-1.4, 1.4, 0.5],
            y_range=[-1.4, 1.4, 0.5],
            x_length=4.2,
            y_length=4.2,
            background_line_style={"stroke_color": GRID, "stroke_opacity": 0.35},
        ).move_to(LEFT * 3.25 + DOWN * 0.15)
        origin = plane.n2p(0j)
        radius = float(np.linalg.norm(plane.n2p(1 + 0j) - origin))
        unit_circle = Circle(radius=radius, color=AMBER, stroke_width=2.2).move_to(origin)

        roots = [np.exp(-2j * np.pi * index / 8.0) for index in range(8)]
        root_vectors = VGroup(
            *[
                Arrow(
                    origin,
                    plane.n2p(root),
                    buff=0.0,
                    color=PHASE_PALETTE[index],
                    stroke_width=2.2,
                    max_tip_length_to_length_ratio=0.16,
                )
                for index, root in enumerate(roots)
            ]
        )
        root_points = VGroup(
            *[
                Dot(plane.n2p(root), radius=0.045, color=PHASE_PALETTE[index])
                for index, root in enumerate(roots)
            ]
        )
        pointer = Dot(plane.n2p(1 + 0j), radius=0.075, color=WHITE)
        clockwise_orbit = VMobject()
        clockwise_orbit.set_points_smoothly(
            [plane.n2p(np.exp(-2j * np.pi * parameter)) for parameter in np.linspace(0.0, 1.0, 129)]
        )

        sample_axes = Axes(
            x_range=[0, 8, 1],
            y_range=[0, 2.5, 0.5],
            x_length=4.25,
            y_length=2.75,
            tips=False,
            axis_config={"color": GRID, "stroke_width": 1.0},
        ).move_to(RIGHT * 3.0 + DOWN * 0.1)
        sample_graph = _sample_stems(sample_axes, experiment.samples)
        labels = VGroup(
            MathTex(r"\mathbb{C}", color=WHITE).scale(0.75).move_to(LEFT * 3.25 + UP * 2.55),
            MathTex(r"x[n]\in\mathbb{C},\quad n=0,\ldots,7", color=WHITE)
            .scale(0.57)
            .move_to(RIGHT * 3.0 + UP * 2.35),
            MathTex(
                r"W_8=e^{-i2\pi/8},\quad W_8^8=1,\quad "
                r"\Omega_k=\frac{2\pi k}{8}\ \mathrm{rad/muestra}",
                color=WHITE,
            )
            .scale(0.76)
            .to_edge(DOWN, buff=0.28),
        )

        self._play_for(
            2.8,
            Create(plane),
            Create(unit_circle),
            FadeIn(sample_axes),
            FadeIn(labels),
        )
        self._play_for(
            3.2,
            LaggedStart(
                *[GrowArrow(vector) for vector in root_vectors],
                lag_ratio=0.08,
            ),
            FadeIn(root_points),
            FadeIn(sample_graph),
        )
        self.add(pointer)
        self._play_for(
            12.0,
            MoveAlongPath(pointer, clockwise_orbit),
            rate_func=linear,
        )
        self._wait_for(22.0 / 15.0)
        self._finish_shot(SHOT_DURATIONS_SECONDS[0])

        self._shot_1_objects = VGroup(
            plane,
            unit_circle,
            root_vectors,
            root_points,
            pointer,
            sample_axes,
            sample_graph,
            labels,
        )

    def _shot_e1_2_fourier_matrix(
        self,
        experiment: UnitaryDFTExperiment,
    ) -> None:
        self._begin_shot()
        self._play_for(1.8, FadeOut(self._shot_1_objects))

        cell_size = 0.40
        matrix_center_x = -0.65
        matrix_top = 1.25
        matrix_rows: list[VGroup] = []
        matrix_cells = VGroup()
        phasor_mosaic_arrows = VGroup()
        for row in range(8):
            row_group = VGroup()
            for column in range(8):
                value = np.exp(-2j * np.pi * row * column / 8.0)
                phase_color = _phase_color(complex(value))
                center = np.array(
                    [
                        matrix_center_x + (column - 3.5) * cell_size,
                        matrix_top - (row - 3.5) * cell_size,
                        0.0,
                    ]
                )
                cell = Square(
                    side_length=cell_size,
                    stroke_color="#496075",
                    stroke_width=0.55,
                    fill_color=phase_color,
                    fill_opacity=0.94,
                ).move_to(center)
                direction = np.array([np.cos(np.angle(value)), np.sin(np.angle(value)), 0.0])
                phasor = Arrow(
                    center - 0.115 * direction,
                    center + 0.115 * direction,
                    buff=0.0,
                    color="#F8FAFC",
                    stroke_width=1.05,
                    max_tip_length_to_length_ratio=0.40,
                )
                row_group.add(cell, phasor)
                matrix_cells.add(cell)
                phasor_mosaic_arrows.add(phasor)
            matrix_rows.append(row_group)

        def complex_vector_column(
            values: np.ndarray,
            x_center: float,
            label: str,
        ) -> tuple[VGroup, MathTex]:
            column = VGroup()
            maximum = max(float(abs(value)) for value in values)
            for index, value in enumerate(values):
                y_center = 1.10 - index * 0.34
                center = np.array([x_center, y_center, 0.0])
                color = _phase_color(complex(value))
                square = Square(
                    side_length=0.25,
                    stroke_color="#60758A",
                    stroke_width=0.45,
                    fill_color=color,
                    fill_opacity=0.92,
                ).move_to(center)
                magnitude = float(abs(value)) / maximum if maximum else 0.0
                length = 0.035 + 0.105 * magnitude
                direction = np.array([np.cos(np.angle(value)), np.sin(np.angle(value)), 0.0])
                phasor = Arrow(
                    center - 0.5 * length * direction,
                    center + 0.5 * length * direction,
                    buff=0.0,
                    color=WHITE,
                    stroke_width=0.95,
                    max_tip_length_to_length_ratio=0.42,
                )
                index_label = Text(
                    f"{index}",
                    font_size=9,
                    color="#A8BACB",
                ).move_to([x_center + 0.23, y_center, 0.0])
                column.add(square, phasor, index_label)
            title = MathTex(label, color=WHITE).scale(0.76).move_to([x_center, 1.85, 0.0])
            return column, title

        spectrum_column, spectrum_title = complex_vector_column(
            experiment.spectrum,
            -4.70,
            r"\mathbf{X}",
        )
        sample_column, sample_title = complex_vector_column(
            experiment.samples,
            4.45,
            r"\mathbf{x}",
        )

        matrix_formula = (
            MathTex(
                r"\mathbf{X}=\mathbf{F}_8\mathbf{x}",
                color=WHITE,
            )
            .scale(0.78)
            .move_to([0.0, 3.55, 0.0])
        )
        column_labels = VGroup(
            *[
                MathTex(rf"{index}", color="#A8BACB")
                .scale(0.32)
                .move_to(
                    [
                        matrix_center_x + (index - 3.5) * cell_size,
                        2.93,
                        0.0,
                    ]
                )
                for index in range(8)
            ]
        )
        row_labels = VGroup(
            *[
                MathTex(rf"{index}", color="#A8BACB")
                .scale(0.32)
                .move_to(
                    [
                        -2.63,
                        matrix_top - (index - 3.5) * cell_size,
                        0.0,
                    ]
                )
                for index in range(8)
            ]
        )
        entry_formula = (
            MathTex(
                r"(\mathbf{F}_8)_{k,n}=W_8^{kn}",
                color=CYAN,
            )
            .scale(0.68)
            .move_to([0.0, -2.05, 0.0])
        )
        coefficient_formula = (
            MathTex(
                r"X[k]=\sum_{n=0}^{7}x[n]W_8^{kn}",
                color=WHITE,
            )
            .scale(0.62)
            .move_to([0.0, -2.88, 0.0])
        )

        def coefficient_readout(row: int) -> Text:
            coefficient = experiment.spectrum[row]
            return Text(
                f"k={row}  |X[k]|={abs(coefficient):.3f}  arg={np.angle(coefficient):+.3f} rad",
                font_size=12,
                color=CYAN,
            ).move_to([4.30, -2.05, 0.0])

        row_result = coefficient_readout(0)
        row_highlight = SurroundingRectangle(
            matrix_rows[0],
            color=WHITE,
            buff=0.035,
            stroke_width=1.9,
        )

        self._play_for(
            52.0 / 15.0,
            LaggedStart(
                *[FadeIn(cell) for cell in matrix_cells],
                lag_ratio=0.003,
            ),
            LaggedStart(
                *[FadeIn(phasor) for phasor in phasor_mosaic_arrows],
                lag_ratio=0.003,
            ),
            FadeIn(column_labels),
            FadeIn(row_labels),
            FadeIn(spectrum_column),
            FadeIn(sample_column),
            FadeIn(spectrum_title),
            FadeIn(sample_title),
            FadeIn(matrix_formula),
        )
        self._play_for(
            1.8,
            FadeIn(entry_formula),
            FadeIn(coefficient_formula),
            FadeIn(row_result),
            Create(row_highlight),
        )
        for row in range(1, 8):
            next_highlight = SurroundingRectangle(
                matrix_rows[row],
                color=WHITE,
                buff=0.035,
                stroke_width=1.9,
            )
            self._play_for(
                2.4,
                Transform(row_highlight, next_highlight),
                Transform(row_result, coefficient_readout(row)),
            )
        self._wait_for(2.0)
        self._finish_shot(SHOT_DURATIONS_SECONDS[1])

        self._shot_2_objects = VGroup(
            matrix_cells,
            phasor_mosaic_arrows,
            column_labels,
            row_labels,
            spectrum_column,
            sample_column,
            spectrum_title,
            sample_title,
            matrix_formula,
            entry_formula,
            coefficient_formula,
            row_result,
            row_highlight,
        )

    def _shot_e1_3_orthogonality(
        self,
        experiment: UnitaryDFTExperiment,
    ) -> None:
        self._begin_shot()
        self._play_for(2.0, FadeOut(self._shot_2_objects))

        matrix_left = -4.0
        cell_size = 0.31
        matrix_top = 1.45
        gram_cells = VGroup()
        for row in range(8):
            for column in range(8):
                diagonal = row == column
                selected_off_diagonal = (row, column) == (1, 2)
                selected_diagonal = (row, column) == (2, 2)
                if selected_off_diagonal:
                    color = CYAN
                    opacity = 0.98
                elif selected_diagonal:
                    color = GREEN
                    opacity = 1.0
                elif diagonal:
                    color = "#238A70"
                    opacity = 0.88
                else:
                    color = "#203244"
                    opacity = 0.52
                cell = Square(
                    side_length=cell_size,
                    stroke_color="#496075",
                    stroke_width=0.35,
                    fill_color=color,
                    fill_opacity=opacity,
                ).move_to(
                    [
                        matrix_left + (column - 3.5) * cell_size,
                        matrix_top - (row - 3.5) * cell_size,
                        0.0,
                    ]
                )
                gram_cells.add(cell)

        matrix_label = (
            MathTex(
                r"\mathbf{G}_F=\mathbf{F}_8^H\mathbf{F}_8",
                color=WHITE,
            )
            .scale(0.65)
            .move_to([matrix_left, 3.48, 0.0])
        )
        matrix_note = (
            MathTex(
                r"(G_F)_{m,n}=8\delta_{m,n}",
                color=GREEN,
            )
            .scale(0.62)
            .move_to([matrix_left, -2.42, 0.0])
        )
        column_indices = VGroup(
            *[
                MathTex(rf"{index}", color="#A8BACB")
                .scale(0.28)
                .move_to(
                    [
                        matrix_left + (index - 3.5) * cell_size,
                        2.84,
                        0.0,
                    ]
                )
                for index in range(8)
            ]
        )
        row_indices = VGroup(
            *[
                MathTex(rf"{index}", color="#A8BACB")
                .scale(0.28)
                .move_to(
                    [
                        matrix_left - 1.48,
                        matrix_top - (index - 3.5) * cell_size,
                        0.0,
                    ]
                )
                for index in range(8)
            ]
        )

        diagonal_axes = Axes(
            x_range=[0, 8, 2],
            y_range=[-1, 1, 1],
            x_length=4.45,
            y_length=0.65,
            tips=False,
            axis_config={"color": GRID, "stroke_width": 0.9},
        ).move_to([2.15, 1.35, 0.0])
        off_diagonal_axes = Axes(
            x_range=[-1.5, 1.5, 1.0],
            y_range=[-1.5, 1.5, 1.0],
            x_length=2.35,
            y_length=1.45,
            tips=False,
            axis_config={"color": GRID, "stroke_width": 0.9},
        ).move_to([2.15, -1.30, 0.0])
        off_circle = Circle(
            radius=float(np.linalg.norm(off_diagonal_axes.c2p(1, 0) - off_diagonal_axes.c2p(0, 0))),
            color="#496075",
            stroke_width=0.8,
        ).move_to(off_diagonal_axes.c2p(0, 0))

        root_step = np.exp(-2j * np.pi / 8.0)
        off_diagonal_arrows = []
        cumulative = 0j
        for index in range(8):
            next_value = cumulative + root_step**index
            if index == 7:
                next_value = 0j
            off_diagonal_arrows.append(
                Arrow(
                    off_diagonal_axes.c2p(cumulative.real, cumulative.imag),
                    off_diagonal_axes.c2p(next_value.real, next_value.imag),
                    buff=0.0,
                    color=PHASE_PALETTE[index],
                    stroke_width=2.0,
                    max_tip_length_to_length_ratio=0.18,
                )
            )
            cumulative = next_value

        diagonal_arrows = [
            Arrow(
                diagonal_axes.c2p(float(index), 0.0),
                diagonal_axes.c2p(float(index + 1), 0.0),
                buff=0.0,
                color=GREEN,
                stroke_width=2.15,
                max_tip_length_to_length_ratio=0.18,
            )
            for index in range(8)
        ]
        diagonal_label = MathTex(r"m=n=2", color=GREEN).scale(0.68).move_to([2.15, 2.27, 0.0])
        off_diagonal_label = MathTex(r"m=1,\quad n=2", color=CYAN).scale(0.68)
        off_diagonal_label.move_to([2.15, -0.12, 0.0])
        diagonal_formula = MathTex(r"\sum_{k=0}^{7}1=8", color=GREEN).scale(0.63)
        diagonal_formula.move_to([2.15, 0.68, 0.0])
        off_diagonal_formula = MathTex(r"\sum_{k=0}^{7}W_8^k=0", color=CYAN).scale(0.63)
        off_diagonal_formula.move_to([2.15, -2.43, 0.0])
        derivation = (
            MathTex(
                r"\sum_{k=0}^{7}r^k"
                r"=\frac{1-r^8}{1-r}"
                r"=0\quad(r^8=1,\ r\ne1)",
                color=WHITE,
            )
            .scale(0.64)
            .move_to([0.0, -3.42, 0.0])
        )
        gram_conclusion = (
            MathTex(
                r"\mathbf{F}_8^H\mathbf{F}_8=8\mathbf{I}_8",
                color=GREEN,
            )
            .scale(0.78)
            .move_to([0.0, -3.42, 0.0])
        )
        off_diagonal_highlight = SurroundingRectangle(
            gram_cells[10],
            color=CYAN,
            buff=0.035,
            stroke_width=2.1,
        )
        diagonal_highlight = SurroundingRectangle(
            gram_cells[18],
            color=GREEN,
            buff=0.035,
            stroke_width=2.1,
        )

        self._play_for(
            3.0,
            FadeIn(gram_cells),
            FadeIn(matrix_label),
            FadeIn(matrix_note),
            FadeIn(column_indices),
            FadeIn(row_indices),
            Create(diagonal_axes),
            Create(off_diagonal_axes),
            Create(off_circle),
            FadeIn(diagonal_label),
            FadeIn(off_diagonal_label),
        )
        self._play_for(
            10.0,
            LaggedStart(
                *[GrowArrow(arrow) for arrow in off_diagonal_arrows],
                lag_ratio=0.12,
            ),
            LaggedStart(
                *[GrowArrow(arrow) for arrow in diagonal_arrows],
                lag_ratio=0.12,
            ),
        )
        self._play_for(
            3.0,
            Write(diagonal_formula),
            Write(off_diagonal_formula),
        )
        self._play_for(
            4.0,
            Create(off_diagonal_highlight),
            Create(diagonal_highlight),
        )
        self._play_for(37.0 / 15.0, FadeIn(derivation))
        self._play_for(
            37.0 / 15.0,
            Transform(derivation, gram_conclusion),
        )
        self._wait_for(4.0)
        self._finish_shot(SHOT_DURATIONS_SECONDS[2])
        self._shot_3_objects = VGroup(
            gram_cells,
            matrix_label,
            matrix_note,
            column_indices,
            row_indices,
            diagonal_axes,
            off_diagonal_axes,
            off_circle,
            *off_diagonal_arrows,
            *diagonal_arrows,
            diagonal_label,
            off_diagonal_label,
            diagonal_formula,
            off_diagonal_formula,
            derivation,
            off_diagonal_highlight,
            diagonal_highlight,
        )

    def _shot_e1_4_gram_matrix_3d(self) -> None:
        self._begin_shot()
        self._play_for(2.0, FadeOut(self._shot_3_objects))
        self.set_camera_orientation(
            phi=72 * DEGREES,
            theta=-48 * DEGREES,
            zoom=0.52,
        )

        axes = ThreeDAxes(
            x_range=[-3, 3, 1],
            y_range=[-3, 3, 1],
            z_range=[0, 5, 1],
            x_length=6.0,
            y_length=6.0,
            z_length=4.0,
            axis_config={"color": GRID, "stroke_width": 1.0},
        )
        floor_grid = VGroup(
            *[
                Line([-2.6, value, 0], [2.6, value, 0], color=GRID, stroke_width=0.55)
                for value in np.linspace(-2.6, 2.6, 9)
            ],
            *[
                Line([value, -2.6, 0], [value, 2.6, 0], color=GRID, stroke_width=0.55)
                for value in np.linspace(-2.6, 2.6, 9)
            ],
        )
        coordinates = np.linspace(-2.45, 2.45, 8)
        bars = VGroup()
        targets = []
        for row, y_coordinate in enumerate(coordinates):
            for column, x_coordinate in enumerate(coordinates):
                is_diagonal = row == column
                initial_height = 4.0 if is_diagonal else 0.02
                final_height = 0.5 if is_diagonal else 0.02
                initial_color = AMBER if is_diagonal else "#294052"
                final_color = CYAN if is_diagonal else "#294052"

                bar = Prism(
                    dimensions=[0.38, 0.38, initial_height],
                )
                bar.set_fill(
                    color=initial_color,
                    opacity=0.94 if is_diagonal else 0.52,
                )
                bar.set_stroke(
                    color="#FFE0B5" if is_diagonal else "#476076",
                    width=0.45 if is_diagonal else 0.25,
                    opacity=0.8 if is_diagonal else 0.35,
                )
                bar.move_to([x_coordinate, y_coordinate, initial_height / 2.0])
                bars.add(bar)

                target = Prism(
                    dimensions=[0.38, 0.38, final_height],
                )
                target.set_fill(
                    color=final_color,
                    opacity=0.96 if is_diagonal else 0.52,
                )
                target.set_stroke(
                    color="#B9F4FF" if is_diagonal else "#476076",
                    width=0.5 if is_diagonal else 0.25,
                    opacity=0.9 if is_diagonal else 0.35,
                )
                target.move_to([x_coordinate, y_coordinate, final_height / 2.0])
                targets.append(target)

        gram_formula = (
            MathTex(
                r"\mathbf{F}_8^H\mathbf{F}_8=8\mathbf{I}_8",
                color=WHITE,
            )
            .scale(0.68)
            .to_edge(UP, buff=0.48)
        )
        unitary_formula = (
            MathTex(
                r"\mathbf{U}_8^H\mathbf{U}_8="
                r"\frac{1}{8}\mathbf{F}_8^H\mathbf{F}_8"
                r"=\mathbf{I}_8",
                color=CYAN,
            )
            .scale(0.68)
            .to_edge(DOWN, buff=0.38)
        )
        self.add_fixed_in_frame_mobjects(gram_formula, unitary_formula)

        self._play_for(3.0, Create(axes), FadeIn(floor_grid))
        self._play_for(
            5.0,
            LaggedStart(*[FadeIn(bar) for bar in bars], lag_ratio=0.08),
            FadeIn(gram_formula),
        )
        self._move_camera_for(
            8.0,
            phi=66 * DEGREES,
            theta=18 * DEGREES,
            zoom=0.52,
        )
        self._play_for(
            6.0,
            LaggedStart(
                *[Transform(source, target) for source, target in zip(bars, targets, strict=True)],
                lag_ratio=0.08,
            ),
            FadeIn(unitary_formula),
        )
        self._finish_shot(SHOT_DURATIONS_SECONDS[3])
        self._shot_4_objects = VGroup(
            axes,
            floor_grid,
            bars,
            gram_formula,
            unitary_formula,
        )

    def _shot_e1_5_parseval_and_reconstruction(
        self,
        experiment_8: UnitaryDFTExperiment,
        experiment_64: UnitaryDFTExperiment,
    ) -> None:
        self._begin_shot()
        self._play_for(2.0, FadeOut(self._shot_4_objects))
        self._move_camera_for(
            2.0,
            phi=0 * DEGREES,
            theta=-90 * DEGREES,
            zoom=1.0,
        )

        energy_axes_8 = Axes(
            x_range=[0, 3, 1],
            y_range=[0, 9, 3],
            x_length=2.1,
            y_length=2.75,
            tips=False,
            axis_config={"color": GRID, "stroke_width": 0.9},
        ).move_to([-4.05, -0.05, 0.0])
        energy_axes_64 = Axes(
            x_range=[0, 3, 1],
            y_range=[0, 72, 18],
            x_length=2.1,
            y_length=2.75,
            tips=False,
            axis_config={"color": GRID, "stroke_width": 0.9},
        ).move_to([-1.45, -0.05, 0.0])

        def energy_pair(
            axes: Axes,
            result: UnitaryDFTExperiment,
        ) -> tuple[VGroup, VGroup]:
            ratios = (
                1.0,
                result.energy_ratio_unnormalized,
                result.energy_ratio_unitary,
            )
            bars = VGroup()
            labels = VGroup()
            for index, (value, color, label) in enumerate(
                zip(
                    ratios,
                    (GREEN, AMBER, CYAN),
                    ("x", "F", "U"),
                    strict=True,
                )
            ):
                centre = float(index) + 0.5
                bar = Polygon(
                    axes.c2p(centre - 0.18, 0.0),
                    axes.c2p(centre + 0.18, 0.0),
                    axes.c2p(centre + 0.18, value),
                    axes.c2p(centre - 0.18, value),
                    color=color,
                    stroke_width=0.8,
                    fill_color=color,
                    fill_opacity=0.88,
                )
                numeric_label = Text(
                    f"{value:.0f}",
                    font_size=16,
                    color=color,
                ).move_to(axes.c2p(centre, value + 0.55))
                category_label = Text(
                    label,
                    font_size=13,
                    color=WHITE,
                ).move_to(axes.c2p(centre, -0.8))
                bars.add(bar)
                labels.add(numeric_label, category_label)
            return bars, labels

        energy_bars_8, energy_labels_8 = energy_pair(
            energy_axes_8,
            experiment_8,
        )
        energy_bars_64, energy_labels_64 = energy_pair(
            energy_axes_64,
            experiment_64,
        )
        n8_label = MathTex(r"N=8", color=AMBER).scale(0.62).move_to([-4.05, 1.9, 0.0])
        n64_label = MathTex(r"N=64", color=AMBER).scale(0.62).move_to([-1.45, 1.9, 0.0])
        energy_equations = (
            MathTex(
                r"\|\mathbf{F}_N\mathbf{x}\|_2^2=N\|\mathbf{x}\|_2^2",
                r"\qquad",
                r"\|\mathbf{U}_N\mathbf{x}\|_2^2=\|\mathbf{x}\|_2^2",
                color=WHITE,
            )
            .scale(0.50)
            .move_to([-2.75, 2.65, 0.0])
        )

        reconstruction_axes = Axes(
            x_range=[0, 7, 1],
            y_range=[-2.5, 2.5, 1],
            x_length=5.15,
            y_length=3.25,
            tips=False,
            axis_config={"color": GRID, "stroke_width": 1.0},
        ).move_to([3.2, -0.05, 0.0])
        reference_real = _polyline(
            reconstruction_axes,
            experiment_8.samples,
            MAGENTA,
            component="real",
            opacity=0.28,
            width=1.5,
        )
        reference_imag = _polyline(
            reconstruction_axes,
            experiment_8.samples,
            CYAN,
            component="imag",
            opacity=0.28,
            width=1.5,
        )
        initial_values = partial_idft_reconstruction(experiment_8, 1)
        reconstruction_real = _polyline(
            reconstruction_axes,
            initial_values,
            MAGENTA,
            component="real",
        )
        reconstruction_imag = _polyline(
            reconstruction_axes,
            initial_values,
            CYAN,
            component="imag",
        )
        reconstruction_equation = (
            MathTex(
                r"\hat{x}_K[n]=\frac{1}{8}\sum_{k=0}^{K-1}X[k]W_8^{-kn}",
                color=MAGENTA,
            )
            .scale(0.62)
            .move_to([3.2, 2.45, 0.0])
        )
        component_legend = Text(
            "Re: magenta  |  Im: cyan  |  faint: original",
            font_size=15,
            color=WHITE,
        ).move_to([3.2, 2.02, 0.0])
        mode_label = MathTex(r"K=1", color=WHITE).scale(0.7).move_to([3.2, -2.25, 0.0])
        metrics = Text(
            (
                f"R_F(8)={experiment_8.energy_ratio_unnormalized:.6f}  "
                f"R_U(8)={experiment_8.energy_ratio_unitary:.6f}   "
                f"eps_rec={experiment_8.reconstruction_error:.2e}\n"
                f"R_F(64)={experiment_64.energy_ratio_unnormalized:.6f}  "
                f"R_U(64)={experiment_64.energy_ratio_unitary:.6f}   "
                f"eps_U={experiment_64.unitarity_error:.2e}"
            ),
            font_size=15,
            color=GREEN,
            line_spacing=0.9,
        ).move_to([-2.75, -2.55, 0.0])

        # Enlarge the entire Parseval composition as one coherent layout.
        # This preserves all axes/labels while using more of the 16:9 frame.
        parseval_layout = VGroup(
            energy_axes_8,
            energy_axes_64,
            energy_bars_8,
            energy_bars_64,
            energy_labels_8,
            energy_labels_64,
            n8_label,
            n64_label,
            energy_equations,
            reconstruction_axes,
            reference_real,
            reference_imag,
            reconstruction_real,
            reconstruction_imag,
            reconstruction_equation,
            component_legend,
            mode_label,
            metrics,
        )
        parseval_layout.scale(1.12)

        self._play_for(
            4.0,
            Create(energy_axes_8),
            Create(energy_axes_64),
            FadeIn(energy_bars_8),
            FadeIn(energy_bars_64),
            FadeIn(energy_labels_8),
            FadeIn(energy_labels_64),
            FadeIn(n8_label),
            FadeIn(n64_label),
            FadeIn(energy_equations),
            FadeIn(metrics),
        )
        self._play_for(
            3.0,
            Create(reconstruction_axes),
            FadeIn(reference_real),
            FadeIn(reference_imag),
            Create(reconstruction_real),
            Create(reconstruction_imag),
            FadeIn(reconstruction_equation),
            FadeIn(component_legend),
            FadeIn(mode_label),
        )
        for modes in range(2, 9):
            partial = partial_idft_reconstruction(experiment_8, modes)
            next_real = _polyline(
                reconstruction_axes,
                partial,
                MAGENTA,
                component="real",
            )
            next_imag = _polyline(
                reconstruction_axes,
                partial,
                CYAN,
                component="imag",
            )
            next_label = (
                MathTex(
                    rf"K={modes}",
                    color=WHITE,
                )
                .scale(0.7)
                .move_to([3.2, -2.25, 0.0])
            )
            self._play_for(
                5.0 / 3.0,
                Transform(reconstruction_real, next_real),
                Transform(reconstruction_imag, next_imag),
                Transform(mode_label, next_label),
            )
        self._wait_for(3.0)
        self._finish_shot(SHOT_DURATIONS_SECONDS[4])
        self._shot_5_objects = VGroup(
            energy_axes_8,
            energy_axes_64,
            energy_bars_8,
            energy_bars_64,
            energy_labels_8,
            energy_labels_64,
            n8_label,
            n64_label,
            energy_equations,
            metrics,
            reconstruction_axes,
            reference_real,
            reference_imag,
            reconstruction_real,
            reconstruction_imag,
            reconstruction_equation,
            component_legend,
            mode_label,
        )

    def _build_db_spectrum(self, axes: Axes, fractional_bin: float) -> VGroup:
        n_points = 32
        floor_db = -36.0
        spectrum = fractional_bin_dft(fractional_bin, n_points)
        bars = VGroup()
        for index, coefficient in enumerate(spectrum):
            magnitude = float(abs(coefficient)) / float(n_points)
            decibels = max(20.0 * np.log10(max(magnitude, 1e-6)), floor_db)
            centre = float(index) + 0.5
            color = PHASE_PALETTE[index % len(PHASE_PALETTE)]
            bars.add(
                Polygon(
                    axes.c2p(centre - 0.105, floor_db),
                    axes.c2p(centre + 0.105, floor_db),
                    axes.c2p(centre + 0.105, decibels),
                    axes.c2p(centre - 0.105, decibels),
                    color=color,
                    stroke_width=0.55,
                    fill_color=color,
                    fill_opacity=0.9,
                )
            )
        return bars

    def _shot_e1_6_bin_coherence_transition(self) -> None:
        self._begin_shot()
        self._play_for(2.0, FadeOut(self._shot_5_objects))

        spectrum_axes = Axes(
            x_range=[0, 32, 4],
            y_range=[-36, 0, 12],
            x_length=9.4,
            y_length=4.0,
            tips=False,
            axis_config={"color": GRID, "stroke_width": 1.1},
        ).move_to(DOWN * 0.25)
        alpha = ValueTracker(2.0)
        dynamic_bars = always_redraw(
            lambda: self._build_db_spectrum(spectrum_axes, alpha.get_value())
        )
        spectrum_formula = (
            MathTex(
                r"20\log_{10}\left(\frac{|X_\alpha[k]|}{32}\right)",
                color=WHITE,
            )
            .scale(0.85)
            .to_edge(UP, buff=0.28)
        )
        tone_formula = (
            MathTex(
                r"X_\alpha[k]=\sum_{n=0}^{31}"
                r"e^{i2\pi(\alpha-k)n/32}",
                color=CYAN,
            )
            .scale(0.48)
            .move_to(DOWN * 3.32)
        )
        frequency_label = (
            MathTex(
                r"N=32,\quad\alpha:2.00\longrightarrow2.50",
                color=AMBER,
            )
            .scale(0.72)
            .move_to(UP * 2.45)
        )

        self._play_for(
            3.0,
            Create(spectrum_axes),
            Write(spectrum_formula),
            FadeIn(frequency_label),
        )
        self._play_for(2.0, FadeIn(dynamic_bars))
        self._play_for(
            15.0,
            alpha.animate.set_value(2.5),
            rate_func=linear,
        )
        self._play_for(4.0, Write(tone_formula))
        self._finish_shot(SHOT_DURATIONS_SECONDS[5])


if __name__ == "__main__":
    print(
        "Scene duration:",
        f"{SCENE_DURATION_SECONDS}s",
        "shots:",
        SHOT_DURATIONS_SECONDS,
    )
