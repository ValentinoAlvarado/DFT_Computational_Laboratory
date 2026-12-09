"""Manim scenes for corrected V4.4 working cards M10.1-M10.6."""

from __future__ import annotations

import numpy as np
from manim import (
    BLUE,
    GREEN,
    ORANGE,
    TEAL,
    WHITE,
    YELLOW,
    Axes,
    Arrow,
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
    bistatic_vertical_wavenumber,
    road_acceleration_psd,
)


def _curve(axes: Axes, xs: np.ndarray, ys: np.ndarray, color=BLUE) -> VMobject:
    points = [axes.c2p(float(x), float(y)) for x, y in zip(xs, ys, strict=True)]
    curve = VMobject()
    curve.set_points_as_corners(points)
    curve.set_stroke(color=color, width=2.5)
    return curve


class V4_M10_1_SSVEPZeroPaddingAndEEG(Scene):
    """Separate stimulus spacing from Rayleigh resolution and EEG source rates."""

    def construct(self) -> None:
        title = Text("M10.1 | SSVEP, EEG Y RESOLUCIÓN FÍSICA", font_size=24, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))
        axes = Axes(
            x_range=[11.0, 13.0, 0.5],
            y_range=[0, 1.2, 0.5],
            x_length=6.2,
            y_length=2.1,
            tips=False,
            axis_config={"include_numbers": False},
        ).move_to(np.array([-2.7, 0.75, 0]))
        components = [(11.8, BLUE), (12.0, YELLOW), (12.5, ORANGE)]
        stems = VGroup()
        dots = VGroup()
        for frequency, color in components:
            stems.add(
                Line(
                    axes.c2p(frequency, 0),
                    axes.c2p(frequency, 0.95),
                    color=color,
                    stroke_width=3.5,
                )
            )
            dots.add(Dot(axes.c2p(frequency, 0.95), color=color, radius=0.055))
        stimulus = MathTex(
            r"\Delta f_{\mathrm{estímulo}}=0.2\;\mathrm{Hz}"
            r"\quad\text{y}\quad0.5\;\mathrm{Hz}"
        ).scale(0.48).move_to(np.array([-2.65, -0.65, 0]))
        rayleigh = MathTex(
            r"\Delta f_R=\frac1T:"
            r"\quad T=1\;\mathrm{s}\Rightarrow1\;\mathrm{Hz},"
            r"\quad T=0.7\;\mathrm{s}\Rightarrow1.43\;\mathrm{Hz}"
        ).scale(0.43).move_to(np.array([-2.4, -1.35, 0]))
        zero_padding = Text(
            "Zero-padding densifica la malla; no reduce Δf_R",
            font_size=15,
            color=ORANGE,
        ).move_to(np.array([-2.6, -2.05, 0]))

        data = VGroup(
            MathTex(r"f_s=250\;\mathrm{Hz},\quad\tau=130\;\mathrm{ms},\quad f=12\;\mathrm{Hz}"),
            MathTex(r"\Delta f_{\mathrm{estímulo}}=0.2/0.5\;\mathrm{Hz}"),
            MathTex(r"\text{EEG bovino: }f_s=100\;\mathrm{Hz}"),
            MathTex(r"\partial_tu=\frac{ih}{2m|a|}\partial_x^2u"),
        ).arrange(np.array([0, -1, 0]), aligned_edge=np.array([-1, 0, 0]), buff=0.30)
        data.scale(0.54).move_to(np.array([2.35, 0.3, 0]))
        source_note = Text(
            "Sin banda delta 1–3 Hz ni cita no localizada",
            font_size=13,
            color=YELLOW,
        ).move_to(np.array([2.35, -2.25, 0]))

        self.play(Write(title), Create(axes), Create(stems), FadeIn(dots))
        self.play(Write(stimulus), Write(rayleigh), FadeIn(zero_padding))
        self.play(*[Write(item) for item in data], FadeIn(source_note), run_time=1.5)
        self.wait(0.7)


