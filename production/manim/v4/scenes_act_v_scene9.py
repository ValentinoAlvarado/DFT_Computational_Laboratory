"""Manim scenes for corrected V4.4 working cards M9.1-M9.6."""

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
    block_response_frequency,
    cross_spectral_stokes_terms,
    kolmogorov_power_law,
    sampling_frequency_from_period,
    symmetric_sideband_frequencies,
)


def _curve(axes: Axes, xs: np.ndarray, ys: np.ndarray, color=BLUE) -> VMobject:
    points = [axes.c2p(float(x), float(y)) for x, y in zip(xs, ys, strict=True)]
    curve = VMobject()
    curve.set_points_as_corners(points)
    curve.set_stroke(color=color, width=2.5)
    return curve


def _panel_text(
    content: str,
    position: np.ndarray,
    color=WHITE,
    size: int = 17,
) -> Text:
    return Text(content, font_size=size, color=color).move_to(position)


class V4_M9_1_AdaptiveSTFFTForNavalMicrogrids(Scene):
    """Contrast low-rate MPM limitations with eigenvalue-adapted ST-FFT."""

    def construct(self) -> None:
        title = Text("M9.1 | CALIDAD DE ENERGÍA EN MICRO-REDES", font_size=25, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))
        axes = Axes(
            x_range=[0, 10, 2],
            y_range=[59, 65, 1],
            x_length=6.0,
            y_length=2.7,
            tips=False,
            axis_config={"include_numbers": True, "font_size": 14},
        ).move_to(np.array([-2.7, 0.55, 0]))
        time = np.linspace(0, 10, 300)
        frequency = 60 + 4 * np.clip((time - 1.0) / 8.0, 0, 1)
        drift = _curve(axes, time, frequency, YELLOW)
        start = Dot(axes.c2p(1, 60), color=GREEN, radius=0.06)
        end = Dot(axes.c2p(9, 64), color=ORANGE, radius=0.06)
        drift_label = MathTex(r"f_0:60\;\mathrm{Hz}\rightarrow64\;\mathrm{Hz}")
        drift_label.scale(0.55).move_to(np.array([-2.7, -1.25, 0]))

        mpm_box = Rectangle(width=3.3, height=0.82, color=ORANGE)
        mpm_box.move_to(np.array([2.85, 1.10, 0]))
        mpm_text = Text("MPM tradicional", font_size=20, color=ORANGE)
        mpm_text.move_to(mpm_box)
        mpm_note = Text("resolución degradada a baja fₛ", font_size=15)
        mpm_note.next_to(mpm_box, np.array([0, -1, 0]), buff=0.12)

        stfft_box = Rectangle(width=3.3, height=0.82, color=TEAL)
        stfft_box.move_to(np.array([2.85, -0.35, 0]))
        stfft_text = Text("ST-FFT adaptada", font_size=20, color=TEAL)
        stfft_text.move_to(stfft_box)
        stfft_note = Text("ventana ajustada por autovalores · S-TPAS", font_size=14)
        stfft_note.next_to(stfft_box, np.array([0, -1, 0]), buff=0.12)

        mafs = VGroup()
        for index in range(3):
            box = Rectangle(width=0.92, height=0.55, color=GREEN)
            box.move_to(np.array([1.75 + index * 1.10, -2.15, 0]))
            label = Text(f"MAF {index + 1}", font_size=14, color=GREEN).move_to(box)
            mafs.add(VGroup(box, label))
        ltp = Text("L-TPAS · tres MAF en cascada", font_size=15, color=GREEN)
        ltp.next_to(mafs, np.array([0, -1, 0]), buff=0.08)
        params = MathTex(r"f_s=5\;\mathrm{kHz},\qquad T_W=0.02\;\mathrm{s}")
        params.scale(0.55).move_to(np.array([-2.7, -2.05, 0]))

        self.play(Write(title), Create(axes), Create(drift), FadeIn(start), FadeIn(end))
        self.play(Write(drift_label), FadeIn(mpm_box), FadeIn(mpm_text), FadeIn(mpm_note))
        self.play(FadeIn(stfft_box), FadeIn(stfft_text), FadeIn(stfft_note))
        self.play(FadeIn(mafs), FadeIn(ltp), Write(params))
        self.wait(0.7)


