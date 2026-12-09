"""Manim scenes for V4.3 shots M8.3 and M8.4."""

from __future__ import annotations

import numpy as np
from manim import (
    BLUE,
    GREEN,
    ORANGE,
    PURPLE,
    TEAL,
    WHITE,
    YELLOW,
    Arrow,
    Axes,
    Circle,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    Line,
    MathTex,
    Rectangle,
    Scene,
    Text,
    VGroup,
    VMobject,
    Write,
)

from production.manim.v4.models import (
    fir_linear_phase_type,
    moving_average_cascade_db,
    state_space_minimality_ranks,
)


def _response_curve(axes: Axes, x_values: np.ndarray, y_values: np.ndarray, color) -> VMobject:
    curve = VMobject()
    points = [
        axes.c2p(float(x), float(y))
        for x, y in zip(x_values, y_values, strict=True)
    ]
    curve.set_points_as_corners(points)
    curve.set_stroke(color=color, width=2.7)
    return curve


class V4_M8_3_BodeFIRAndStateSpace(Scene):
    """Contrast pole-zero magnitude, FIR linear-phase conditions and minimal state models."""

    def construct(self) -> None:
        title = Text("M8.3 | BODE, FIR/IIR Y ESPACIOS DE ESTADO", font_size=24, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))

        center = np.array([-4.4, 0.2, 0])
        unit_circle = Circle(radius=1.15, color=WHITE, stroke_width=1.8).move_to(center)
        zero = Dot(center + np.array([0, 1.15, 0]), color=GREEN, radius=0.08)
        pole_a = Dot(
            center + 0.62 * np.array([np.cos(np.pi / 4), np.sin(np.pi / 4), 0]),
            color=ORANGE,
            radius=0.08,
        )
        pole_b = Dot(
            center + 0.62 * np.array([np.cos(-np.pi / 4), np.sin(-np.pi / 4), 0]),
            color=ORANGE,
            radius=0.08,
        )
        unit_label = MathTex(r"|z|=1").scale(0.48).move_to(center + np.array([0, -1.45, 0]))
        pole_zero_formula = MathTex(
            r"|H(e^{i\Omega})|"
            r"=|b_0|\frac{\prod_m|e^{i\Omega}-z_m|}{\prod_k|e^{i\Omega}-p_k|}"
        ).scale(0.48).move_to(np.array([-3.9, -1.95, 0]))
        geometry_label = Text(
            "Cero sobre |z|=1 → muesca; polo cercano → resonancia",
            font_size=13,
        ).move_to(np.array([-3.9, -2.48, 0]))

        symmetric = np.array([1.0, 2.0, 3.0, 2.0, 1.0])
        antisymmetric = np.array([-1.0, -2.0, 0.0, 2.0, 1.0])
        nonsymmetric = np.array([1.0, 2.0, 3.0, 1.0, 0.0])
        fir_types = [
            fir_linear_phase_type(symmetric),
            fir_linear_phase_type(antisymmetric),
            fir_linear_phase_type(nonsymmetric),
        ]
        fir_notes = VGroup(
            Text(f"h[n] simétrica → {fir_types[0]}", font_size=13, color=GREEN),
            Text(f"h[n] antisimétrica → {fir_types[1]}", font_size=13, color=GREEN),
            Text("FIR no simétrica → no garantiza fase lineal", font_size=13, color=ORANGE),
        )
        fir_heading = Text("FIR: condición de fase lineal", font_size=15, weight="BOLD")
        fir_heading.move_to(np.array([0.5, 1.75, 0]))
        fir_notes.arrange(np.array([0, -1, 0]), buff=0.16)
        fir_notes.move_to(np.array([0.5, 0.60, 0]))

        state = np.diag([0.5, 1.2])
        input_map = np.array([[1.0], [0.0]])
        output_map = np.array([[1.0, 0.0]])
        controllability_rank, observability_rank, minimal = state_space_minimality_ranks(
            state, input_map, output_map
        )
        state_heading = Text("Realización no mínima", font_size=15, weight="BOLD")
        state_heading.move_to(np.array([4.25, 1.75, 0]))
        state_formula = MathTex(
            r"A=\begin{bmatrix}0.5&0\\0&1.2\end{bmatrix},"
            r"\quad B=\begin{bmatrix}1\\0\end{bmatrix},"
            r"\quad C=\begin{bmatrix}1&0\end{bmatrix}"
        ).scale(0.43).move_to(np.array([4.2, 0.85, 0]))
        state_detail = MathTex(
            rf"\operatorname{{rank}}\\mathcal{{C}}={controllability_rank},"
            rf"\quad\operatorname{{rank}}\\mathcal{{O}}={observability_rank}"
        ).scale(0.48).move_to(np.array([4.2, 0.0, 0]))
        state_conclusion = Text(
            "autovalores A: 0.5 y 1.2",
            font_size=14,
            color=YELLOW,
        ).move_to(np.array([4.2, -0.75, 0]))
        pole_conclusion = Text(
            f"H(z) solo muestra el polo 0.5; mínima={minimal}",
            font_size=13,
            color=ORANGE,
        ).move_to(np.array([4.2, -1.28, 0]))
        minimal_condition = MathTex(
            r"\text{Polos}(H)=\operatorname{eig}(A)"
            r"\quad\text{si la realización es mínima}"
        ).scale(0.47).move_to(np.array([4.2, -2.05, 0]))

        self.play(
            Write(title), Create(unit_circle), FadeIn(zero),
            FadeIn(pole_a), FadeIn(pole_b), Write(unit_label), run_time=1.4,
        )
        self.play(Write(pole_zero_formula), FadeIn(geometry_label), run_time=0.8)
        self.play(FadeIn(fir_heading), FadeIn(fir_notes), run_time=1.0)
        self.play(
            FadeIn(state_heading), Write(state_formula), Write(state_detail),
            FadeIn(state_conclusion), FadeIn(pole_conclusion),
            Write(minimal_condition), run_time=1.4,
        )
        self.wait(0.8)


