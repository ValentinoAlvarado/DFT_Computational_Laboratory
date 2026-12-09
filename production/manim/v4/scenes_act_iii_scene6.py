"""Manim scenes for V4.3 shots M6.1-M6.4: DFT, FFT and spectral leakage."""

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
    Scene,
    Square,
    Text,
    VGroup,
    VMobject,
    Write,
)
from manim.utils.color import interpolate_color
from production.manim.v4.models import (
    dft_matrix,
    dft_operation_counts,
    dft_transform,
    dpss_concentration_matrix,
    dpss_eigenpairs,
    dpss_nominal_degrees_of_freedom,
    overlap_add_convolution,
    overlap_save_convolution,
    rayleigh_resolution,
    stft_complex,
    window_spectrum_db,
)


def _curve(axes: Axes, xs: np.ndarray, ys: np.ndarray, color=BLUE) -> VMobject:
    points = [axes.c2p(float(x), float(y)) for x, y in zip(xs, ys, strict=True)]
    curve = VMobject()
    curve.set_points_as_corners(points)
    curve.set_stroke(color=color, width=2.5)
    return curve


class V4_M6_1_DFTRootsAndHermitianSymmetry(Scene):
    """Sample the unit circle and expose conjugate-bin symmetry for real data."""

    def construct(self) -> None:
        title = Text("M6.1 | DE LA DTFT A LA DFT", font_size=26, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))
        sample_count = 16
        n = np.arange(sample_count)
        signal = np.cos(2 * np.pi * 3 * n / sample_count) + 0.2 * np.cos(
            2 * np.pi * 5 * n / sample_count
        )
        spectrum = dft_transform(signal)
        magnitudes = np.abs(spectrum)

        plane_center = np.array([-3.0, 0.0, 0.0])
        circle = Circle(radius=1.65, color=WHITE, stroke_opacity=0.7).move_to(plane_center)
        root_dots = VGroup()
        root_labels = VGroup()
        for k in range(sample_count):
            angle = -2 * np.pi * k / sample_count
            point = plane_center + 1.65 * np.array([np.cos(angle), np.sin(angle), 0.0])
            root_dots.add(Dot(point, radius=0.055, color=YELLOW if k in (3, 5, 11, 13) else BLUE))
            if k in (0, 3, 5, 8, 11, 13):
                root_label = MathTex(fr"\Omega_{{{k}}}").scale(0.34)
                root_label.move_to(1.95 * (point - plane_center) + plane_center)
                root_labels.add(root_label)
        unit_circle_formula = MathTex(
            r"\Omega_k=\frac{2\pi k}{N},\quad k=0,\ldots,N-1"
        ).scale(0.52).move_to(np.array([-3.0, -2.05, 0]))

        spectrum_axes = Axes(
            x_range=[0, sample_count - 1, 2],
            y_range=[0, 10, 2],
            x_length=5.7,
            y_length=3.1,
            tips=False,
            axis_config={"include_numbers": True, "font_size": 14},
        ).move_to(np.array([3.15, -0.10, 0]))
        stems = VGroup()
        dots = VGroup()
        for k, magnitude in enumerate(magnitudes):
            color = ORANGE if k in (3, 5, 11, 13) else TEAL
            stems.add(
                Line(
                    spectrum_axes.c2p(k, 0),
                    spectrum_axes.c2p(k, float(magnitude)),
                    color=color,
                    stroke_width=4,
                )
            )
            dots.add(Dot(spectrum_axes.c2p(k, float(magnitude)), color=color, radius=0.045))
        spectrum_formula = MathTex(
            r"X[k]=\sum_{n=0}^{N-1}x[n]e^{-i2\pi kn/N}"
        ).scale(0.58).move_to(np.array([3.1, -2.20, 0]))
        symmetry_formula = MathTex(
            r"x[n]\in\mathbb R\Rightarrow X[N-k]=\overline{X[k]},"
            r"\quad k=1,\ldots,N-1"
            r"\quad X[0],X[N/2]\in\mathbb R\ (N\text{ par})"
        ).scale(0.45).move_to(np.array([0, -3.20, 0]))

        self.play(Write(title), Create(circle), run_time=0.9)
        self.play(FadeIn(root_dots), FadeIn(root_labels), Write(unit_circle_formula), run_time=1.0)
        self.play(
            Create(spectrum_axes), Create(stems), FadeIn(dots),
            Write(spectrum_formula), run_time=1.5,
        )
        self.play(Write(symmetry_formula), run_time=0.8)
        self.wait(0.8)


