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


def _polyline(axes: Axes, values: np.ndarray, color: str) -> VMobject:
    points = [axes.c2p(float(index), float(value.real)) for index, value in enumerate(values)]
    curve = VMobject()
    curve.set_points_as_corners(points)
    curve.set_stroke(color=color, width=2.8, opacity=0.98)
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
                r"W_8=e^{-i2\pi/8},\qquad W_8^8=1",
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
            MoveAlongPath(pointer, unit_circle),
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

        matrix_rows: list[VGroup] = []
        matrix_cells = VGroup()
        cell_size = 0.43
        left = -2.55
        top = 1.65
        for row in range(8):
            row_group = VGroup()
            for column in range(8):
                value = np.exp(-2j * np.pi * row * column / 8.0)
                phase_index = int(
                    ((np.angle(value) + np.pi) / (2.0 * np.pi)) * len(PHASE_PALETTE)
                ) % len(PHASE_PALETTE)
                cell = Square(
                    side_length=cell_size,
                    stroke_color="#476076",
                    stroke_width=0.55,
                    fill_color=PHASE_PALETTE[phase_index],
                    fill_opacity=0.92,
                ).move_to(
                    [
                        left + (column - 3.5) * cell_size,
                        top - (row - 3.5) * cell_size,
                        0.0,
                    ]
                )
                row_group.add(cell)
                matrix_cells.add(cell)
            matrix_rows.append(row_group)

        matrix_formula = (
            MathTex(
                r"\mathbf{X}=\mathbf{F}_8\mathbf{x}",
                color=WHITE,
            )
            .scale(0.9)
            .move_to([2.55, 1.35, 0])
        )
        entry_formula = (
            MathTex(
                r"(\mathbf{F}_8)_{k,n}=W_8^{kn}",
                color=CYAN,
            )
            .scale(0.72)
            .move_to([2.55, 0.45, 0])
        )
        coefficient_formula = (
            MathTex(
                r"X[k]=\sum_{n=0}^{7}x[n]W_8^{kn}",
                color=WHITE,
            )
            .scale(0.68)
            .move_to([2.55, -0.55, 0])
        )
        vector_label = (
            MathTex(
                r"\mathbf{x}\in\mathbb{C}^8,\quad\mathbf{X}\in\mathbb{C}^8",
                color=AMBER,
            )
            .scale(0.6)
            .move_to([2.55, -1.55, 0])
        )
        column_labels = VGroup(
            *[
                MathTex(rf"{index}", color=WHITE)
                .scale(0.34)
                .move_to([left + (index - 3.5) * cell_size, 2.0, 0])
                for index in range(8)
            ]
        )
        row_labels = VGroup(
            *[
                MathTex(rf"{index}", color=WHITE)
                .scale(0.34)
                .move_to([-4.55, top - (index - 3.5) * cell_size, 0])
                for index in range(8)
            ]
        )
        row_highlight = SurroundingRectangle(
            matrix_rows[0],
            color=WHITE,
            buff=0.035,
            stroke_width=2.0,
        )

        def coefficient_readout(row: int) -> Text:
            coefficient = experiment.spectrum[row]
            return Text(
                f"k={row}  |X[k]|={abs(coefficient):.3f}  arg={np.angle(coefficient):+.3f} rad",
                font_size=14,
                color=CYAN,
            ).move_to([2.55, -2.45, 0])

        row_result = coefficient_readout(0)

        self._play_for(
            52.0 / 15.0,
            LaggedStart(
                *[FadeIn(cell) for cell in matrix_cells],
                lag_ratio=0.003,
            ),
            FadeIn(column_labels),
            FadeIn(row_labels),
        )
        self._play_for(
            1.8,
            FadeIn(matrix_formula),
            FadeIn(entry_formula),
            FadeIn(coefficient_formula),
            FadeIn(vector_label),
            FadeIn(row_result),
            Create(row_highlight),
        )
        for row in range(1, 8):
            next_highlight = SurroundingRectangle(
                matrix_rows[row],
                color=WHITE,
                buff=0.035,
                stroke_width=2.0,
            )
            self._play_for(
                2.4,
                Transform(row_highlight, next_highlight),
                Transform(row_result, coefficient_readout(row)),
            )
        self._play_for(2.0, Write(coefficient_formula))
        self._finish_shot(SHOT_DURATIONS_SECONDS[1])

        self._shot_2_objects = VGroup(
            matrix_cells,
            column_labels,
            row_labels,
            matrix_formula,
            entry_formula,
            coefficient_formula,
            vector_label,
            row_result,
            row_highlight,
        )

    def _shot_e1_3_orthogonality(
        self,
        experiment: UnitaryDFTExperiment,
    ) -> None:
        self._begin_shot()
        self._play_for(2.0, FadeOut(self._shot_2_objects))

        off_axes = Axes(
            x_range=[-1.5, 1.5, 1.0],
            y_range=[-1.5, 1.5, 1.0],
            x_length=3.5,
            y_length=3.5,
            tips=False,
            axis_config={"color": GRID, "stroke_width": 1.0},
        ).move_to(LEFT * 3.0 + DOWN * 0.1)
        diag_axes = Axes(
            x_range=[0, 8, 2],
            y_range=[-1, 1, 1],
            x_length=4.8,
            y_length=2.5,
            tips=False,
            axis_config={"color": GRID, "stroke_width": 1.0},
        ).move_to(RIGHT * 2.65 + DOWN * 0.1)
        off_circle = Circle(
            radius=float(np.linalg.norm(off_axes.c2p(1, 0) - off_axes.c2p(0, 0))),
            color=GRID,
            stroke_width=1.0,
        ).move_to(off_axes.c2p(0, 0))

        root_step = np.exp(-2j * np.pi / 8.0)
        offdiag_arrows = []
        cumulative = 0j
        for index in range(8):
            next_value = cumulative + root_step**index
            if index == 7:
                next_value = 0j
            offdiag_arrows.append(
                Arrow(
                    off_axes.c2p(cumulative.real, cumulative.imag),
                    off_axes.c2p(next_value.real, next_value.imag),
                    buff=0.0,
                    color=PHASE_PALETTE[index],
                    stroke_width=2.1,
                    max_tip_length_to_length_ratio=0.18,
                )
            )
            cumulative = next_value

        diagonal_arrows = [
            Arrow(
                diag_axes.c2p(float(index), 0.0),
                diag_axes.c2p(float(index + 1), 0.0),
                buff=0.0,
                color=GREEN,
                stroke_width=2.1,
                max_tip_length_to_length_ratio=0.18,
            )
            for index in range(8)
        ]
        left_label = (
            MathTex(
                r"m\ne n",
                color=CYAN,
            )
            .scale(0.95)
            .move_to(LEFT * 3.0 + UP * 2.1)
        )
        right_label = (
            MathTex(
                r"m=n",
                color=GREEN,
            )
            .scale(0.95)
            .move_to(RIGHT * 2.65 + UP * 2.1)
        )
        off_formula = (
            MathTex(
                r"\sum_{k=0}^{7}W_8^k=0",
                color=CYAN,
            )
            .scale(0.78)
            .move_to(LEFT * 3.0 + DOWN * 2.25)
        )
        diag_formula = (
            MathTex(
                r"\sum_{k=0}^{7}1=8",
                color=GREEN,
            )
            .scale(0.78)
            .move_to(RIGHT * 2.65 + DOWN * 2.25)
        )

        self._play_for(
            3.0,
            Create(off_axes),
            Create(diag_axes),
            Create(off_circle),
            FadeIn(left_label),
            FadeIn(right_label),
        )
        self._play_for(
            10.0,
            LaggedStart(
                *[GrowArrow(arrow) for arrow in offdiag_arrows],
                lag_ratio=0.12,
            ),
            LaggedStart(
                *[GrowArrow(arrow) for arrow in diagonal_arrows],
                lag_ratio=0.12,
            ),
        )
        self._play_for(3.0, Write(off_formula), Write(diag_formula))

        derivation = (
            MathTex(
                r"\sum_{k=0}^{7}r^k"
                r"=\frac{1-r^8}{1-r}"
                r"=0\quad(r^8=1,\ r\ne1)",
                color=WHITE,
            )
            .scale(0.72)
            .move_to([0.0, 2.65, 0.0])
        )
        self._play_for(37.0 / 15.0, FadeIn(derivation))
        self._play_for(
            37.0 / 15.0,
            Transform(
                derivation,
                MathTex(
                    r"\mathbf{F}_8^H\mathbf{F}_8=8\mathbf{I}_8",
                    color=GREEN,
                )
                .scale(0.82)
                .move_to([0.0, 2.65, 0.0]),
            ),
        )
        self._finish_shot(SHOT_DURATIONS_SECONDS[2])
        self._shot_3_objects = VGroup(
            off_axes,
            diag_axes,
            off_circle,
            *offdiag_arrows,
            *diagonal_arrows,
            left_label,
            right_label,
            off_formula,
            diag_formula,
            derivation,
        )

    def _shot_e1_4_gram_matrix_3d(self) -> None:
        self._begin_shot()
        self._play_for(2.0, FadeOut(self._shot_3_objects))
        self.set_camera_orientation(phi=72 * DEGREES, theta=-48 * DEGREES)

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
                initial_height = 4.0 if is_diagonal else 0.055
                final_height = 0.5 if is_diagonal else 0.055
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
                bar.move_to(
                    [x_coordinate, y_coordinate, initial_height / 2.0]
                )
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
                target.move_to(
                    [x_coordinate, y_coordinate, final_height / 2.0]
                )
                targets.append(target)

        gram_formula = (
            MathTex(
                r"\mathbf{F}_8^H\mathbf{F}_8=8\mathbf{I}_8",
                color=WHITE,
            )
            .scale(0.82)
            .to_edge(UP, buff=0.28)
        )
        unitary_formula = (
            MathTex(
                r"\mathbf{U}_8^H\mathbf{U}_8="
                r"\frac{1}{8}\mathbf{F}_8^H\mathbf{F}_8"
                r"=\mathbf{I}_8",
                color=CYAN,
            )
            .scale(0.75)
            .to_edge(DOWN, buff=0.28)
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
        )

        energy_axes = Axes(
            x_range=[0, 4, 1],
            y_range=[0, 70, 10],
            x_length=4.7,
            y_length=3.3,
            tips=False,
            axis_config={"color": GRID, "stroke_width": 1.0},
        ).move_to(LEFT * 3.25 + DOWN * 0.05)
        energy_values = [
            experiment_8.energy_ratio_unnormalized,
            experiment_8.energy_ratio_unitary,
            experiment_64.energy_ratio_unnormalized,
            experiment_64.energy_ratio_unitary,
        ]
        energy_colors = [AMBER, CYAN, AMBER, CYAN]
        energy_bars = VGroup()
        for index, (value, color) in enumerate(zip(energy_values, energy_colors, strict=True)):
            x_value = float(index) + 0.5
            energy_bars.add(
                Polygon(
                    energy_axes.c2p(x_value - 0.27, 0.0),
                    energy_axes.c2p(x_value + 0.27, 0.0),
                    energy_axes.c2p(x_value + 0.27, value),
                    energy_axes.c2p(x_value - 0.27, value),
                    color=color,
                    stroke_width=0.8,
                    fill_color=color,
                    fill_opacity=0.85,
                )
            )
        energy_labels = VGroup(
            *[
                Text(label, font_size=15, color=WHITE).move_to(energy_axes.c2p(index + 0.5, -5.0))
                for index, label in enumerate(("F8", "U8", "F64", "U64"))
            ]
        )
        energy_equations = (
            MathTex(
                r"\|\mathbf{F}_N\mathbf{x}\|_2^2=N\|\mathbf{x}\|_2^2",
                r"\qquad",
                r"\|\mathbf{U}_N\mathbf{x}\|_2^2=\|\mathbf{x}\|_2^2",
                color=WHITE,
            )
            .scale(0.55)
            .move_to(LEFT * 3.25 + UP * 2.2)
        )

        reconstruction_axes = Axes(
            x_range=[0, 7, 1],
            y_range=[-3, 3, 1],
            x_length=5.1,
            y_length=3.2,
            tips=False,
            axis_config={"color": GRID, "stroke_width": 1.0},
        ).move_to(RIGHT * 3.0 + DOWN * 0.05)
        initial_values = partial_idft_reconstruction(experiment_8, 1)
        reconstruction_curve = _polyline(
            reconstruction_axes,
            initial_values,
            MAGENTA,
        )
        reconstruction_equation = (
            MathTex(
                r"\hat{x}_K[n]=\frac{1}{8}\sum_{k=0}^{K-1}X[k]W_8^{-kn}",
                color=MAGENTA,
            )
            .scale(0.58)
            .move_to(RIGHT * 3.0 + UP * 2.15)
        )
        mode_label = MathTex(r"K=1", color=WHITE).scale(0.7).move_to(RIGHT * 3.0 + DOWN * 2.1)
        metrics = Text(
            (
                f"R_F(8)={experiment_8.energy_ratio_unnormalized:.6f}   "
                f"R_U(8)={experiment_8.energy_ratio_unitary:.6f}\n"
                f"R_F(64)={experiment_64.energy_ratio_unnormalized:.6f}   "
                f"R_U(64)={experiment_64.energy_ratio_unitary:.6f}"
            ),
            font_size=14,
            color=GREEN,
            line_spacing=0.9,
        ).move_to(LEFT * 3.25 + DOWN * 2.4)

        self._play_for(
            4.0,
            Create(energy_axes),
            FadeIn(energy_bars),
            FadeIn(energy_labels),
            FadeIn(energy_equations),
        )
        self._play_for(
            3.0,
            Create(reconstruction_axes),
            Create(reconstruction_curve),
            FadeIn(reconstruction_equation),
            FadeIn(mode_label),
        )
        for modes in range(2, 9):
            next_curve = _polyline(
                reconstruction_axes,
                partial_idft_reconstruction(experiment_8, modes),
                MAGENTA,
            )
            next_label = (
                MathTex(
                    rf"K={modes}",
                    color=WHITE,
                )
                .scale(0.7)
                .move_to(RIGHT * 3.0 + DOWN * 2.1)
            )
            self._play_for(
                5.0 / 3.0,
                Transform(reconstruction_curve, next_curve),
                Transform(mode_label, next_label),
            )
        self._play_for(3.0, FadeIn(metrics))
        self._finish_shot(SHOT_DURATIONS_SECONDS[4])
        self._shot_5_objects = VGroup(
            energy_axes,
            energy_bars,
            energy_labels,
            energy_equations,
            reconstruction_axes,
            reconstruction_curve,
            reconstruction_equation,
            mode_label,
            metrics,
        )

    def _build_db_spectrum(self, axes: Axes, fractional_bin: float) -> VGroup:
        spectrum = fractional_bin_dft(fractional_bin, 8)
        bars = VGroup()
        for index, coefficient in enumerate(spectrum):
            magnitude = max(float(abs(coefficient)) / 8.0, 1e-3)
            decibels = max(20.0 * np.log10(magnitude), -60.0)
            centre = float(index) + 0.5
            bars.add(
                Polygon(
                    axes.c2p(centre - 0.28, -60.0),
                    axes.c2p(centre + 0.28, -60.0),
                    axes.c2p(centre + 0.28, decibels),
                    axes.c2p(centre - 0.28, decibels),
                    color=PHASE_PALETTE[index],
                    stroke_width=0.7,
                    fill_color=PHASE_PALETTE[index],
                    fill_opacity=0.88,
                )
            )
        return bars

    def _shot_e1_6_bin_coherence_transition(self) -> None:
        self._begin_shot()
        self._play_for(2.0, FadeOut(self._shot_5_objects))

        spectrum_axes = Axes(
            x_range=[0, 8, 1],
            y_range=[-60, 0, 20],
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
                r"20\log_{10}\left(\frac{|X_\alpha[k]|}{N}\right)",
                color=WHITE,
            )
            .scale(0.85)
            .to_edge(UP, buff=0.28)
        )
        tone_formula = (
            MathTex(
                r"X_\alpha[k]=\sum_{n=0}^{N-1}"
                r"e^{i2\pi(\alpha-k)n/N}",
                color=CYAN,
            )
            .scale(0.68)
            .to_edge(DOWN, buff=0.32)
        )
        frequency_label = (
            MathTex(
                r"\alpha:2.00\longrightarrow2.50",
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