class V4_M9_2_MSEFivePeakSincCorrection(Scene):
    """Show five MSE spectral lines and the rectangular-window sinc kernel."""

    def construct(self) -> None:
        title = Text("M9.2 | POLARIMETRÍA MSE: CINCO PICOS", font_size=25, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))
        axes = Axes(
            x_range=[0, 6, 1],
            y_range=[0, 1.25, 0.25],
            x_length=9.0,
            y_length=2.25,
            tips=False,
            axis_config={"include_numbers": False},
        ).move_to(np.array([0, 0.85, 0]))
        positions = np.array([0.65, 1.75, 2.8, 4.0, 5.25])
        labels = [r"3f_2-f_1", r"2f_1", r"f_1+f_2", r"2f_2", r"3f_1-f_2"]
        stems = VGroup()
        dots = VGroup()
        annotations = VGroup()
        for index, (position, label) in enumerate(zip(positions, labels, strict=True)):
            height = 0.75 + 0.08 * (index % 3)
            stems.add(
                Line(
                    axes.c2p(float(position), 0),
                    axes.c2p(float(position), height),
                    color=YELLOW,
                    stroke_width=4,
                )
            )
            dots.add(Dot(axes.c2p(float(position), height), color=YELLOW, radius=0.055))
            annotations.add(
                MathTex(label).scale(0.42).next_to(
                    axes.c2p(float(position), height),
                    np.array([0, 1, 0]),
                    buff=0.08,
                )
            )
        response_frequency = block_response_frequency(500_000.0, 100)
        sample_info = MathTex(
            rf"f_s=500\;\mathrm{{kHz}},\quad M=100,"
            rf"\quad f_r=\frac{{f_s}}{{M}}={response_frequency / 1000:.0f}\;\mathrm{{kHz}}"
        ).scale(0.58).move_to(np.array([0, -0.8, 0]))
        cutoff = MathTex(
            r"f_c=500\;\mathrm{Hz}\;(\text{lock-in analógico}),"
            r"\quad I_\pi=0"
        ).scale(0.55).move_to(np.array([0, -1.45, 0]))
        gamma = MathTex(
            r"\gamma=\frac12\arctan\!\left(\frac{A_{2f_1}}{A_{2f_2}}\right)-\frac{\pi}{8}"
        ).scale(0.47).move_to(np.array([0, -2.05, 0]))

        kernel_axes = Axes(
            x_range=[-4, 4, 2],
            y_range=[-0.35, 1.1, 0.5],
            x_length=6.2,
            y_length=1.25,
            tips=False,
            axis_config={"include_numbers": False},
        ).move_to(np.array([0, -2.65, 0]))
        offsets = np.linspace(-4, 4, 500)
        sinc = np.sinc(offsets)
        kernel = _curve(kernel_axes, offsets, sinc, TEAL)
        kernel_label = Text(
            "Ventana rectangular (top-hat) · núcleo sinc",
            font_size=15,
            color=TEAL,
        ).next_to(kernel_axes, np.array([0, -1, 0]), buff=0.05)

        self.play(Write(title), Create(axes), Create(stems), FadeIn(dots), FadeIn(annotations))
        self.play(Write(sample_info), Write(cutoff), Write(gamma))
        self.play(Create(kernel_axes), Create(kernel), FadeIn(kernel_label))
        self.wait(0.7)


class V4_M9_3_ConcordiaStokesBearingDiagnosis(Scene):
    """Display Concordia orbit, corrected cross-spectral Stokes terms and sidebands."""

    def construct(self) -> None:
        title = Text("M9.3 | QFT Y PARÁMETROS DE STOKES", font_size=25, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))
        axes = Axes(
            x_range=[-1.5, 1.5, 1],
            y_range=[-1.5, 1.5, 1],
            x_length=3.3,
            y_length=3.0,
            tips=False,
            axis_config={"include_numbers": False},
        ).move_to(np.array([-3.25, 0.0, 0]))
        phase = np.linspace(0, 2 * np.pi, 700)
        u = np.cos(phase)
        v = 0.72 * np.sin(phase + 0.3)
        orbit = _curve(axes, u, v, BLUE)
        point = Dot(axes.c2p(float(u[0]), float(v[0])), color=YELLOW, radius=0.06)
        orbit_label = MathTex(r"u(t)+iv(t)").scale(0.62).move_to(np.array([-3.25, -1.92, 0]))

        stokes = VGroup(
            MathTex(r"S_0=P_{uu}+P_{vv}").scale(0.58),
            MathTex(r"S_2=2\operatorname{Re}\{P_{uv}\}").scale(0.54),
            MathTex(r"S_3=2\operatorname{Im}\{P_{uv}\}").scale(0.54),
            MathTex(r"\Phi(f)=\frac{\sqrt{S_1^2+S_2^2+S_3^2}}{S_0}").scale(0.52),
        ).arrange(np.array([0, -1, 0]), aligned_edge=np.array([-1, 0, 0]), buff=0.23)
        stokes.move_to(np.array([2.35, 0.75, 0]))
        sideband_low, sideband_high = symmetric_sideband_frequencies(50.0, 3.45)
        s2, s3 = cross_spectral_stokes_terms(0.25 + 0.12j)
        sidebands = MathTex(
            rf"f_0\pm f_b=50\pm3.45\Rightarrow"
            rf"{sideband_low:.2f},\;{sideband_high:.2f}\;\mathrm{{Hz}}"
        ).scale(0.56).move_to(np.array([2.1, -1.35, 0]))
        acquisition = MathTex(
            r"f_s=4\;\mathrm{kHz},\quad T=60\;\mathrm{s},"
            r"\quad\mathrm{accuracy}=94.2\%"
        ).scale(0.52).move_to(np.array([2.1, -2.12, 0]))
        stokes_check = MathTex(rf"S_2={s2:.2f},\quad S_3={s3:.2f}").scale(0.48)
        stokes_check.move_to(np.array([2.1, -2.50, 0]))
        note = Text("AUC retirada: no localizada en la fuente primaria", font_size=13, color=ORANGE)
        note.move_to(np.array([2.1, -2.75, 0]))

        self.play(Write(title), Create(axes), Create(orbit), FadeIn(point), Write(orbit_label))
        self.play(*[Write(item) for item in stokes], run_time=1.4)
        self.play(Write(sidebands), Write(acquisition), Write(stokes_check), FadeIn(note))
        self.wait(0.7)