class V4_M10_2_OneBitDitherZeroCrossingPeriodogram(Scene):
    """Show event-based periodogram estimation from quantizer sign changes."""

    def construct(self) -> None:
        title = Text("M10.2 | PERIODIOGRAMAS DE 1 BIT CON DITHER", font_size=24, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))
        axes = Axes(
            x_range=[0, 2 * np.pi, np.pi / 2],
            y_range=[-1.5, 1.5, 1],
            x_length=9.2,
            y_length=2.1,
            tips=False,
            axis_config={"include_numbers": False},
        ).move_to(np.array([0, 0.85, 0]))
        times = np.linspace(0, 2 * np.pi, 1200)
        input_signal = 0.8 * np.sin(3 * times)
        dither = 0.18 * np.sin(11 * times + 0.4)
        binary_drive = input_signal + dither
        binary = np.where(binary_drive >= 0, 1.0, -1.0)
        input_curve = _curve(axes, times, input_signal, BLUE)
        drive_curve = _curve(axes, times, binary_drive, ORANGE)
        binary_indices = np.linspace(0, len(times) - 1, 120).astype(int)
        binary_points = []
        for left, right in zip(binary_indices[:-1], binary_indices[1:], strict=True):
            binary_points.append(axes.c2p(float(times[left]), float(binary[left])))
            binary_points.append(axes.c2p(float(times[right]), float(binary[left])))
            binary_points.append(axes.c2p(float(times[right]), float(binary[right])))
        binary_curve = VMobject().set_points_as_corners(binary_points)
        binary_curve.set_stroke(color=GREEN, width=2.5)
        crossing_indices = np.where(binary[1:] != binary[:-1])[0]
        crossing_points = VGroup(
            *[
                Dot(
                    axes.c2p(float(times[index]), 0.0),
                    color=YELLOW,
                    radius=0.045,
                )
                for index in crossing_indices
            ]
        )
        legend = VGroup(
            Text("x[n]", font_size=15, color=BLUE),
            Text("x[n]+d[n]", font_size=15, color=ORANGE),
            Text("y[n] ∈ {−1,+1}", font_size=15, color=GREEN),
        ).arrange(np.array([1, 0, 0]), buff=0.45).move_to(np.array([0, -0.55, 0]))
        event_label = MathTex(r"t_i^Z:\;\text{instantes de cambio de signo}")
        event_label.scale(0.58).move_to(np.array([0, -1.35, 0]))
        estimator = VGroup(
            MathTex(r"H_{\cos}(\omega,t_i^Z)"),
            MathTex(r"H_{\sin}(\omega,t_i^Z)"),
        ).arrange(np.array([1, 0, 0]), buff=0.7)
        estimator.scale(0.65).move_to(np.array([0, -2.2, 0]))
        method_note = Text(
            "Periodograma directo por eventos; no autocorrelación binaria indirecta",
            font_size=14,
            color=YELLOW,
        ).move_to(np.array([0, -3.0, 0]))

        self.play(
            Write(title), Create(axes), Create(input_curve),
            Create(drive_curve), Create(binary_curve), run_time=1.8,
        )
        self.play(FadeIn(crossing_points), FadeIn(legend), Write(event_label))
        self.play(FadeIn(estimator), FadeIn(method_note))
        self.wait(0.7)


