"""Scene 03: circular/linear convolution, OLA/OLS and radix-2 FFT.

Render from the repository root with:
    uv run manim -qh --fps 60 -r 1920,1080 \
      production/manim/v5/scene_03_circular_conv_ola_ols_fft.py \
      Scene03CircularConvOlaOlsFFT

The render is intentionally silent; narration and sound design are separate
production tracks documented in the scene storyboard.
"""

from __future__ import annotations

from collections.abc import Callable
from math import log2

import numpy as np
from manim import (
    Axes,
    Circle,
    Create,
    DashedLine,
    Dot,
    DOWN,
    FadeIn,
    FadeOut,
    Indicate,
    LEFT,
    Line,
    linear,
    MathTex,
    MoveAlongPath,
    ORIGIN,
    ReplacementTransform,
    RIGHT,
    Rotate,
    RoundedRectangle,
    Scene,
    Square,
    TAU,
    Text,
    UP,
    VGroup,
    Write,
)

from dft_studio.experiments.scene_03_circular_conv_ola_ols_fft import (
    Scene03Experiment,
    radix2_operation_counts,
    run_scene03_experiment,
)

BACKGROUND = "#0B101B"
GRID = "#334155"
IVORY = "#F8FAFC"
CYAN = "#38BDF8"
AMBER = "#F59E0B"
CORAL = "#F43F5E"
GREEN = "#10B981"
MUTED = "#94A3B8"

SHOT_DURATIONS = (32.0, 34.0, 40.0, 40.0, 38.0, 26.0)
SCENE_DURATION_SECONDS = 210.0
SCENE_FRAME_RATE = 60
SCENE_FRAME_COUNT = 12_600


def _is_power_of_two(value: int) -> bool:
    return value > 0 and (value & (value - 1)) == 0


def _bit_reverse(index: int, bits: int) -> int:
    result = 0
    for bit in range(bits):
        result = (result << 1) | ((index >> bit) & 1)
    return result


def build_butterfly_graph(n_points: int = 8) -> VGroup:
    """Build an animated DIT radix-2 flow graph as a Manim VGroup.

    The left column is bit-reversed input; the right column is natural-order
    output.  Cyan denotes even-index branches, amber denotes odd-index branches
    and their twiddle-factor path.  The graph is intentionally capped at 16
    points to preserve legibility in a 16:9 frame.
    """
    if (
        not isinstance(n_points, int)
        or isinstance(n_points, bool)
        or not _is_power_of_two(n_points)
    ):
        raise ValueError("n_points must be a positive power of two")
    if n_points > 16:
        raise ValueError("the cinematic butterfly graph supports at most 16 points")

    stages = int(log2(n_points))
    if stages == 0:
        return VGroup(Dot(ORIGIN, color=CYAN), Text("x₀ = X₀", font_size=24))

    columns = stages + 1
    x_positions = np.linspace(-5.0, 5.0, columns)
    row_spacing = min(0.72, 4.6 / max(1, n_points - 1))
    y_positions = np.array(
        [(n_points - 1) / 2.0 - row for row in range(n_points)], dtype=float
    ) * row_spacing

    edges = VGroup()
    nodes = VGroup()
    labels = VGroup()
    headings = VGroup()

    bits = stages
    for row in range(n_points):
        start = np.array([x_positions[0], y_positions[row], 0.0])
        nodes.add(Dot(start, radius=0.055, color=IVORY))
        bit_reversed = _bit_reverse(row, bits)
        labels.add(
            MathTex(rf"x_{{{bit_reversed}}}", font_size=22, color=IVORY).next_to(
                start, LEFT, buff=0.12
            )
        )
    headings.add(Text("entrada bit-reversed", font_size=17, color=MUTED).next_to(
        np.array([x_positions[0], 2.9, 0.0]), UP, buff=0.08
    ))

    for stage in range(stages):
        stage_size = 2 ** (stage + 1)
        half = stage_size // 2
        x_left = float(x_positions[stage])
        x_right = float(x_positions[stage + 1])
        for block_start in range(0, n_points, stage_size):
            for offset in range(half):
                upper = block_start + offset
                lower = upper + half
                p_upper = np.array([x_left, y_positions[upper], 0.0])
                p_lower = np.array([x_left, y_positions[lower], 0.0])
                q_upper = np.array([x_right, y_positions[upper], 0.0])
                q_lower = np.array([x_right, y_positions[lower], 0.0])

                # Each 2×2 butterfly has two input-to-output branches per leg.
                edges.add(Line(p_upper, q_upper, color=CYAN, stroke_width=2.0))
                edges.add(Line(p_upper, q_lower, color=CYAN, stroke_width=1.7, stroke_opacity=0.78))
                edges.add(Line(p_lower, q_upper, color=AMBER, stroke_width=2.0))
                edges.add(
                    Line(
                        p_lower,
                        q_lower,
                        color=AMBER,
                        stroke_width=1.7,
                        stroke_opacity=0.78,
                    )
                )

                if block_start == 0 and offset == min(1, half - 1) and half > 1:
                    midpoint = 0.5 * (p_lower + q_upper)
                    labels.add(
                        MathTex(
                            rf"W_{{{stage_size}}}^{{{offset}}}",
                            font_size=18,
                            color=AMBER,
                        ).move_to(midpoint + np.array([0.0, -0.16, 0.0]))
                    )
        for row in range(n_points):
            point = np.array([x_right, y_positions[row], 0.0])
            nodes.add(Dot(point, radius=0.052, color=IVORY if stage == stages - 1 else MUTED))
        label = f"etapa {stage + 1}" if stage < stages - 1 else "salida natural"
        headings.add(
            Text(label, font_size=17, color=MUTED).move_to(
                np.array([x_right, 2.9, 0.0])
            )
        )

    for row in range(n_points):
        end = np.array([x_positions[-1], y_positions[row], 0.0])
        labels.add(
            MathTex(rf"X_{{{row}}}", font_size=22, color=IVORY).next_to(
                end, RIGHT, buff=0.12
            )
        )

    return VGroup(edges, nodes, labels, headings)