class V4_M6_2_UnitaryFourierMatrix(Scene):
    """Display DFT matrix phases and the unitary normalization."""

    def construct(self) -> None:
        title = Text("M6.2 | MATRIZ FOURIER Y UNITARIEDAD", font_size=25, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))
        size = 8
        matrix = dft_matrix(size)
        grid = VGroup()
        left = -4.3
        top = 1.75
        cell = 0.43
        for row in range(size):
            for column in range(size):
                phase = float(np.angle(matrix[row, column]))
                color_fraction = (phase + np.pi) / (2 * np.pi)
                color = interpolate_color(BLUE, ORANGE, color_fraction)
                square = Square(
                    side_length=cell,
                    stroke_color=WHITE,
                    stroke_width=0.55,
                    fill_color=color,
                    fill_opacity=0.95,
                )
                square.move_to(
                    np.array(
                        [left + (column + 0.5) * cell, top - (row + 0.5) * cell, 0]
                    )
                )
                grid.add(square)
        matrix_label = MathTex(r"W_N=[e^{-i2\pi kn/N}]_{k,n=0}^{N-1}").scale(0.63)
        matrix_label.move_to(np.array([-2.55, -2.05, 0]))
        normalized = MathTex(
            r"U_N=\frac{1}{\sqrt N}W_N,"
            r"\qquad U_N^HU_N=I_N"
        ).scale(0.68).move_to(np.array([2.45, 1.0, 0]))
        parseval = MathTex(
            r"\|U_Nx\|_2^2=\|x\|_2^2,"
            r"\qquad \|W_Nx\|_2^2=N\|x\|_2^2"
        ).scale(0.57).move_to(np.array([2.45, -0.2, 0]))
        note = Text(
            "La normalización por √N conserva la norma euclidiana",
            font_size=17,
            color=YELLOW,
        ).move_to(np.array([2.45, -1.35, 0]))
        root = MathTex(r"W_N=e^{-i2\pi/N}").scale(0.65).move_to(np.array([2.45, -2.3, 0]))
        legend = Text("Fase compleja de cada entrada", font_size=16)
        legend.move_to(np.array([-2.55, -2.75, 0]))

        self.play(Write(title), FadeIn(grid), run_time=1.5)
        self.play(Write(matrix_label), FadeIn(legend), run_time=0.8)
        self.play(Write(normalized), Write(parseval), FadeIn(note), Write(root), run_time=1.4)
        self.wait(0.8)


def _butterfly_panel(
    x_start: float,
    x_end: float,
    y_top: float,
    y_bottom: float,
    group_sizes: list[int],
    color,
) -> VGroup:
    count = 8
    columns = len(group_sizes) + 1
    xs = np.linspace(x_start, x_end, columns)
    ys = np.linspace(y_top, y_bottom, count)
    drawing = VGroup()
    for stage, group_size in enumerate(group_sizes):
        half = group_size // 2
        for start in range(0, count, group_size):
            for offset in range(half):
                upper = start + offset
                lower = upper + half
                p_upper = np.array([xs[stage], ys[upper], 0])
                p_lower = np.array([xs[stage], ys[lower], 0])
                q_upper = np.array([xs[stage + 1], ys[upper], 0])
                q_lower = np.array([xs[stage + 1], ys[lower], 0])
                drawing.add(Line(p_upper, q_upper, color=color, stroke_width=1.7))
                drawing.add(Line(p_lower, q_upper, color=color, stroke_width=1.7))
                drawing.add(Line(p_upper, q_lower, color=color, stroke_width=1.7))
                drawing.add(Line(p_lower, q_lower, color=color, stroke_width=1.7))
    for x in xs:
        for y in ys:
            drawing.add(Dot(np.array([x, y, 0]), radius=0.025, color=WHITE))
    return drawing