class V4_M10_3_RoadSpatialToTemporalPSD(Scene):
    """Demonstrate f=vn and the dimensionally correct v^3 acceleration PSD."""

    def construct(self) -> None:
        title = Text(
            "M10.3 | DINÁMICA VEHICULAR: q(x) → PSD DE ACELERACIÓN",
            font_size=23,
            weight="BOLD",
        )
        title.to_edge(np.array([0, 1, 0]))
        road_axes = Axes(
            x_range=[0, 8, 2],
            y_range=[-1.2, 1.2, 1],
            x_length=5.6,
            y_length=1.65,
            tips=False,
            axis_config={"include_numbers": False},
        ).move_to(np.array([-3.0, 0.9, 0]))
        x = np.linspace(0, 8, 600)
        road = _curve(
            road_axes,
            x,
            0.45 * np.sin(2 * np.pi * 0.5 * x)
            + 0.18 * np.sin(2 * np.pi * 1.3 * x),
            TEAL,
        )
        speed_arrow = Arrow(
            np.array([-4.1, -0.25, 0]),
            np.array([-1.7, -0.25, 0]),
            color=YELLOW,
            buff=0,
        )
        speed_label = MathTex(r"v\;\mathrm{m/s}").scale(0.6)
        speed_label.next_to(speed_arrow, np.array([0, -1, 0]), buff=0.05)

        mapping = MathTex(r"f=vn,\qquad G_q(f)=\frac{G_q(n)}{v}")
        mapping.scale(0.65).move_to(np.array([2.3, 1.15, 0]))
        psd = MathTex(
            r"P_{aa}(vn)=(2\pi n)^4v^3G_q(n)"
        ).scale(0.7).move_to(np.array([2.3, 0.15, 0]))
        resonances = VGroup(
            MathTex(r"f_{\mathrm{body}}=1.64\;\mathrm{Hz}"),
            MathTex(r"f_{\mathrm{wheel}}\approx10\text{–}15\;\mathrm{Hz}"),
        ).arrange(np.array([0, -1, 0]), aligned_edge=np.array([-1, 0, 0]), buff=0.3)
        resonances.scale(0.6).move_to(np.array([2.3, -1.15, 0]))
        source_note = Text(
            "1.64 Hz: Wang et al. · ~10–15 Hz: Fig. 12, Qiu & Jettanasen",
            font_size=12,
            color=YELLOW,
        ).move_to(np.array([2.3, -2.05, 0]))
        psd_at_v1 = road_acceleration_psd([1.0], 1.0, [1.0])[0]
        psd_at_v2 = road_acceleration_psd([1.0], 2.0, [1.0])[0]
        speed_law = Text(
            f"Al duplicar v, PSD × {psd_at_v2 / psd_at_v1:.0f} (n y Gq fijos)",
            font_size=13,
            color=GREEN,
        ).move_to(np.array([2.3, -2.58, 0]))
        warning = MathTex(r"v^3\;\text{(no }v\text{)}").scale(0.6)
        warning.move_to(np.array([0, -3.0, 0]))

        self.play(
            Write(title), Create(road_axes), Create(road),
            Create(speed_arrow), FadeIn(speed_label),
        )
        self.play(Write(mapping), Write(psd))
        self.play(
            *[Write(item) for item in resonances],
            FadeIn(source_note), FadeIn(speed_law), Write(warning),
        )
        self.wait(0.7)