class Scene03CircularConvOlaOlsFFT(Scene):
    """Six-shot scientific film scene, exactly 210 seconds at 60 FPS."""

    def construct(self) -> None:
        self.camera.background_color = BACKGROUND
        self.experiment = run_scene03_experiment(seed=2026)
        self._grid = self._build_background_grid()
        self.add(self._grid)

        self._shot_e3_1_circular_aliasing_ring(duration=SHOT_DURATIONS[0])
        self._shot_e3_2_linear_padding_guard(duration=SHOT_DURATIONS[1])
        self._shot_e3_3_ola_vs_ols_blocks(duration=SHOT_DURATIONS[2])
        self._shot_e3_4_cooley_tukey_butterfly(duration=SHOT_DURATIONS[3])
        self._shot_e3_5_complexity_scaling(duration=SHOT_DURATIONS[4])
        self._shot_e3_6_validation_to_stochastic(duration=SHOT_DURATIONS[5])

        # Manim quantizes animation runtimes to whole frames.  Close any
        # positive sub-frame/rounding remainder explicitly so the master has
        # exactly the 12,600 frames required by the production timecode.
        rendered_frames = round(self.time * SCENE_FRAME_RATE)
        remaining_frames = SCENE_FRAME_COUNT - rendered_frames
        if remaining_frames > 0:
            self.wait(remaining_frames / SCENE_FRAME_RATE)

        final_frames = round(self.time * SCENE_FRAME_RATE)
        if final_frames != SCENE_FRAME_COUNT:
            raise RuntimeError(
                f"scene frame drift: {final_frames} frames, "
                f"expected {SCENE_FRAME_COUNT} frames"
            )

    def _build_background_grid(self) -> VGroup:
        grid = VGroup()
        for x in np.arange(-7.0, 7.01, 0.5):
            grid.add(
                Line(
                    np.array([x, -4.0, 0.0]),
                    np.array([x, 4.0, 0.0]),
                    color=GRID,
                    stroke_width=0.45,
                    stroke_opacity=0.18,
                )
            )
        for y in np.arange(-4.0, 4.01, 0.5):
            grid.add(
                Line(
                    np.array([-7.2, y, 0.0]),
                    np.array([7.2, y, 0.0]),
                    color=GRID,
                    stroke_width=0.45,
                    stroke_opacity=0.18,
                )
            )
        grid.set_z_index(-100)
        return grid

    def _clear_shot(self) -> None:
        visible = [mob for mob in self.mobjects if mob is not self._grid]
        if visible:
            self.play(*(FadeOut(mob) for mob in visible), run_time=0.8)
        if self._grid not in self.mobjects:
            self.add(self._grid)

    def _shot_title(self, shot: str, title: str) -> VGroup:
        marker = Text(shot, font_size=17, color=AMBER)
        heading = Text(title, font_size=30, color=IVORY, weight="BOLD")
        heading.scale_to_fit_width(12.4)
        return VGroup(marker, heading).arrange(DOWN, buff=0.08).to_edge(UP, buff=0.28)

    def _complete_shot(
        self,
        started_at: float,
        duration: float,
        motion: Callable[[float], None] | None = None,
    ) -> None:
        elapsed = self.time - started_at
        remaining = duration - elapsed
        if remaining < -1.0 / SCENE_FRAME_RATE:
            raise RuntimeError(
                f"shot exceeded budget by {-remaining:.4f} s (budget {duration:.1f} s)"
            )
        if motion is not None and remaining > 1.2:
            motion(remaining - 0.8)
            remaining = duration - (self.time - started_at)
        if remaining > 1e-4:
            self.wait(remaining)

    @staticmethod
    def _ring(
        values: np.ndarray,
        radius: float,
        color: str,
        *,
        phase: float = 0.0,
        show_values: bool = True,
    ) -> VGroup:
        ring = Circle(radius=radius, color=color, stroke_width=2.3, stroke_opacity=0.85)
        markers = VGroup()
        labels = VGroup()
        count = int(values.size)
        for index, value in enumerate(values):
            angle = phase - TAU * index / count - np.pi / 2.0
            position = np.array([radius * np.cos(angle), radius * np.sin(angle), 0.0])
            markers.add(Dot(position, radius=0.075, color=color))
            if show_values:
                labels.add(
                    Text(f"{float(np.real(value)):.2g}", font_size=15, color=IVORY).move_to(
                        position * 1.16
                    )
                )
        return VGroup(ring, markers, labels)

    @staticmethod
    def _sample_row(
        values: np.ndarray,
        total: int,
        y: float,
        color: str,
        label: str,
        *,
        width: float = 0.54,
    ) -> VGroup:
        group = VGroup()
        header = Text(label, font_size=19, color=color).move_to(np.array([-5.55, y, 0.0]))
        group.add(header)
        x0 = -4.2
        gap = 0.035
        for index in range(total):
            active = index < values.size
            cell_color = color if active else GREEN
            value = float(values[index]) if active else 0.0
            cell = Square(side_length=width, stroke_color=cell_color, stroke_width=1.3)
            cell.set_fill(cell_color if active else GREEN, opacity=0.17 if active else 0.07)
            cell.move_to(np.array([x0 + index * (width + gap), y, 0.0]))
            numeral = Text(f"{value:.2g}", font_size=13, color=IVORY).move_to(cell)
            group.add(cell, numeral)
        return group

    @staticmethod
    def _block_strip(
        values: np.ndarray,
        block_count: int,
        block_size: int,
        y0: float,
        label: str,
        *,
        mode: str,
    ) -> VGroup:
        heading = Text(label, font_size=21, color=IVORY).move_to(
            np.array([-5.8, y0 + 0.28, 0.0])
        )
        group = VGroup(heading)
        x0 = -4.45
        cell_size = 0.36
        cell_gap = 0.035
        row_gap = 0.39
        for block_index in range(block_count):
            y = y0 - block_index * row_gap
            if mode == "ola":
                source = values[block_index * block_size : (block_index + 1) * block_size]
                display = np.zeros(block_size + 3, dtype=float)
                display[: source.size] = source
                colors = [CYAN] * 5 + [GREEN] * 3
                group.add(
                    Text(f"b{block_index}", font_size=13, color=MUTED).move_to(
                        np.array([x0 - 0.35, y, 0.0])
                    )
                )
            else:
                start = block_index * block_size - 3
                positions = np.arange(start, start + block_size + 3)
                display = np.array(
                    [values[p] if 0 <= p < values.size else 0.0 for p in positions],
                    dtype=float,
                )
                colors = [CORAL] * 3 + [GREEN] * 5
                group.add(
                    Text(f"b{block_index}", font_size=13, color=MUTED).move_to(
                        np.array([x0 - 0.35, y, 0.0])
                    )
                )
            for col in range(block_size + 3):
                cell_color = colors[col]
                cell = Square(side_length=cell_size, stroke_color=cell_color, stroke_width=1.0)
                cell.set_fill(cell_color, opacity=0.15)
                cell.move_to(
                    np.array([x0 + col * (cell_size + cell_gap), y, 0.0])
                )
                numeral = Text(f"{display[col]:.1f}", font_size=10, color=IVORY).move_to(cell)
                group.add(cell, numeral)
        return group

    def _shot_e3_1_circular_aliasing_ring(self, duration: float) -> None:
        started = self.time
        self._clear_shot()
        exp = self.experiment
        title = self._shot_title("E3.1  ·  06:46–07:18", "CONVOLUCIÓN SOBRE EL GRUPO CÍCLICO")
        outer = self._ring(np.pad(exp.circular_x, (0, 1)), 2.28, CYAN)
        inner = self._ring(np.pad(exp.circular_h, (0, 4)), 1.28, AMBER)
        outer.move_to(ORIGIN + DOWN * 0.1)
        inner.move_to(ORIGIN + DOWN * 0.1)
        formula = MathTex(
            r"y_{\mathrm{circ}}[n]=\sum_{m=0}^{N-1}"
            r"x_1[m]x_2[(n-m)\bmod N]",
            color=IVORY,
        ).scale(0.78).to_edge(DOWN, buff=0.55)
        wrap_note = Text(
            f"N={exp.circular_length}   ·   soporte lineal={exp.linear_output.size}"
            "   ·   cola → inicio",
            font_size=19,
            color=CORAL,
        ).next_to(formula, UP, buff=0.2)
        self.play(Write(title), Create(outer[0]), FadeIn(outer[1:]), run_time=2.8)
        self.play(Create(inner[0]), FadeIn(inner[1:]), run_time=2.2)
        self.play(Write(formula), FadeIn(wrap_note), run_time=2.0)
        pulse_path = Circle(radius=1.28).move_to(inner.get_center())
        pulse = Dot(pulse_path.point_from_proportion(0.78), color=CORAL, radius=0.12)
        self.add(pulse)
        self.play(
            MoveAlongPath(pulse, pulse_path, rate_func=linear),
            inner.animate.rotate(-TAU),
            run_time=7.5,
        )
        alias_value = float(exp.insufficient_padding_error)
        alias = MathTex(
            rf"|y_{{\mathrm{{circ}}}}-y_{{\mathrm{{lin}}}}|_{{\max}}"
            rf"={alias_value:.3g}",
            color=CORAL,
        ).scale(0.72).next_to(wrap_note, UP, buff=0.14)
        self.play(FadeIn(alias), run_time=1.4)
        self.wait(2.0)
        self._complete_shot(
            started,
            duration,
            motion=lambda run_time: self.play(
                Rotate(outer, -TAU * 2, rate_func=linear),
                Rotate(inner, -TAU * 2, rate_func=linear),
                run_time=run_time,
            ),
        )

    def _shot_e3_2_linear_padding_guard(self, duration: float) -> None:
        started = self.time
        self._clear_shot()
        exp = self.experiment
        title = self._shot_title("E3.2  ·  07:18–07:52", "ZERO-PADDING: ABRIR EL ESPACIO DE GUARDA")
        row_x = self._sample_row(exp.circular_x, 16, 1.45, CYAN, r"x_1[n]")
        row_h = self._sample_row(exp.circular_h, 16, 0.45, AMBER, r"h[n]")
        guard = RoundedRectangle(
            width=4.86,
            height=1.65,
            corner_radius=0.08,
            stroke_color=GREEN,
            stroke_width=1.7,
            fill_color=GREEN,
            fill_opacity=0.025,
        ).move_to(np.array([1.75, 0.95, 0.0]))
        guard_label = Text("zona de guarda = 0", font_size=17, color=GREEN).move_to(
            np.array([1.75, 1.75, 0.0])
        )
        equation = MathTex(
            r"N\geq N_1+N_2-1\quad\Longrightarrow\quad{}"
            r"y_{\mathrm{circ}}[n]=y_{\mathrm{lin}}[n]",
            color=IVORY,
        ).scale(0.73).to_edge(DOWN, buff=0.7)
        note = Text(
            f"N mínimo = {exp.circular_x.size + exp.circular_h.size - 1}"
            f"   ·   N radix-2 = {exp.sufficient_padding_length}",
            font_size=19,
            color=GREEN,
        ).next_to(equation, UP, buff=0.2)
        caution = Text(
            "Rellenar solo una secuencia no garantiza N ≥ N₁ + N₂ − 1.",
            font_size=18,
            color=CORAL,
        ).next_to(row_h, DOWN, buff=0.35)
        self.play(Write(title), FadeIn(row_x), FadeIn(row_h), run_time=3.0)
        self.play(Create(guard), FadeIn(guard_label), run_time=2.0)
        self.play(Write(equation), FadeIn(note), run_time=2.0)
        self.play(FadeIn(caution), run_time=1.3)
        self.play(
            row_x.animate.shift(LEFT * 0.1),
            row_h.animate.shift(RIGHT * 0.1),
            guard.animate.set_stroke(width=3.0, color=GREEN),
            run_time=2.5,
        )
        self.wait(2.0)
        self._complete_shot(
            started,
            duration,
            motion=lambda run_time: self.play(
                row_x.animate.shift(LEFT * 0.14),
                row_h.animate.shift(RIGHT * 0.14),
                run_time=run_time,
            ),
        )

    def _shot_e3_3_ola_vs_ols_blocks(self, duration: float) -> None:
        started = self.time
        self._clear_shot()
        exp = self.experiment
        title = self._shot_title(
            "E3.3  ·  07:52–08:32",
            "FILTRADO POR BLOQUES: DOS RUTAS, UNA SALIDA",
        )
        parameters = MathTex(r"L=5,\quad M=4,\quad N_{\mathrm{FFT}}=8", color=IVORY).scale(0.78)
        parameters.next_to(title, DOWN, buff=0.25)
        ola = self._block_strip(
            exp.block_demo_signal,
            block_count=4,
            block_size=5,
            y0=1.5,
            label="OLA",
            mode="ola",
        ).shift(UP * 0.1)
        ols = self._block_strip(
            exp.block_demo_signal,
            block_count=5,
            block_size=5,
            y0=-0.43,
            label="OLS",
            mode="ols",
        ).shift(DOWN * 0.05)
        separator = DashedLine(LEFT * 6.1, RIGHT * 6.1, color=MUTED, stroke_opacity=0.6)
        separator.move_to(np.array([0.0, -0.05, 0.0]))
        ola_note = Text(
            "3 muestras de cola se SUMAN al bloque siguiente",
            font_size=16,
            color=GREEN,
        ).move_to(np.array([3.4, 1.72, 0.0]))
        ols_note = Text(
            "3 primeras salidas se DESCARTAN · bloque 5 = flush final M−1",
            font_size=15,
            color=CORAL,
        ).move_to(np.array([3.4, -2.55, 0.0]))
        equality = MathTex(
            r"\max|y_{\mathrm{OLA}}-y_{\mathrm{OLS}}|"
            rf"={np.max(np.abs(exp.block_demo_ola-exp.block_demo_ols)):.1e}",
            color=GREEN,
        ).scale(0.68).to_edge(DOWN, buff=0.35)
        self.play(Write(title), FadeIn(parameters), run_time=2.5)
        self.play(FadeIn(ola), FadeIn(ols), Create(separator), run_time=3.2)
        self.play(FadeIn(ola_note), FadeIn(ols_note), run_time=1.5)
        for row in range(4):
            ola_row = VGroup(*ola.submobjects[1 + row * 17 : 1 + (row + 1) * 17])
            self.play(Indicate(ola_row, color=GREEN), run_time=0.55)
        for row in range(5):
            ols_row = VGroup(*ols.submobjects[1 + row * 17 : 1 + (row + 1) * 17])
            self.play(Indicate(ols_row, color=CORAL), run_time=0.55)
        self.play(Write(equality), run_time=1.4)
        self.wait(2.0)
        self._complete_shot(
            started,
            duration,
            motion=lambda run_time: self.play(
                ola.animate.shift(LEFT * 0.10),
                ols.animate.shift(RIGHT * 0.10),
                run_time=run_time,
            ),
        )

    def _shot_e3_4_cooley_tukey_butterfly(self, duration: float) -> None:
        started = self.time
        self._clear_shot()
        title = self._shot_title(
            "E3.4  ·  08:32–09:12",
            "COOLEY–TUKEY DIT: PARIDAD Y MARIPOSA RADIX-2",
        )
        graph = build_butterfly_graph(8).scale(0.84).move_to(np.array([0.0, -0.35, 0.0]))
        even = MathTex(
            r"E[k]=\operatorname{DFT}_{N/2}\{x[2n]\}",
            color=CYAN,
        ).scale(0.66)
        odd = MathTex(
            r"O[k]=\operatorname{DFT}_{N/2}\{x[2n+1]\}",
            color=AMBER,
        ).scale(0.66)
        combine = MathTex(
            r"X[k]=E[k]+W_N^kO[k],\quad{}"
            r"X[k+N/2]=E[k]-W_N^kO[k]",
            color=IVORY,
        ).scale(0.66)
        equations = VGroup(even, odd, combine).arrange(DOWN, buff=0.12).to_edge(DOWN, buff=0.22)
        dit_dif = Text(
            "DIT: entrada bit-reversed · twiddle antes de combinar"
            "     |     DIF: salida bit-reversed · twiddle después",
            font_size=13,
            color=MUTED,
        ).next_to(equations, UP, buff=0.12)
        self.play(Write(title), run_time=1.4)
        self.play(Create(graph), run_time=6.0)
        self.play(Write(equations), FadeIn(dit_dif), run_time=3.0)
        for _stage in range(3):
            stage_edges = graph[0]
            if len(stage_edges):
                self.play(stage_edges.animate.set_stroke(width=2.7), run_time=1.25)
                self.play(stage_edges.animate.set_stroke(width=1.7), run_time=0.75)
        self.wait(2.0)
        flow_edge = graph[0][0]
        pulse = Dot(flow_edge.get_start(), color=IVORY, radius=0.075)
        self.add(pulse)
        self._complete_shot(
            started,
            duration,
            motion=lambda run_time: self.play(
                MoveAlongPath(pulse, flow_edge, rate_func=linear),
                run_time=run_time,
            ),
        )

    def _shot_e3_5_complexity_scaling(self, duration: float) -> None:
        started = self.time
        self._clear_shot()
        counts = radix2_operation_counts(2**20)
        title = self._shot_title(
            "E3.5  ·  09:12–09:50",
            "LA FACTORIZACIÓN CAMBIA EL COSTO, NO LA DFT",
        )

        exponents = np.arange(4, 21, dtype=np.float64)
        sizes = np.power(2.0, exponents)
        direct_log = np.log10(sizes**2)
        fft_log = np.log10((sizes / 2.0) * exponents)
        axes = Axes(
            x_range=[4, 20, 4],
            y_range=[2, 14, 2],
            x_length=6.4,
            y_length=4.0,
            tips=False,
            axis_config={"color": MUTED, "stroke_width": 1.3},
        ).move_to(np.array([3.3, -0.2, 0.0]))
        direct_curve = axes.plot_line_graph(
            x_values=exponents,
            y_values=direct_log,
            add_vertex_dots=False,
            line_color=CORAL,
            stroke_width=3,
        )
        fft_curve = axes.plot_line_graph(
            x_values=exponents,
            y_values=fft_log,
            add_vertex_dots=False,
            line_color=CYAN,
            stroke_width=3,
        )
        x_label = Text("log₂ N", font_size=17, color=IVORY).next_to(axes, DOWN, buff=0.12)
        y_label = Text("log₁₀ operaciones", font_size=16, color=IVORY).rotate(np.pi / 2).next_to(
            axes, LEFT, buff=0.12
        )
        legend = VGroup(
            Text("DFT densa: N²", font_size=19, color=CORAL),
            Text("FFT radix-2: (N/2) log₂N", font_size=19, color=CYAN),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to(np.array([-3.1, 1.3, 0.0]))
        recurrence = MathTex(
            r"T(N)=2T(N/2)+cN\;\Rightarrow\;O(N\log_2N)",
            color=IVORY,
        ).scale(0.68).move_to(np.array([-3.0, -0.15, 0.0]))
        count_text = VGroup(
            Text(f"N = 2²⁰ = {counts.n_points:,}", font_size=18, color=IVORY),
            Text(f"DFT densa: {counts.direct_dft_term_products:,}", font_size=17, color=CORAL),
            Text(f"FFT: {counts.radix2_butterfly_twiddle_slots:,} slots", font_size=17, color=CYAN),
            Text(f"Twiddles ≠ 1: {counts.radix2_nonunity_twiddles:,}", font_size=16, color=AMBER),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.1).move_to(np.array([-3.0, -1.75, 0.0]))
        caveat = Text(
            "Conteo algebraico nominal; el tiempo real depende de memoria, caché y paralelismo.",
            font_size=14,
            color=MUTED,
        ).to_edge(DOWN, buff=0.12)
        self.play(Write(title), run_time=1.5)
        self.play(FadeIn(axes), Create(direct_curve), Create(fft_curve), run_time=4.5)
        self.play(FadeIn(x_label), FadeIn(y_label), FadeIn(legend), Write(recurrence), run_time=2.0)
        self.play(FadeIn(count_text), FadeIn(caveat), run_time=2.0)
        self.wait(2.0)
        direct_path = Line(
            axes.c2p(4, float(direct_log[0])),
            axes.c2p(20, float(direct_log[-1])),
        )
        fft_path = Line(
            axes.c2p(4, float(fft_log[0])),
            axes.c2p(20, float(fft_log[-1])),
        )
        direct_pulse = Dot(direct_path.get_start(), color=CORAL, radius=0.07)
        fft_pulse = Dot(fft_path.get_start(), color=CYAN, radius=0.07)
        self.add(direct_pulse, fft_pulse)
        self._complete_shot(
            started,
            duration,
            motion=lambda run_time: self.play(
                MoveAlongPath(direct_pulse, direct_path, rate_func=linear),
                MoveAlongPath(fft_pulse, fft_path, rate_func=linear),
                run_time=run_time,
            ),
        )

    def _shot_e3_6_validation_to_stochastic(self, duration: float) -> None:
        started = self.time
        self._clear_shot()
        exp: Scene03Experiment = self.experiment
        title = self._shot_title(
            "E3.6  ·  09:50–10:16",
            "VALIDACIÓN NUMÉRICA Y TRANSICIÓN ESTOCÁSTICA",
        )
        metrics = VGroup(
            MathTex(r"N_{\mathrm{pad}}\geq N_1+N_2-1", color=GREEN),
            MathTex(rf"\epsilon_{{\mathrm{{pad}}}}={exp.padded_error:.1e}", color=GREEN),
            MathTex(rf"\epsilon_{{\mathrm{{OLA}}}}={exp.long_ola_max_error:.1e}", color=GREEN),
            MathTex(rf"\epsilon_{{\mathrm{{OLS}}}}={exp.long_ols_max_error:.1e}", color=GREEN),
            MathTex(rf"\epsilon_{{\mathrm{{FFT}}}}={exp.fft_relative_error:.1e}", color=GREEN),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.14).scale(0.66)
        metrics.move_to(np.array([-3.0, -0.2, 0.0]))
        metric_title = Text("RESIDUOS float64", font_size=19, color=GREEN).next_to(
            metrics, UP, buff=0.2
        )
        signal_axes = Axes(
            x_range=[0, exp.stochastic_signal.size, 64],
            y_range=[-3.5, 3.5, 1.75],
            x_length=6.1,
            y_length=1.65,
            tips=False,
            axis_config={"color": MUTED},
        ).move_to(np.array([3.2, 1.15, 0.0]))
        initial_signal = signal_axes.plot_line_graph(
            x_values=np.arange(64),
            y_values=exp.stochastic_signal[:64],
            add_vertex_dots=False,
            line_color=AMBER,
            stroke_width=1.7,
        )
        signal = signal_axes.plot_line_graph(
            x_values=np.arange(exp.stochastic_signal.size),
            y_values=exp.stochastic_signal,
            add_vertex_dots=False,
            line_color=AMBER,
            stroke_width=1.7,
        )
        spectrum_max = float(np.max(exp.stochastic_spectrum)) * 1.08
        spectrum_axes = Axes(
            x_range=[0, exp.stochastic_spectrum.size - 1, 32],
            y_range=[0, spectrum_max, spectrum_max / 4],
            x_length=6.1,
            y_length=1.8,
            tips=False,
            axis_config={"color": MUTED},
        ).move_to(np.array([3.2, -1.0, 0.0]))
        spectrum = spectrum_axes.plot_line_graph(
            x_values=np.arange(exp.stochastic_spectrum.size),
            y_values=exp.stochastic_spectrum,
            add_vertex_dots=False,
            line_color=CYAN,
            stroke_width=1.8,
        )
        transition_note = Text(
            "N: 64 → 256  (×4)     ·     S1 sintético     ·     semilla 2026",
            font_size=17,
            color=AMBER,
        ).next_to(title, DOWN, buff=0.18)
        spectrum_formula = MathTex(
            r"|X[k]|=|\operatorname{FFT}_{256}\{\epsilon[n]\}|",
            color=CYAN,
        ).scale(0.66).next_to(spectrum_axes, DOWN, buff=0.1)
        self.play(Write(title), FadeIn(transition_note), run_time=1.5)
        self.play(FadeIn(metric_title), Write(metrics), run_time=2.0)
        self.play(Create(signal_axes), Create(initial_signal), run_time=1.3)
        self.play(ReplacementTransform(initial_signal, signal), run_time=1.2)
        self.play(Create(spectrum_axes), Create(spectrum), Write(spectrum_formula), run_time=3.2)
        self.wait(1.5)
        # The outgoing spectrum becomes the first visual plate of SC04.
        self.play(
            FadeOut(
                VGroup(
                    title,
                    transition_note,
                    metric_title,
                    metrics,
                    signal_axes,
                    signal,
                    spectrum_formula,
                )
            ),
            spectrum_axes.animate.scale(1.9).move_to(ORIGIN),
            spectrum.animate.scale(1.9).move_to(ORIGIN),
            run_time=2.0,
        )
        cursor = DashedLine(
            spectrum_axes.c2p(0, 0),
            spectrum_axes.c2p(0, spectrum_max),
            color=AMBER,
            stroke_width=1.4,
        )
        self.add(cursor)
        cursor_path = Line(
            spectrum_axes.c2p(0, spectrum_max * 0.92),
            spectrum_axes.c2p(exp.stochastic_spectrum.size - 1, spectrum_max * 0.92),
        )
        self._complete_shot(
            started,
            duration,
            motion=lambda run_time: self.play(
                MoveAlongPath(cursor, cursor_path, rate_func=linear),
                run_time=run_time,
            ),
        )