class V4_M9_4_FBGGeneratorMonitoring(Scene):
    """Show the 60-Hz, 370-MVA generator and one-minute spectral sub-bands."""

    def construct(self) -> None:
        title = Text("M9.4 | MONITORIZACIÓN ÓPTICA FBG · 370 MVA", font_size=24, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))
        generator = VGroup()
        body = Rectangle(width=3.2, height=1.35, color=TEAL, fill_opacity=0.12)
        body.move_to(np.array([-3.0, 0.55, 0]))
        body_label = Text("Estator", font_size=20).move_to(body)
        fiber = Line(
            np.array([-4.4, 0.8, 0]),
            np.array([-1.6, 0.8, 0]),
            color=YELLOW,
            stroke_width=3,
        )
        gratings = VGroup()
        for x in np.linspace(-4.2, -1.8, 8):
            gratings.add(
                Line(
                    np.array([x, 0.65, 0]),
                    np.array([x + 0.12, 0.95, 0]),
                    color=YELLOW,
                    stroke_width=2,
                )
            )
        generator.add(body, body_label, fiber, gratings)
        sensor_label = Text("Fibra con rejillas de Bragg", font_size=15, color=YELLOW)
        sensor_label.next_to(body, np.array([0, -1, 0]), buff=0.12)

        info = VGroup(
            MathTex(r"370\;\mathrm{MVA},\quad f_s=1000\;\mathrm{Hz}"),
            MathTex(
                r"f_{\mathrm{red}}=60\;\mathrm{Hz},"
                r"\quad T_{\mathrm{segmento}}=1\;\mathrm{min}"
            ),
            MathTex(r"2\text{–}500\;\mathrm{Hz}:\;50\;\mathrm{Hz/sub-banda}"),
            MathTex(r"2\text{–}21\;\mathrm{Hz}:\;2\;\mathrm{Hz/sub-banda}"),
        ).arrange(np.array([0, -1, 0]), aligned_edge=np.array([-1, 0, 0]), buff=0.32)
        info.scale(0.62).move_to(np.array([2.0, 0.25, 0]))
        clarification = Text(
            "Ancho de sub-banda ≠ resolución de una ventana de 0.5 s",
            font_size=14,
            color=ORANGE,
        ).move_to(np.array([0, -2.55, 0]))

        self.play(Write(title), FadeIn(generator), FadeIn(sensor_label))
        self.play(*[Write(item) for item in info], run_time=1.3)
        self.play(FadeIn(clarification))
        self.wait(0.7)