class V4_M6_3_CooleyTukeyButterfly(Scene):
    """Compare DIT and DIF butterfly structures and the operation-count reduction."""

    def construct(self) -> None:
        title = Text("M6.3 | FFT DE COOLEY–TUKEY: DIT / DIF", font_size=25, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))
        dit = _butterfly_panel(-5.8, -0.6, 1.65, -1.15, [2, 4, 8], BLUE)
        dif = _butterfly_panel(0.6, 5.8, 1.65, -1.15, [8, 4, 2], ORANGE)
        dit_label = Text("DIT · diezmado en tiempo", font_size=17, color=BLUE)
        dit_label.move_to(np.array([-3.2, 2.15, 0]))
        dif_label = Text("DIF · diezmado en frecuencia", font_size=17, color=ORANGE)
        dif_label.move_to(np.array([3.2, 2.15, 0]))
        recurrence = MathTex(r"T(N)=2T(N/2)+cN\Rightarrow O(N\log_2N)")
        recurrence.scale(0.60).move_to(np.array([0, -2.05, 0]))
        direct, fast = dft_operation_counts(2**20)
        operations = MathTex(
            r"N=2^{20}:\quad N^2\approx1.10\times10^{12},"
            rf"\quad \frac{{N}}{{2}}\log_2N={fast:,}"
        ).scale(0.55).move_to(np.array([0, -2.9, 0]))
        reduction = Text(
            f"Reducción aproximada: {direct / fast:,.0f} veces",
            font_size=18,
            color=YELLOW,
        ).move_to(np.array([0, -3.45, 0]))

        self.play(Write(title), FadeIn(dit), FadeIn(dif), run_time=1.8)
        self.play(FadeIn(dit_label), FadeIn(dif_label), Write(recurrence), run_time=0.9)
        self.play(Write(operations), FadeIn(reduction), run_time=1.0)
        self.wait(0.8)