class V4_M8_4_MAFCascadeWithoutPLL(Scene):
    """Place three MAF stages inside ST-DFT/True-RMS, without PLL/FLL."""

    def construct(self) -> None:
        title = Text("M8.4 | CASCADA MAF EN ST-DFT Y TRUE-RMS", font_size=25, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))

        input_box = Rectangle(
            width=1.35, height=0.68, color=WHITE, fill_opacity=0.08
        ).move_to(np.array([-5.5, 1.25, 0]))
        input_label = Text("v(t)", font_size=18).move_to(input_box.get_center())
        stages = VGroup()
        for index, duration in enumerate([0.005, 0.010, 0.005]):
            box = Rectangle(
                width=1.25, height=0.68,
                color=TEAL,
                fill_color=TEAL,
                fill_opacity=0.18,
            ).move_to(np.array([-3.4 + index * 1.55, 1.25, 0]))
            label = Text(f"MAF {index + 1}", font_size=15)
            label.move_to(box.get_center())
            window_label = Text(f"T_w={duration*1000:.0f} ms", font_size=11)
            window_label.next_to(box, np.array([0, -1, 0]), buff=0.07)
            stages.add(VGroup(box, label, window_label))
        output_box = Rectangle(
            width=1.45, height=0.68, color=GREEN, fill_opacity=0.08
        ).move_to(np.array([2.3, 1.25, 0]))
        output_label = Text("ST-DFT", font_size=16, color=GREEN).move_to(output_box.get_center())
        arrows = VGroup(
            Arrow(np.array([-4.8, 1.25, 0]), np.array([-4.05, 1.25, 0]), buff=0, color=WHITE),
            Arrow(np.array([-2.78, 1.25, 0]), np.array([-2.5, 1.25, 0]), buff=0, color=WHITE),
            Arrow(np.array([-1.23, 1.25, 0]), np.array([-0.95, 1.25, 0]), buff=0, color=WHITE),
            Arrow(np.array([0.32, 1.25, 0]), np.array([1.55, 1.25, 0]), buff=0, color=WHITE),
        )
        true_rms = Rectangle(
            width=5.2, height=0.72, color=GREEN, fill_opacity=0.07
        ).move_to(np.array([-1.7, -0.05, 0]))
        rms_label = Text(
            "Bloque True-RMS con la misma cascada MAF",
            font_size=16,
            color=GREEN,
        ).move_to(true_rms.get_center())
        architecture = VGroup(
            input_box, input_label, stages, output_box,
            output_label, arrows, true_rms, rms_label,
        )

        frequencies = np.linspace(0.0, 1000.0, 700)
        durations = np.array([0.005, 0.010, 0.005])
        response_db = moving_average_cascade_db(frequencies, durations, floor_db=-220.0)
        axes = Axes(
            x_range=[0, 1000, 200],
            y_range=[-220, 5, 55],
            x_length=8.5,
            y_length=2.2,
            tips=False,
            axis_config={"include_numbers": False, "stroke_width": 1.1},
        ).move_to(np.array([0.0, -1.55, 0]))
        response_curve = _response_curve(axes, frequencies, response_db, BLUE)
        notch_line = DashedLine(
            axes.c2p(100, -220), axes.c2p(100, 0), color=YELLOW, dash_length=0.08
        )
        second_notch = DashedLine(
            axes.c2p(200, -220), axes.c2p(200, 0), color=YELLOW, dash_length=0.08
        )
        response_title = Text(
            "Respuesta idealizada de las tres ventanas rectangulares",
            font_size=14,
        ).move_to(np.array([0.0, -0.35, 0]))
        architecture_note = Text(
            "Sin PLL/FLL: la cascada opera dentro de ST-DFT y True-RMS",
            font_size=15,
            color=YELLOW,
        ).move_to(np.array([0.0, -3.25, 0]))
        attenuation_note = Text(
            "Fuente: muescas <−190 dB; lóbulos laterales de orden alto <−150 dB",
            font_size=13,
            color=WHITE,
        ).move_to(np.array([0.0, -3.72, 0]))
        maf_formula = MathTex(
            r"H_{\mathrm{MAF}}(z)=\frac{1}{N}\frac{1-z^{-N}}{1-z^{-1}}"
        ).scale(0.52).move_to(np.array([0.0, -2.72, 0]))

        self.play(Write(title), run_time=0.7)
        self.play(
            FadeIn(architecture), run_time=1.6
        )
        self.play(
            Create(axes), Create(response_curve),
            Create(notch_line), Create(second_notch),
            FadeIn(response_title), run_time=1.5,
        )
        self.play(
            Write(maf_formula), FadeIn(architecture_note),
            FadeIn(attenuation_note), run_time=1.1,
        )
        self.wait(0.8)