class V4_M9_5_PMSMChirpFrequencyIdentification(Scene):
    """Show measured sample timing separately from chirp/filter cutoff."""

    def construct(self) -> None:
        title = Text("M9.5 | IDENTIFICACIÓN FRECUENCIAL PMSM", font_size=25, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))
        axes = Axes(
            x_range=[0, 0.8192, 0.1],
            y_range=[-1.2, 1.2, 1],
            x_length=9.5,
            y_length=2.4,
            tips=False,
            axis_config={"include_numbers": False},
        ).move_to(np.array([0, 0.8, 0]))
        times = np.linspace(0, 0.8192, 1600)
        duration = 0.8192
        f_start, f_stop = 50.0, 500.0
        phase = 2 * np.pi * (
            f_start * times
            + 0.5 * ((f_stop - f_start) / duration) * times**2
        )
        chirp = _curve(axes, times, np.sin(phase), BLUE)
        sampling_frequency = sampling_frequency_from_period(100e-6)
        sample_times = np.arange(0, duration, 1.0 / sampling_frequency)[::128]
        sample_phase = 2 * np.pi * (
            f_start * sample_times
            + 0.5 * ((f_stop - f_start) / duration) * sample_times**2
        )
        markers = VGroup(
            *[
                Dot(
                    axes.c2p(float(t), float(np.sin(angle))),
                    color=YELLOW,
                    radius=0.025,
                )
                for t, angle in zip(sample_times, sample_phase, strict=True)
            ]
        )
        parameters = VGroup(
            MathTex(
                rf"\Delta t=100\;\mu s\Rightarrow"
                rf"f_s={sampling_frequency / 1000:.0f}\;\mathrm{{kHz}}"
            ),
            MathTex(r"f_{\mathrm{chirp}}=50\text{–}500\;\mathrm{Hz}"),
            MathTex(
                r"T_{\mathrm{bloque}}=819.2\;\mathrm{ms},"
                r"\quad f_{\mathrm{PWM}}=10\;\mathrm{kHz}"
            ),
            MathTex(r"f_c=500\;\mathrm{Hz}\quad(\text{filtro digital})"),
        ).arrange(np.array([0, -1, 0]), aligned_edge=np.array([-1, 0, 0]), buff=0.26)
        parameters.scale(0.58).move_to(np.array([0, -1.72, 0]))
        note = Text(
            "500 Hz es el corte del filtro y extremo del chirp; no es fₛ",
            font_size=15,
            color=ORANGE,
        ).move_to(np.array([0, -3.25, 0]))

        self.play(Write(title), Create(axes), Create(chirp), FadeIn(markers), run_time=1.7)
        self.play(*[Write(item) for item in parameters], run_time=1.2)
        self.play(FadeIn(note))
        self.wait(0.7)


class V4_M9_6_WindSpectrumAndRFCavityPoles(Scene):
    """Pair the -5/3 wind spectral slope with the two RF-cavity poles."""

    def construct(self) -> None:
        title = Text("M9.6 | PARQUES EÓLICOS Y CAVIDADES RF", font_size=25, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))
        wind_axes = Axes(
            x_range=[0, 2, 0.5],
            y_range=[-3.2, 0.5, 1],
            x_length=5.2,
            y_length=2.7,
            tips=False,
            axis_config={"include_numbers": False},
        ).move_to(np.array([-3.0, 0.2, 0]))
        frequency = np.linspace(0.12, 1.8, 250)
        spectrum = np.log10(kolmogorov_power_law(frequency)) - 1.5
        wind_curve = _curve(wind_axes, frequency, spectrum, GREEN)
        slope = MathTex(r"\Phi_P(f)\propto f^{-5/3}").scale(0.62)
        slope.move_to(np.array([-3.0, -1.65, 0]))
        wind_label = Text("Espectro de potencia eólica", font_size=16, color=GREEN)
        wind_label.move_to(np.array([-3.0, 1.85, 0]))

        real_axis = Line(
            np.array([0.25, -1.0, 0]),
            np.array([5.45, -1.0, 0]),
            color=WHITE,
            stroke_width=2,
        )
        imag_axis = Line(
            np.array([2.85, -2.4, 0]),
            np.array([2.85, 1.5, 0]),
            color=WHITE,
            stroke_width=2,
        )
        pole_plus = Dot(np.array([3.75, 0.55, 0]), color=ORANGE, radius=0.08)
        pole_minus = Dot(np.array([1.95, 0.55, 0]), color=BLUE, radius=0.08)
        pole_labels = VGroup(
            MathTex(r"r_+").scale(0.58).next_to(pole_plus, np.array([1, 0, 0])),
            MathTex(r"r_-").scale(0.58).next_to(pole_minus, np.array([-1, 0, 0])),
        )
        poles_formula = MathTex(r"Z(u)\propto\frac{1}{(u-r_+)(u-r_-)}")
        poles_formula.scale(0.5).move_to(np.array([3.0, -2.05, 0]))
        rf_note = Text(
            "Ambos polos entran en la suma de residuos",
            font_size=14,
            color=YELLOW,
        ).move_to(np.array([3.0, -2.55, 0]))
        params = MathTex(r"g=10\;\mathrm{cm},\ Q=500,\ R_s=50\;\mathrm{k}\Omega")
        params.scale(0.43).move_to(np.array([3.0, -3.15, 0]))

        self.play(
            Write(title), Create(wind_axes), Create(wind_curve),
            Write(slope), FadeIn(wind_label),
        )
        self.play(
            Create(real_axis), Create(imag_axis), FadeIn(pole_plus),
            FadeIn(pole_minus), FadeIn(pole_labels),
        )
        self.play(Write(poles_formula), FadeIn(rf_note), Write(params))
        self.wait(0.7)