class V4_M6_4_LeakageWindowsRayleigh(Scene):
    """Compare window sidelobes and show that zero-padding does not beat Rayleigh."""

    def construct(self) -> None:
        title = Text("M6.4 | FUGA ESPECTRAL Y RESOLUCIÓN", font_size=25, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))
        left = Axes(
            x_range=[-0.5, 0.5, 0.25],
            y_range=[-100, 5, 25],
            x_length=5.5,
            y_length=2.7,
            tips=False,
            axis_config={"include_numbers": False},
        ).move_to(np.array([-3.1, -0.1, 0]))
        right = Axes(
            x_range=[11, 13.5, 0.5],
            y_range=[0, 2.1, 0.5],
            x_length=5.5,
            y_length=2.7,
            tips=False,
            axis_config={"include_numbers": False},
        ).move_to(np.array([3.1, -0.1, 0]))
        windows = [
            ("rectangular", BLUE, "Rectangular −13.3 dB"),
            ("hann", ORANGE, "Hann −31.5 dB"),
            ("hamming", GREEN, "Hamming −42.7 dB"),
            ("blackman", PURPLE, "Blackman −58.1 dB"),
        ]
        window_curves = VGroup()
        legend = VGroup()
        for index, (kind, color, label) in enumerate(windows):
            frequencies, levels = window_spectrum_db(kind, sample_count=256, fft_size=8192)
            curve = _curve(left, frequencies, levels, color)
            window_curves.add(curve)
            legend.add(
                Text(label, font_size=13, color=color).move_to(
                    np.array([-3.1, 1.82 - index * 0.26, 0])
                )
            )

        sample_count = 64
        sampling_frequency = 64.0
        indices = np.arange(sample_count)
        first_tone = 12.0
        second_tone = 12.25
        samples = np.cos(2 * np.pi * first_tone * indices / sampling_frequency)
        samples += np.cos(2 * np.pi * second_tone * indices / sampling_frequency)
        spectrum_native = np.abs(np.fft.fft(samples))[: sample_count // 2 + 1]
        spectrum_padded = np.abs(np.fft.fft(samples, n=512))[: 257]
        frequencies_native = np.fft.rfftfreq(sample_count, d=1 / sampling_frequency)
        frequencies_padded = np.fft.rfftfreq(512, d=1 / sampling_frequency)
        visible_native = (frequencies_native >= 9) & (frequencies_native <= 16)
        visible_padded = (frequencies_padded >= 9) & (frequencies_padded <= 16)
        native_curve = _curve(
            right,
            frequencies_native[visible_native],
            spectrum_native[visible_native] / max(spectrum_native.max(), spectrum_padded.max()),
            WHITE,
        )
        padded_curve = _curve(
            right,
            frequencies_padded[visible_padded],
            spectrum_padded[visible_padded] / max(spectrum_native.max(), spectrum_padded.max()),
            YELLOW,
        )
        rayleigh = rayleigh_resolution(sampling_frequency, sample_count)
        rayleigh_line = DashedLine(
            right.c2p(first_tone, 0),
            right.c2p(first_tone, 1.85),
            color=TEAL,
            dash_length=0.08,
        )
        separation_note = MathTex(
            rf"\Delta f={second_tone-first_tone:.2f}\,\mathrm{{Hz}}"
            rf"<\Delta f_R={rayleigh:.2f}\,\mathrm{{Hz}}"
        ).scale(0.52).move_to(np.array([3.1, -2.1, 0]))
        zero_padding_note = Text(
            "64 puntos: DFT nativa    |    512 puntos: zero-padding",
            font_size=14,
        ).move_to(np.array([3.1, -2.62, 0]))
        windows_note = MathTex(
            r"\text{Zero-padding interpola la DTFT; no añade resolución física}"
        ).scale(0.52).move_to(np.array([0, -3.38, 0]))

        self.play(Write(title), Create(left), Create(right), run_time=1.3)
        self.play(
            *[Create(curve) for curve in window_curves],
            *[FadeIn(item) for item in legend],
            run_time=1.8,
        )
        self.play(Create(native_curve), Create(padded_curve), Create(rayleigh_line), run_time=1.5)
        self.play(
            Write(separation_note), FadeIn(zero_padding_note),
            Write(windows_note), run_time=1.0,
        )
        self.wait(0.8)



class V4_M6_6_DpssMultitaper(Scene):
    """Show the prolate concentration matrix, eigenvalue transition and bandwidth trade-off."""

    def construct(self) -> None:
        title = Text("M6.6 | DPSS Y CONCENTRACIÓN ESPECTRAL", font_size=25, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))

        sample_count = 64
        half_bandwidth = 0.08
        matrix = dpss_concentration_matrix(sample_count, half_bandwidth)
        eigenvalues, _ = dpss_eigenpairs(sample_count, half_bandwidth)
        shannon_number = dpss_nominal_degrees_of_freedom(
            sample_count, half_bandwidth
        )

        grid = VGroup()
        stride = 4
        visible_indices = np.arange(0, sample_count, stride)
        cell_size = 0.17
        left = -5.65
        top = 1.25
        max_abs = float(np.max(np.abs(matrix)))
        for row_index, row in enumerate(visible_indices):
            for column_index, column in enumerate(visible_indices):
                value = float(matrix[row, column])
                fraction = np.clip((value + max_abs) / (2 * max_abs), 0.0, 1.0)
                square = Square(
                    side_length=cell_size,
                    stroke_color=WHITE,
                    stroke_width=0.3,
                    fill_color=interpolate_color(BLUE, ORANGE, float(fraction)),
                    fill_opacity=0.95,
                )
                square.move_to(
                    np.array(
                        [
                            left + (column_index + 0.5) * cell_size,
                            top - (row_index + 0.5) * cell_size,
                            0,
                        ]
                    )
                )
                grid.add(square)

        matrix_title = Text("B[m,n] (submatriz 16×16)", font_size=16)
        matrix_title.move_to(np.array([-4.3, 1.65, 0]))
        matrix_formula = MathTex(
            r"B[m,n]=\frac{\sin(2\pi W(m-n))}{\pi(m-n)},"
            r"\quad B[n,n]=2W"
        ).scale(0.48).move_to(np.array([-3.8, -1.75, 0]))
        eigen_formula = MathTex(
            r"Bv^{(k)}=\lambda_k v^{(k)}"
        ).scale(0.56).move_to(np.array([-3.8, -2.30, 0]))

        axes = Axes(
            x_range=[0, 31, 5],
            y_range=[0, 1.05, 0.25],
            x_length=5.7,
            y_length=2.65,
            tips=False,
            axis_config={"include_numbers": True, "font_size": 13},
        ).move_to(np.array([3.1, 0.0, 0]))
        stems = VGroup()
        points = VGroup()
        for index, value in enumerate(eigenvalues[:32]):
            color = TEAL if index < int(np.floor(shannon_number)) else YELLOW
            stems.add(
                Line(
                    axes.c2p(index, 0),
                    axes.c2p(index, float(value)),
                    color=color,
                    stroke_width=3,
                )
            )
            points.add(
                Dot(
                    axes.c2p(index, float(value)),
                    color=color,
                    radius=0.035,
                )
            )
        threshold_upper = DashedLine(
            axes.c2p(0, 0.99), axes.c2p(31, 0.99), color=GREEN, dash_length=0.08
        )
        threshold_lower = DashedLine(
            axes.c2p(0, 0.01), axes.c2p(31, 0.01), color=ORANGE, dash_length=0.08
        )
        eigen_title = Text("Autovalores λₖ ordenados", font_size=16)
        eigen_title.move_to(np.array([3.1, 1.65, 0]))
        transition_formula = MathTex(
            r"\#\{k:\epsilon<\lambda_k<1-\epsilon\}"
            r"=O(\log(NW)\log(1/\epsilon))"
        ).scale(0.48).move_to(np.array([3.1, -1.78, 0]))
        shannon_note = MathTex(
            rf"N=64,\ W={half_bandwidth:.2f},\quad 2NW={shannon_number:.2f}"
        ).scale(0.52).move_to(np.array([3.1, -2.30, 0]))
        tradeoff = Text(
            "Multitaper: menor varianza y fuga; ancho total 2W=0.16 ciclos/muestra",
            font_size=14,
            color=YELLOW,
        ).move_to(np.array([0, -3.12, 0]))
        resolution = Text(
            "El ancho de banda 2W limita la resolución efectiva: no es una mejora gratuita",
            font_size=14,
            color=WHITE,
        ).move_to(np.array([0, -3.62, 0]))

        self.play(Write(title), FadeIn(matrix_title), FadeIn(eigen_title), run_time=0.8)
        self.play(FadeIn(grid), Create(axes), run_time=1.5)
        self.play(
            Create(stems), FadeIn(points),
            Create(threshold_upper), Create(threshold_lower),
            run_time=1.3,
        )
        self.play(
            Write(matrix_formula), Write(eigen_formula),
            Write(transition_formula), Write(shannon_note),
            FadeIn(tradeoff), FadeIn(resolution),
            run_time=1.4,
        )
        self.wait(0.8)