class V4_M10_4_KSpaceBGRAPPAAndPhotoacoustic(Scene):
    """Show the corrected fMRI acquisition and phase-stationary relation."""

    def construct(self) -> None:
        title = Text("M10.4 | ESPACIO-k Y TOMOGRAFÍA FOTOACÚSTICA", font_size=24, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))
        grid = VGroup()
        for row in range(7):
            for col in range(7):
                square = Square(
                    side_length=0.28,
                    stroke_color=TEAL,
                    stroke_width=0.8,
                    fill_color=BLUE if (row + 2 * col) % 4 == 0 else WHITE,
                    fill_opacity=0.18,
                )
                square.move_to(np.array([-3.2 + col * 0.34, 0.95 - row * 0.34, 0]))
                grid.add(square)
        k_label = MathTex(r"k_x,k_y\;\text{(espacio-k complejo)}").scale(0.55)
        k_label.move_to(np.array([-2.2, -1.75, 0]))
        pipeline = VGroup(
            Rectangle(width=1.55, height=0.72, color=ORANGE),
            Rectangle(width=1.55, height=0.72, color=GREEN),
        )
        pipeline[0].move_to(np.array([0.15, 0.95, 0]))
        pipeline[1].move_to(np.array([2.55, 0.95, 0]))
        pipeline_labels = VGroup(
            Text("BGRAPPA", font_size=16, color=ORANGE).move_to(pipeline[0]),
            Text("Reconstrucción", font_size=15, color=GREEN).move_to(pipeline[1]),
        )
        arrow = Arrow(
            np.array([0.95, 0.95, 0]),
            np.array([1.75, 0.95, 0]),
            color=YELLOW,
            buff=0.05,
        )
        acquisition = MathTex(
            r"n_{TR}=510,\;TR=1\;\mathrm{s}"
            r"\Rightarrow510\;\mathrm{s}"
        ).scale(0.6).move_to(np.array([1.35, -0.25, 0]))
        frames = MathTex(
            r"20\;\mathrm{s}\;\text{descartados}"
            r"\Rightarrow490\;\text{imágenes analizadas}"
        ).scale(0.55).move_to(np.array([1.35, -0.95, 0]))
        phase = MathTex(r"P=\frac{k_z''}{k}").scale(0.72)
        phase.move_to(np.array([1.35, -1.9, 0]))
        note = Text(
            "Wang & Burkholder (2019): fase estacionaria",
            font_size=14,
            color=YELLOW,
        ).move_to(np.array([1.35, -2.65, 0]))

        self.play(Write(title), FadeIn(grid), Write(k_label))
        self.play(FadeIn(pipeline), FadeIn(pipeline_labels), Create(arrow))
        self.play(Write(acquisition), Write(frames), Write(phase), FadeIn(note))
        self.wait(0.7)


class V4_M10_5_BistaticMIMOSARAndTHzDeconvolution(Scene):
    """Use bistatic wavenumber geometry and the cited l1-magic/IFD workflow."""

    def construct(self) -> None:
        title = Text("M10.5 | MIMO-SAR BIESTÁTICO Y DECONVOLUCIÓN THz", font_size=23, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))
        tx = Dot(np.array([-3.9, 1.0, 0]), color=BLUE, radius=0.09)
        rx = Dot(np.array([-1.7, 1.0, 0]), color=GREEN, radius=0.09)
        target = Dot(np.array([-2.8, -0.6, 0]), color=YELLOW, radius=0.09)
        geometry = VGroup(
            Line(tx.get_center(), target.get_center(), color=BLUE, stroke_width=2.5),
            Line(rx.get_center(), target.get_center(), color=GREEN, stroke_width=2.5),
            DashedLine(
                np.array([-4.4, -1.1, 0]),
                np.array([-1.2, -1.1, 0]),
                color=WHITE,
            ),
        )
        geometry_labels = VGroup(
            Text("Tx", font_size=16, color=BLUE).next_to(tx, np.array([0, 1, 0])),
            Text("Rx", font_size=16, color=GREEN).next_to(rx, np.array([0, 1, 0])),
            Text("Objetivo", font_size=15, color=YELLOW).next_to(target, np.array([0, -1, 0])),
        )
        k_formula = MathTex(
            r"\hat{k}_z="
            r"\sqrt{k^2-k_{xt}^2}+"
            r"\sqrt{k^2-k_{xr}^2-k_y^2}"
        ).scale(0.52).move_to(np.array([2.25, 1.25, 0]))
        method = VGroup(
            Text("Taylor + desacoplamiento", font_size=16, color=TEAL),
            Text("No interpolación de Stolt", font_size=15, color=ORANGE),
            Text("l1-magic (l1qc_logbarrier) + IFD", font_size=15, color=GREEN),
        ).arrange(np.array([0, -1, 0]), aligned_edge=np.array([-1, 0, 0]), buff=0.32)
        method.move_to(np.array([2.3, -0.25, 0]))
        band = MathTex(r"75\text{–}110\;\mathrm{GHz}\;\approx0.1\;\mathrm{THz}")
        band.scale(0.55).move_to(np.array([2.3, -2.0, 0]))
        cite = Text(
            "Gao et al. (2020) · Shang et al. (2019)",
            font_size=14,
            color=YELLOW,
        ).move_to(np.array([2.3, -2.75, 0]))

        self.play(
            Write(title), FadeIn(tx), FadeIn(rx), FadeIn(target),
            Create(geometry), FadeIn(geometry_labels),
        )
        self.play(Write(k_formula), FadeIn(method), FadeIn(k_z_note), Write(band), FadeIn(cite))
        self.wait(0.7)