class V4_M6_5_OLAOLSAndSTFT(Scene):
    """Show linear block convolution and a complex STFT time-frequency map."""

    def construct(self) -> None:
        title = Text("M6.5 | OLA / OLS Y TRANSFORMADA STFT", font_size=25, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))

        ola_heading = Text("Overlap-add (OLA)", font_size=16, color=BLUE)
        ola_heading.move_to(np.array([-3.9, 1.85, 0]))
        ola_rows = VGroup()
        row_starts = [-5.45, -4.30, -3.15]
        for index, start in enumerate(row_starts):
            block = Rectangle(
                width=2.3, height=0.38,
                stroke_color=BLUE,
                fill_color=BLUE,
                fill_opacity=0.28,
            ).move_to(np.array([start + 1.15, 1.20 - index * 0.48, 0]))
            label = Text(f"bloque {index + 1}", font_size=12, color=WHITE)
            label.move_to(block.get_center())
            ola_rows.add(VGroup(block, label))
        overlap_note = Text(
            "Las colas de M−1 muestras se suman en la zona de solape",
            font_size=13,
        ).move_to(np.array([-3.8, -0.50, 0]))

        ols_heading = Text("Overlap-save (OLS)", font_size=16, color=ORANGE)
        ols_heading.move_to(np.array([-3.8, -1.15, 0]))
        discard = Rectangle(
            width=0.85, height=0.45,
            stroke_color=ORANGE,
            fill_color=ORANGE,
            fill_opacity=0.45,
        ).move_to(np.array([-4.8, -1.85, 0]))
        valid = Rectangle(
            width=2.0, height=0.45,
            stroke_color=GREEN,
            fill_color=GREEN,
            fill_opacity=0.30,
        ).move_to(np.array([-3.375, -1.85, 0]))
        discard_label = Text("M−1\nse descarta", font_size=11, color=WHITE)
        discard_label.move_to(discard.get_center())
        valid_label = Text("L muestras válidas", font_size=12, color=WHITE)
        valid_label.move_to(valid.get_center())
        ols_row = VGroup(discard, valid, discard_label, valid_label)
        block_formula = MathTex(
            r"N_{\mathrm{FFT}}\geq L+M-1"
            r"\qquad\text{(convolución lineal)}"
        ).scale(0.48).move_to(np.array([-3.9, -2.55, 0]))
        sample_count = 128
        sample_rate = 128.0
        times = np.arange(sample_count) / sample_rate
        signal = np.sin(2 * np.pi * 8.0 * times) + 0.55 * np.sin(
            2 * np.pi * 20.0 * times
        )
        signal[64:] *= 0.55
        short_kernel = np.array([0.2, -0.1, 0.4, 0.1, -0.05])
        direct = np.convolve(signal, short_kernel)
        ola = overlap_add_convolution(signal, short_kernel, block_length=16)
        ols = overlap_save_convolution(signal, short_kernel, block_length=16)
        ola_error = float(np.max(np.abs(ola - direct)))
        ols_error = float(np.max(np.abs(ols - direct)))
        implementation_note = Text(
            f"Error máximo frente a conv. directa: OLA={ola_error:.1e}, OLS={ols_error:.1e}",
            font_size=12,
            color=YELLOW,
        ).move_to(np.array([-3.9, -3.15, 0]))

        window = np.hanning(32)
        stft = stft_complex(signal, window, hop_length=8, fft_length=64)
        magnitude = np.abs(stft[:, :32])
        maximum = float(magnitude.max())
        heatmap = VGroup()
        cell_width = 0.205
        cell_height = 0.18
        left = 1.0
        top = 1.35
        for frame in range(magnitude.shape[0]):
            for frequency_bin in range(magnitude.shape[1]):
                fraction = float(magnitude[frame, frequency_bin] / maximum)
                square = Square(
                    side_length=cell_width,
                    stroke_width=0.2,
                    stroke_color=WHITE,
                    fill_color=interpolate_color(BLUE, YELLOW, fraction),
                    fill_opacity=0.95,
                )
                square.move_to(
                    np.array(
                        [
                            left + (frequency_bin + 0.5) * cell_width,
                            top - (frame + 0.5) * cell_height,
                            0,
                        ]
                    )
                )
                heatmap.add(square)
        stft_heading = Text("STFT: magnitud |S[m,k]|", font_size=16, color=YELLOW)
        stft_heading.move_to(np.array([4.25, 1.85, 0]))
        stft_formula = MathTex(
            r"S[m,k]=\sum_n x[n]w[n-mH]e^{-i2\pi kn/N}"
        ).scale(0.46).move_to(np.array([3.85, -1.55, 0]))
        power_note = MathTex(
            r"P[m,k]=|S[m,k]|^2\quad\text{omite la fase}"
        ).scale(0.52).move_to(np.array([3.85, -2.15, 0]))
        phase_note = Text(
            "Los coeficientes STFT completos siguen siendo complejos",
            font_size=13,
            color=YELLOW,
        ).move_to(np.array([3.85, -2.68, 0]))
        time_frequency_axes = Text(
            "frecuencia k ↑     tiempo m →",
            font_size=12,
            color=WHITE,
        ).move_to(np.array([4.15, -3.18, 0]))

        self.play(Write(title), run_time=0.7)
        self.play(
            FadeIn(ola_heading), FadeIn(ola_rows), FadeIn(overlap_note),
            FadeIn(ols_heading), FadeIn(ols_row), Write(block_formula),
            FadeIn(implementation_note),
            run_time=1.5,
        )
        self.play(
            FadeIn(stft_heading), FadeIn(heatmap),
            Write(stft_formula), Write(power_note),
            FadeIn(phase_note), FadeIn(time_frequency_axes),
            run_time=1.8,
        )
        self.wait(0.8)