class V4_M10_6_CDI_OAM_EDOFAndNanolithography(Scene):
    """Contrast CDI ill-conditioning, near diffraction-invariant OAM and lithography data."""

    def construct(self) -> None:
        title = Text("M10.6 | CDI, OAM EDOF Y NANOLITOGRAFÍA", font_size=24, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))
        cdi_axes = Axes(
            x_range=[0, 10, 2],
            y_range=[0, 1.1, 0.5],
            x_length=3.7,
            y_length=1.8,
            tips=False,
            axis_config={"include_numbers": False},
        ).move_to(np.array([-3.55, 0.7, 0]))
        index = np.linspace(0, 10, 250)
        singular_values = np.exp(-0.32 * index)
        sv_curve = _curve(cdi_axes, index, singular_values, ORANGE)
        beamstop = Circle(radius=0.28, color=WHITE, fill_color=WHITE, fill_opacity=1)
        beamstop.move_to(np.array([-3.55, -1.0, 0]))
        cdi_label = Text("Beamstop → mal condicionamiento", font_size=14, color=ORANGE)
        cdi_label.move_to(np.array([-3.55, -1.55, 0]))

        lens = Rectangle(width=0.22, height=1.65, color=TEAL, fill_opacity=0.2)
        lens.move_to(np.array([0.0, 0.55, 0]))
        beam_in = Arrow(np.array([-1.55, 0.55, 0]), np.array([-0.12, 0.55, 0]), color=BLUE, buff=0)
        beam_out = VGroup(
            Line(np.array([0.12, 0.85, 0]), np.array([1.8, 0.85, 0]), color=GREEN, stroke_width=3),
            Line(np.array([0.12, 0.55, 0]), np.array([1.8, 0.55, 0]), color=GREEN, stroke_width=3),
            Line(np.array([0.12, 0.25, 0]), np.array([1.8, 0.25, 0]), color=GREEN, stroke_width=3),
        )
        oam = Text("OAM · lente plana EDOF", font_size=15, color=TEAL)
        oam.move_to(np.array([0.8, 1.55, 0]))
        dof = MathTex(r"20\;\mathrm{mm},\quad14\times")
        dof.scale(0.58).move_to(np.array([0.8, -0.05, 0]))

        litho = VGroup(
            MathTex(r"300\times300\;\mathrm{mm}"),
            MathTex(r"f_{\min}=0.35\;\mathrm{mm}^{-1}"),
            MathTex(r"d=2.85\;\mathrm{mm},\quad5.3\%"),
        ).arrange(np.array([0, -1, 0]), aligned_edge=np.array([-1, 0, 0]), buff=0.3)
        litho.scale(0.52).move_to(np.array([3.7, 0.3, 0]))
        citation = Text(
            "Lin et al. (2025): casi invariante a difracción · Zhou et al. (2025)",
            font_size=12,
            color=YELLOW,
        ).move_to(np.array([1.6, -2.15, 0]))
        rasm_note = Text(
            "RASM 70 dB / 0.3 THz: retirado, no localizado",
            font_size=13,
            color=ORANGE,
        ).move_to(np.array([1.6, -2.7, 0]))

        self.play(
            Write(title), Create(cdi_axes), Create(sv_curve),
            FadeIn(beamstop), FadeIn(cdi_label),
        )
        self.play(FadeIn(lens), Create(beam_in), Create(beam_out), FadeIn(oam), Write(dof))
        self.play(*[Write(item) for item in litho], FadeIn(citation), FadeIn(rasm_note))
        self.wait(0.7)
