"""Scene 2: spectral leakage, finite windows and the physical limit of zero-padding.

Rendered through .github/workflows/scene-02-manim-render.yml using Manim CE.
Production target: exactly 210 seconds / 12,600 frames at 1920x1080 and 60 fps.

Rendering target: 1920x1080 at 60 fps, exactly 210 seconds / 12,600 frames.
All plotted data are supplied by the numerical experiment module.
"""

from __future__ import annotations

import numpy as np
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    WHITE,
    Arrow,
    Axes,
    Circle,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    GrowArrow,
    Line,
    MathTex,
    Polygon,
    Rectangle,
    ReplacementTransform,
    Scene,
    Text,
    Transform,
    VGroup,
    VMobject,
    ValueTracker,
    Write,
    always_redraw,
    linear,
)

from dft_studio.experiments.scene_02_leakage_windows_zeropadding import (
    SCENE_DURATION_SECONDS,
    SCENE_FRAME_COUNT,
    SCENE_FRAME_RATE,
    SHOT_DURATIONS_SECONDS,
    SOURCE_METRICS,
    compute_coherence_sweep,
    compute_scene1_handoff_spectrum,
    compute_ssvep_zero_padding_demo,
    compute_two_tone_zeropadding,
    compute_window_metrics,
)

BACKGROUND = "#07111D"
GRID = "#26394C"
CYAN = "#45C8DF"
AMBER = "#F4A261"
GREEN = "#63D6A5"
WHITE_SOFT = "#E2E8F0"
MAGENTA = "#D78BFF"
GREY = "#94A3B8"
DB_FLOOR = -70.0
PHASE_PALETTE = (
    "#F45B69", "#F6AE2D", "#F9E784", "#7BC8A4",
    "#36A2AE", "#4C6FFF", "#8B5CF6", "#D66EAE",
)


def _curve(
    axes: Axes,
    x_values: np.ndarray,
    y_values: np.ndarray,
    *,
    color: str = WHITE,
    width: float = 2.6,
    opacity: float = 1.0,
) -> VMobject:
    """Create a curve from numerical arrays without reimplementing the data."""
    x = np.asarray(x_values, dtype=np.float64)
    y = np.asarray(y_values, dtype=np.float64)
    if x.ndim != 1 or y.ndim != 1 or x.size != y.size or x.size < 2:
        raise ValueError("Curve coordinates must be equally sized one-dimensional arrays.")
    points = [axes.c2p(float(xv), float(yv)) for xv, yv in zip(x, y, strict=True)]
    graph = VMobject()
    graph.set_points_smoothly(points)
    graph.set_stroke(color=color, width=width, opacity=opacity)
    return graph


def _sample_stems(
    axes: Axes,
    frequencies: np.ndarray,
    magnitude_db: np.ndarray,
    *,
    color: str,
    radius: float = 0.025,
) -> VGroup:
    """Draw actual DFT samples as pickets over a decibel axis."""
    stems = VGroup()
    stride = max(1, len(frequencies) // 96)
    for frequency, value_db in zip(
        frequencies[::stride],
        magnitude_db[::stride],
        strict=True,
    ):
        value = float(np.clip(value_db, DB_FLOOR, 0.0))
        base = axes.c2p(float(frequency), DB_FLOOR)
        tip = axes.c2p(float(frequency), value)
        stems.add(
            Line(base, tip, color=color, stroke_width=1.35, stroke_opacity=0.72),
            Dot(tip, radius=radius, color=color),
        )
    return stems


def _spectrum_bars(
    axes: Axes,
    magnitude_db: np.ndarray,
    *,
    floor_db: float,
) -> VGroup:
    """Reproduce Scene 1's coloured, finite-height DFT bin bars."""
    bars = VGroup()
    for index, value in enumerate(np.asarray(magnitude_db, dtype=np.float64)):
        level = float(np.clip(value, floor_db, 0.0))
        centre = float(index) + 0.5
        colour = PHASE_PALETTE[index % len(PHASE_PALETTE)]
        bars.add(
            Polygon(
                axes.c2p(centre - 0.105, floor_db),
                axes.c2p(centre + 0.105, floor_db),
                axes.c2p(centre + 0.105, level),
                axes.c2p(centre - 0.105, level),
                color=colour,
                stroke_width=0.55,
                fill_color=colour,
                fill_opacity=0.9,
            )
        )
    return bars


def _phase_path(
    axes: Axes,
    fractional_bin: float,
    n_points: int,
    bin_index: int,
) -> tuple[VMobject, Arrow, np.ndarray]:
    index = np.arange(n_points, dtype=np.float64)
    phasors = np.exp(2j * np.pi * (fractional_bin - bin_index) * index / n_points)
    cumulative = np.concatenate(([0.0j], np.cumsum(phasors)))
    points = [axes.c2p(float(value.real), float(value.imag)) for value in cumulative]
    path = VMobject().set_points_as_corners(points)
    path.set_stroke(AMBER, width=2.5)
    resultant = Arrow(
        axes.c2p(0.0, 0.0),
        axes.c2p(float(cumulative[-1].real), float(cumulative[-1].imag)),
        buff=0.0,
        color=CYAN,
        stroke_width=3.5,
        max_tip_length_to_length_ratio=0.14,
    )
    return path, resultant, cumulative


def _heatmap(
    values: np.ndarray,
    *,
    x_start: float,
    y_start: float,
    cell_width: float,
    cell_height: float,
    low: float,
    high: float,
) -> VGroup:
    """Compact, normalized heatmap whose cells are computed from synthetic PSD."""
    array = np.asarray(values, dtype=np.float64)
    if array.ndim != 2:
        raise ValueError("Heatmap values must be a matrix.")
    result = VGroup()
    for row in range(array.shape[0]):
        for column in range(array.shape[1]):
            normalized = float(np.clip((array[row, column] - low) / (high - low), 0.0, 1.0))
            # Colour interpolation is deterministic and uses the production palette.
            if normalized < 0.5:
                colour = GREEN if normalized < 0.25 else CYAN
            else:
                colour = AMBER if normalized > 0.8 else WHITE_SOFT
            opacity = 0.18 + 0.78 * normalized
            cell = Rectangle(
                width=cell_width,
                height=cell_height,
                stroke_color=GRID,
                stroke_width=0.3,
                fill_color=colour,
                fill_opacity=opacity,
            )
            cell.move_to(
                np.array(
                    [
                        x_start + (column + 0.5) * cell_width,
                        y_start - (row + 0.5) * cell_height,
                        0.0,
                    ]
                )
            )
            result.add(cell)
    return result


class Scene02LeakageWindowsZeroPadding(Scene):
    """Cinematic six-shot treatment of finite observation and spectral leakage."""

    def construct(self) -> None:
        self.camera.background_color = BACKGROUND
        self._elapsed = 0.0
        self._shot_start = 0.0
        self._coherence = compute_coherence_sweep(
            n_points=64, sample_rate_hz=64.0, sweep_steps=601
        )
        self._windows = compute_window_metrics(n_points=64)
        self._two_tone = compute_two_tone_zeropadding(
            n_points=64,
            zp_factors=(1, 2, 4, 16),
        )
        self._ssvep = compute_ssvep_zero_padding_demo()

        self._shot_e2_1_coherence_break()
        self._shot_e2_2_rectangular_sinc_pickets()
        self._shot_e2_3_rectangular_vs_hann()
        self._shot_e2_4_zero_padding_limit()
        self._shot_e2_5_ssvep_case()
        self._shot_e2_6_summary_to_circular()

        if abs(self._elapsed - SCENE_DURATION_SECONDS) > 1e-9:
            raise RuntimeError(
                f"Scene timeline is {self._elapsed:.6f}s; "
                f"expected {SCENE_DURATION_SECONDS}s."
            )
        if int(round(self._elapsed * SCENE_FRAME_RATE)) != SCENE_FRAME_COUNT:
            raise RuntimeError("Scene 2 does not end on frame 12,600.")

    def _begin_shot(self) -> None:
        self._shot_start = self._elapsed

    def _play_for(self, seconds: float, *animations, **kwargs) -> None:
        if seconds <= 0:
            raise ValueError("Animation duration must be positive.")
        self.play(*animations, run_time=seconds, **kwargs)
        self._elapsed += seconds

    def _wait_for(self, seconds: float) -> None:
        if seconds > 0:
            self.wait(seconds)
            self._elapsed += seconds

    def _clear_for_transition(self, seconds: float = 1.0) -> None:
        """Clear the previous shot while charging the transition to its shot budget."""
        if seconds <= 0.0:
            raise ValueError("Transition duration must be positive.")
        if self.mobjects:
            self.play(FadeOut(*self.mobjects), run_time=seconds)
        else:
            self.wait(seconds)
        self._elapsed += seconds

    def _finish_shot(self, target_seconds: float) -> None:
        consumed = self._elapsed - self._shot_start
        remaining = target_seconds - consumed
        if remaining < -1e-8:
            raise RuntimeError(f"Shot exceeded its allocation by {-remaining:.6f}s.")
        self._wait_for(max(0.0, remaining))

    @staticmethod
    def _dft_db(spectrum: np.ndarray, n_points: int) -> np.ndarray:
        return 20.0 * np.log10(
            np.maximum(np.abs(spectrum) / n_points, 10.0 ** (DB_FLOOR / 20.0))
        )

    def _shot_e2_1_coherence_break(self) -> None:
        self._begin_shot()

        # The first displayed spectrum is exactly Scene 1's handoff:
        # N=32, alpha=2.5, dB floor -36.0, same palette and same axes.
        handoff = compute_scene1_handoff_spectrum()
        inherited_axes = Axes(
            x_range=[0, 32, 4],
            y_range=[-36, 0, 12],
            x_length=9.4,
            y_length=4.0,
            tips=False,
            axis_config={"color": GRID, "stroke_width": 1.1},
        ).move_to(DOWN * 0.25)
        inherited_bars = _spectrum_bars(
            inherited_axes,
            handoff["magnitude_db"],
            floor_db=-36.0,
        )
        inherited_formula = MathTex(
            r"20\log_{10}\left(\frac{|X_{\alpha}[k]|}{32}\right)",
            color=WHITE,
        ).scale(0.85).to_edge(UP, buff=0.28)
        inherited_label = MathTex(
            r"N=32,\quad\alpha=2.50",
            color=AMBER,
        ).scale(0.72).move_to(UP * 2.45)

        self._play_for(
            3.0,
            Create(inherited_axes),
            FadeIn(inherited_bars),
            Write(inherited_formula),
            FadeIn(inherited_label),
        )

        # Expand the dB dynamic range and morph into the N=64 experiment from
        # the written specification. The offset remains half a bin.
        phasor_axes = Axes(
            x_range=[0, 70, 10],
            y_range=[-8, 45, 10],
            x_length=4.55,
            y_length=3.5,
            tips=False,
            axis_config={"color": GREY, "stroke_width": 1.0},
        ).move_to(LEFT * 3.55 + DOWN * 0.45)
        spectrum_axes = Axes(
            x_range=[0, 64, 8],
            y_range=[DB_FLOOR, 0, 10],
            x_length=6.1,
            y_length=3.5,
            tips=False,
            axis_config={"color": GREY, "stroke_width": 1.0},
        ).move_to(RIGHT * 3.0 + DOWN * 0.45)

        coherent_path, coherent_resultant, _ = _phase_path(
            phasor_axes, 10.0, 64, 10
        )
        off_path, off_resultant, _ = _phase_path(
            phasor_axes, 10.5, 64, 10
        )
        coherent_db = self._dft_db(self._coherence["coherent_spectrum"], 64)
        bins = np.arange(64, dtype=np.float64)
        coherent_bars = _sample_stems(
            spectrum_axes, bins, coherent_db, color=GREEN, radius=0.028
        )
        sweep_index = ValueTracker(0.0)

        def current_sweep_bars() -> VGroup:
            index = int(np.clip(round(sweep_index.get_value()), 0, 600))
            return _sample_stems(
                spectrum_axes,
                bins,
                self._coherence["sweep_db"][index],
                color=AMBER,
                radius=0.028,
            )

        dynamic_sweep_bars = always_redraw(current_sweep_bars)
        phasor_title = MathTex(
            r"\sum_{n=0}^{63}e^{i2\pi(\alpha-k)n/64}",
            color=WHITE,
        ).scale(0.58).next_to(phasor_axes, UP, buff=0.10)
        spectrum_title = MathTex(
            r"20\log_{10}\left(|X[k]|/64\right)\;\mathrm{dB}",
            color=WHITE,
        ).scale(0.58).next_to(spectrum_axes, UP, buff=0.10)
        coherent_state = Text(
            "coherente · 10.0 Hz",
            color=GREEN,
            font_size=21,
        ).move_to(LEFT * 3.45 + DOWN * 2.55)
        off_state = Text(
            "no coherente · 10.5 Hz",
            color=AMBER,
            font_size=21,
        ).move_to(LEFT * 3.45 + DOWN * 2.55)

        self._play_for(
            4.0,
            FadeOut(inherited_bars),
            FadeOut(inherited_label),
            ReplacementTransform(inherited_axes, spectrum_axes),
            ReplacementTransform(
                inherited_formula,
                MathTex(
                    r"\alpha:10.0\longrightarrow10.5\;\mathrm{Hz}",
                    color=WHITE,
                ).scale(0.72).to_edge(UP, buff=0.28),
            ),
            Create(phasor_axes),
            Write(phasor_title),
            Write(spectrum_title),
        )
        self._play_for(
            7.0,
            Create(coherent_path),
            GrowArrow(coherent_resultant),
            FadeIn(coherent_bars),
            FadeIn(coherent_state),
        )
        self._play_for(
            10.0,
            Transform(coherent_path, off_path),
            Transform(coherent_resultant, off_resultant),
            FadeOut(coherent_bars),
            FadeIn(dynamic_sweep_bars),
            sweep_index.animate.set_value(600),
            ReplacementTransform(coherent_state, off_state),
            rate_func=linear,
        )
        self._play_for(
            3.0,
            Write(
                MathTex(
                    r"\Delta_k\not\equiv0\pmod{2\pi}"
                    r"\quad\Rightarrow\quad |X[k]|>0",
                    color=AMBER,
                ).scale(0.66).to_edge(DOWN, buff=0.24)
            ),
        )
        self._finish_shot(SHOT_DURATIONS_SECONDS[0])
        self._scene2_opening_spectrum = VGroup(
            spectrum_axes,
            dynamic_sweep_bars,
            spectrum_title,
            off_state,
        )

    def _shot_e2_2_rectangular_sinc_pickets(self) -> None:
        self._begin_shot()
        self._clear_for_transition(1.0)

        formula = MathTex(
            r"x_w(t)=x(t)\operatorname{rect}\left(\frac{t}{T}\right)",
            r"\quad\Longleftrightarrow\quad",
            r"X_w(\omega)=\frac{1}{2\pi}(X*W_T)(\omega)",
            color=WHITE,
        ).scale(0.68).to_edge(UP, buff=0.22)

        time_axes = Axes(
            x_range=[0, 1, 0.2],
            y_range=[-1.4, 1.4, 1],
            x_length=10.9,
            y_length=1.35,
            tips=False,
            axis_config={"color": GREY, "stroke_width": 1.0},
        ).move_to(UP * 1.62)
        t = np.linspace(0, 1, 320)
        signal = np.cos(2 * np.pi * 5.25 * t)
        time_curve = _curve(time_axes, t, signal, color=AMBER, width=2.5)
        left_edge = DashedLine(
            time_axes.c2p(0, -1.3), time_axes.c2p(0, 1.3), color=CYAN
        )
        right_edge = DashedLine(
            time_axes.c2p(1, -1.3), time_axes.c2p(1, 1.3), color=CYAN
        )
        window_caption = MathTex(
            r"w_T(t)=\operatorname{rect}(t/T)",
            color=CYAN,
        ).scale(0.58).next_to(time_axes, LEFT, buff=0.12)

        spectral_axes = Axes(
            x_range=[-5, 5, 1],
            y_range=[DB_FLOOR, 0, 10],
            x_length=10.9,
            y_length=2.45,
            tips=False,
            axis_config={"color": GREY, "stroke_width": 1.0},
        ).move_to(DOWN * 0.82)
        offset = np.linspace(-5.0, 5.0, 4001)
        sinc_mag = np.abs(np.sinc(offset))
        sinc_db = 20.0 * np.log10(np.maximum(sinc_mag, 10 ** (DB_FLOOR / 20)))
        sinc_curve = _curve(
            spectral_axes, offset, sinc_db, color=WHITE_SOFT, width=3.0, opacity=0.75
        )
        # Pickets sample the shifted finite-window spectrum; their values are
        # evaluated directly from the same normalized sinc envelope.
        bins = np.arange(-5, 6, dtype=np.float64)
        picket_values = np.abs(np.sinc(bins - 0.25))
        picket_db = 20.0 * np.log10(
            np.maximum(picket_values, 10 ** (DB_FLOOR / 20))
        )
        pickets = _sample_stems(
            spectral_axes, bins, picket_db, color=AMBER, radius=0.045
        )
        picket_caption = MathTex(
            r"\text{pickets: }X[k]\quad\text{sobre}\quad|W_T(\omega-\omega_0)|",
            color=AMBER,
        ).scale(0.62).next_to(spectral_axes, DOWN, buff=0.08)

        self._play_for(
            5.0,
            Write(formula),
            Create(time_axes),
            Create(left_edge),
            Create(right_edge),
            FadeIn(window_caption),
        )
        self._play_for(9.0, Create(time_curve))
        self._play_for(
            14.0,
            Create(spectral_axes),
            Create(sinc_curve),
            FadeIn(pickets),
            Write(picket_caption),
        )
        self._play_for(
            7.0,
            Write(
                MathTex(
                    r"W_T(\omega)=T e^{-i\omega T/2}"
                    r"\operatorname{sinc}\left(\frac{\omega T}{2\pi}\right)",
                    color=WHITE,
                ).scale(0.64).to_edge(DOWN, buff=0.32)
            ),
        )
        self._finish_shot(SHOT_DURATIONS_SECONDS[1])

    def _shot_e2_3_rectangular_vs_hann(self) -> None:
        self._begin_shot()
        self._clear_for_transition(1.0)
        metrics = self._windows["windows"]
        rect = metrics["Rectangular"]
        hann = metrics["Hann"]

        axes = Axes(
            x_range=[-12, 12, 2],
            y_range=[DB_FLOOR, 0, 10],
            x_length=8.0,
            y_length=3.5,
            tips=False,
            axis_config={"color": GREY, "stroke_width": 1.0},
        ).move_to(LEFT * 2.05 + DOWN * 0.25)
        hann_x = np.concatenate((-hann["frequency_bins"][:0:-1], hann["frequency_bins"]))
        hann_y = np.concatenate((hann["magnitude_db"][:0:-1], hann["magnitude_db"]))
        plot_x = np.linspace(-12, 12, 1500)
        rect_x = np.concatenate((-rect["frequency_bins"][:0:-1], rect["frequency_bins"]))
        rect_y = np.concatenate((rect["magnitude_db"][:0:-1], rect["magnitude_db"]))
        rect_curve = _curve(
            axes, plot_x, np.interp(plot_x, rect_x, rect_y), color=AMBER, width=2.8
        )
        hann_curve = _curve(
            axes, plot_x, np.interp(plot_x, hann_x, hann_y), color=CYAN, width=2.8
        )
        title = MathTex(
            r"W_{\mathrm{Rect}}(\omega)\quad\longrightarrow\quad W_{\mathrm{Hann}}(\omega)",
            color=WHITE,
        ).scale(0.68).to_edge(UP, buff=0.22)

        # Window shape inset at top right.
        window_axes = Axes(
            x_range=[0, 63, 16],
            y_range=[0, 1.1, 0.5],
            x_length=3.7,
            y_length=1.45,
            tips=False,
            axis_config={"color": GREY, "stroke_width": 0.8},
        ).move_to(RIGHT * 4.15 + UP * 1.25)
        window_index = np.arange(64, dtype=np.float64)
        rect_window = _curve(
            window_axes, window_index, rect["window"], color=AMBER, width=2.2
        )
        hann_window = _curve(
            window_axes, window_index, hann["window"], color=CYAN, width=2.2
        )

        metric_table = (
            r"\begin{array}{c|c|c}"
            r"&\mathrm{Rect}&\mathrm{Hann}\\\hline"
            rf"\mathrm{{SLL}}&{rect['first_sidelobe_db']:.1f}\,\mathrm{{dB}}"
            rf"&{hann['first_sidelobe_db']:.1f}\,\mathrm{{dB}}\\"
            rf"\mathrm{{Null\ width}}&{rect['null_to_null_width_bins']:.2f}"
            rf"&{hann['null_to_null_width_bins']:.2f}\ \mathrm{{bins}}\\"
            rf"\mathrm{{ENBW}}&{rect['enbw_bins']:.2f}"
            rf"&{hann['enbw_bins']:.2f}\ \mathrm{{bins}}"
            r"\end{array}"
        )
        metric_rows = VGroup(
            MathTex(metric_table, color=WHITE)
            .scale(0.54).move_to(RIGHT * 4.1 + DOWN * 0.85)
        )
        finite_note = MathTex(
            rf"\mathrm{{Hann}}(N=64)\ \mathrm{{sym}}:"
            rf"\ \mathrm{{ENBW}}={hann['enbw_bins']:.4f},"
            r"\quad\mathrm{Hann}_{\mathrm{per}}\to1.50\ \mathrm{bins}",
            color=CYAN,
        ).scale(0.47).next_to(metric_rows, DOWN, buff=0.12)
        axis_caption = MathTex(
            r"20\log_{10}\left(|W(\omega)|/|W(0)|\right)\ \mathrm{dB}",
            color=WHITE,
        ).scale(0.56).next_to(axes, DOWN, buff=0.10)

        self._play_for(
            4.0,
            Write(title),
            Create(axes),
            Create(window_axes),
            Create(rect_window),
        )
        self._play_for(10.0, Create(rect_curve), FadeIn(metric_rows), Write(axis_caption))
        self._play_for(
            12.0,
            ReplacementTransform(rect_curve, hann_curve),
            ReplacementTransform(rect_window, hann_window),
            Write(finite_note),
        )
        self._play_for(
            3.0,
            FadeIn(
                MathTex(
                    r"\text{lóbulo lateral}\downarrow"
                    r"\quad\Longleftrightarrow\quad"
                    r"\text{lóbulo principal}\uparrow",
                    color=CYAN,
                ).scale(0.62).to_edge(DOWN, buff=0.15)
            ),
        )
        self._finish_shot(SHOT_DURATIONS_SECONDS[2])

    def _shot_e2_4_zero_padding_limit(self) -> None:
        self._begin_shot()
        self._clear_for_transition(1.0)
        data = self._two_tone
        freq = data["dense_frequency_hz"]
        dtft_db = 20.0 * np.log10(
            np.maximum(
                np.abs(data["dense_dtft"]) / data["sample_count"],
                10 ** (DB_FLOOR / 20),
            )
        )

        formula = MathTex(
            r"X_{\mathrm{zp}}[k]"
            r"=X_{\mathrm{DTFT}}\left(\frac{2\pi k}{M}\right)",
            color=WHITE,
        ).scale(0.74).to_edge(UP, buff=0.22)
        axes = Axes(
            x_range=[9.8, 11.0, 0.2],
            y_range=[-30, 0, 10],
            x_length=7.4,
            y_length=3.75,
            tips=False,
            axis_config={"color": GREY, "stroke_width": 1.0},
        ).move_to(RIGHT * 2.2 + DOWN * 0.32)
        dense_curve = _curve(
            axes, freq, np.clip(dtft_db, -30.0, 0.0),
            color=WHITE_SOFT, width=3.1, opacity=0.72
        )

        def build_pickets(factor: int, colour: str = AMBER) -> VGroup:
            grid = data["frequencies_by_factor"][factor]
            values = np.abs(data["spectra_by_factor"][factor]) / data["sample_count"]
            db = 20.0 * np.log10(np.maximum(values, 10 ** (DB_FLOOR / 20)))
            markers = VGroup()
            for f_value, y_value in zip(grid, db, strict=True):
                if 9.8 <= f_value <= 11.0:
                    point = axes.c2p(float(f_value), float(np.clip(y_value, -30, 0)))
                    markers.add(
                        Line(
                            axes.c2p(float(f_value), -30),
                            point,
                            color=colour,
                            stroke_width=1.4,
                            stroke_opacity=0.8,
                        ),
                        Dot(point, radius=0.035, color=colour),
                    )
            return markers

        coarse = build_pickets(1)
        medium = build_pickets(4, CYAN)
        dense = build_pickets(16, GREEN)
        left_axes = Axes(
            x_range=[0, 128, 32],
            y_range=[-1.3, 1.3, 1],
            x_length=3.5,
            y_length=2.0,
            tips=False,
            axis_config={"color": GREY, "stroke_width": 0.9},
        ).move_to(LEFT * 4.3 + DOWN * 0.45)
        original_signal = data["signal"]
        time_indices = np.arange(original_signal.size)
        temporal_curve = _curve(
            left_axes,
            time_indices,
            original_signal,
            color=AMBER,
            width=1.8,
        )
        zero_padding_tail = DashedLine(
            left_axes.c2p(64.0, 0.0),
            left_axes.c2p(128.0, 0.0),
            color=CYAN,
            stroke_width=2.0,
        )
        zero_padding_label = MathTex(
            r"M-N=960\quad\text{ceros añadidos}",
            color=CYAN,
        ).scale(0.48).next_to(zero_padding_tail, DOWN, buff=0.08)
        padded_caption = MathTex(
            r"N=64\quad\longrightarrow\quad M=1024",
            color=CYAN,
        ).scale(0.62).next_to(left_axes, UP, buff=0.12)
        invariant_caption = MathTex(
            r"T=1\,\mathrm{s},\quad \Delta f_{\mathrm{physical}}=1\,\mathrm{Hz}",
            color=WHITE,
        ).scale(0.58).next_to(axes, DOWN, buff=0.12)

        self._play_for(
            4.0,
            Write(formula),
            Create(left_axes),
            Create(axes),
            Create(temporal_curve),
            Create(zero_padding_tail),
            Write(zero_padding_label),
            Create(dense_curve),
            Write(invariant_caption),
        )
        self._play_for(8.0, FadeIn(coarse), Write(padded_caption))
        self._play_for(10.0, ReplacementTransform(coarse, medium))
        self._play_for(10.0, ReplacementTransform(medium, dense))
        peak_counts = {
            factor: len(data["local_maxima_hz_by_factor"][factor])
            for factor in (1, 4, 16)
        }
        dtft_error = max(data["max_abs_error_by_factor"].values())
        numeric_note = MathTex(
            rf"n_{{\mathrm{{max}}}}(M=64,256,1024)="
            rf"{peak_counts[1]},{peak_counts[4]},{peak_counts[16]}"
            rf"\quad\varepsilon_{{\mathrm{{DTFT}}}}={dtft_error:.1e}",
            color=GREEN,
        ).scale(0.48).move_to(LEFT * 3.7 + DOWN * 2.85)
        self._play_for(
            4.0,
            Write(
                MathTex(
                    r"\Delta f_{\mathrm{grid}}=\frac{f_s}{M}"
                    r"\quad\neq\quad"
                    r"\Delta f_{\mathrm{physical}}\approx\frac{1}{T}",
                    color=GREEN,
                ).scale(0.61).to_edge(DOWN, buff=0.18)
            ),
            FadeIn(numeric_note),
        )
        self._finish_shot(SHOT_DURATIONS_SECONDS[3])

    def _shot_e2_5_ssvep_case(self) -> None:
        self._begin_shot()
        self._clear_for_transition(1.0)
        demo = self._ssvep
        f_min, f_max = 9.5, 14.0
        original_mask = (demo.original_frequency_hz >= f_min) & (
            demo.original_frequency_hz <= f_max
        )
        padded_mask = (demo.padded_frequency_hz >= f_min) & (
            demo.padded_frequency_hz <= f_max
        )
        original_power = demo.original_power[:, original_mask]
        padded_power = demo.padded_power[:, padded_mask]
        original_relative = original_power / np.maximum(
            np.max(original_power, axis=1, keepdims=True), 1e-12
        )
        padded_relative = padded_power / np.maximum(
            np.max(padded_power, axis=1, keepdims=True), 1e-12
        )
        original_db = 10.0 * np.log10(np.maximum(original_relative, 1e-6))
        padded_db = 10.0 * np.log10(np.maximum(padded_relative, 1e-6))
        common_low = -60.0
        common_high = 0.0
        original_heat = _heatmap(
            original_db,
            x_start=-5.8,
            y_start=1.45,
            cell_width=0.90,
            cell_height=0.25,
            low=common_low,
            high=common_high,
        )
        padded_heat = _heatmap(
            padded_db,
            x_start=-5.8,
            y_start=-1.05,
            cell_width=0.15,
            cell_height=0.25,
            low=common_low,
            high=common_high,
        )
        original_label = MathTex(
            r"N=125:\ \Delta f=2\,\mathrm{Hz}",
            color=AMBER,
        ).scale(0.58).move_to(LEFT * 3.3 + UP * 2.0)
        padded_label = MathTex(
            r"M=1000:\ \Delta f_{\mathrm{grid}}=0.25\,\mathrm{Hz}",
            color=CYAN,
        ).scale(0.58).move_to(LEFT * 3.35 + DOWN * 0.2)
        channel_names = VGroup(
            *[
                Text(name, color=GREY, font_size=11).move_to(
                    np.array([-6.08, 1.45 - (index + 0.5) * 0.25, 0.0])
                )
                for index, name in enumerate(demo.channel_labels)
            ]
        )
        channel_names_padded = VGroup(
            *[
                Text(name, color=GREY, font_size=11).move_to(
                    np.array([-6.08, -1.05 - (index + 0.5) * 0.25, 0.0])
                )
                for index, name in enumerate(demo.channel_labels)
            ]
        )
        tone_marks = VGroup(
            *[
                DashedLine(
                    np.array([-5.6 + (frequency - f_min) * 0.55, 1.58, 0.0]),
                    np.array([-5.6 + (frequency - f_min) * 0.55, -0.98, 0.0]),
                    color=colour,
                    stroke_width=1.6,
                )
                for frequency, colour in zip(
                    (11.6, 11.8, 12.0),
                    (AMBER, CYAN, GREEN),
                    strict=True,
                )
            ]
        )
        metric_panel = VGroup(
            MathTex(
                rf"\mathrm{{SSMVEP}}\quad T={SOURCE_METRICS['window_seconds']:.1f}\,\mathrm{{s}}",
                color=WHITE,
            ).scale(0.63),
            MathTex(
                rf"\mathrm{{ZPFDCNN}}:\ {SOURCE_METRICS['zpf_dcnn_accuracy_percent']:.2f}\%,"
                rf"\quad{SOURCE_METRICS['zpf_dcnn_itr_bits_per_minute']:.2f}\ "
                r"\mathrm{bit/min}",
                color=GREEN,
            ).scale(0.52),
            MathTex(
                rf"\mathrm{{msTRCA}}:\ {SOURCE_METRICS['mstrca_accuracy_percent']:.2f}\%,"
                rf"\quad{SOURCE_METRICS['mstrca_itr_bits_per_minute']:.2f}\ "
                r"\mathrm{bit/min}",
                color=AMBER,
            ).scale(0.52),
            MathTex(
                r"\text{Gao et al. (2022)}",
                color=GREY,
            ).scale(0.48),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.32).move_to(RIGHT * 3.25 + DOWN * 0.05)
        divider = Line(UP * 2.5, DOWN * 2.6, color=GRID, stroke_width=1.3).move_to(
            RIGHT * 0.35
        )
        footnote = MathTex(
            r"\text{S1: señal sintética}\quad|\quad"
            r"\text{interpolación de rejilla}\neq\text{resolución física}",
            color=WHITE_SOFT,
        ).scale(0.49).to_edge(DOWN, buff=0.16)

        self._play_for(
            5.0,
            FadeIn(original_heat),
            FadeIn(channel_names),
            Write(original_label),
        )
        self._play_for(
            7.0,
            FadeIn(padded_heat),
            FadeIn(channel_names_padded),
            Write(padded_label),
            Create(tone_marks),
        )
        self._play_for(
            8.0,
            Create(divider),
            FadeIn(metric_panel),
        )
        self._play_for(8.0, Write(footnote))
        self._finish_shot(SHOT_DURATIONS_SECONDS[4])

    def _shot_e2_6_summary_to_circular(self) -> None:
        self._begin_shot()
        self._clear_for_transition(1.0)
        windows = self._windows["windows"]
        rows = []
        for name, value in windows.items():
            rows.append(
                MathTex(
                    rf"\mathrm{{{name}}}\quad"
                    rf"\mathrm{{ENBW}}={value['enbw_bins']:.2f}\quad"
                    rf"\mathrm{{SLL}}={value['first_sidelobe_db']:.1f}\,\mathrm{{dB}}",
                    color={
                        "Rectangular": AMBER,
                        "Hann": CYAN,
                        "Hamming": GREEN,
                        "Blackman": MAGENTA,
                    }[name],
                ).scale(0.54)
            )
        table = VGroup(*rows).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to(
            LEFT * 3.5 + UP * 0.2
        )
        header = MathTex(
            r"\text{ventana}\quad\longrightarrow\quad\text{respuesta espectral}",
            color=WHITE,
        ).scale(0.65).to_edge(UP, buff=0.25)

        # Two independent N-point spectra are multiplied pointwise.
        k = np.arange(64, dtype=np.float64)
        spectrum_axes = Axes(
            x_range=[0, 64, 16],
            y_range=[0, 1.1, 0.5],
            x_length=5.0,
            y_length=2.25,
            tips=False,
            axis_config={"color": GREY, "stroke_width": 0.9},
        ).move_to(RIGHT * 3.0 + UP * 0.82)
        signal_a = np.zeros(64, dtype=np.float64)
        signal_b = np.zeros(64, dtype=np.float64)
        signal_a[[0, 1, 2, 3]] = (1.0, 0.65, 0.35, 0.15)
        signal_b[[0, 2, 4, 6]] = (1.0, -0.50, 0.25, -0.12)
        spectrum_a = np.abs(np.fft.fft(signal_a))
        spectrum_b = np.abs(np.fft.fft(signal_b))
        spectrum_a /= max(float(np.max(spectrum_a)), 1.0)
        spectrum_b /= max(float(np.max(spectrum_b)), 1.0)
        product = spectrum_a * spectrum_b
        product /= max(float(np.max(product)), np.finfo(np.float64).eps)
        curve_a = _curve(spectrum_axes, k, spectrum_a, color=AMBER, width=2.3)
        curve_b = _curve(spectrum_axes, k, spectrum_b, color=CYAN, width=2.3)
        product_curve = _curve(spectrum_axes, k, product, color=GREEN, width=3.0)
        labels = MathTex(
            r"X_1[k]\quad X_2[k]\quad\longrightarrow\quad X_1[k]X_2[k]",
            color=WHITE,
        ).scale(0.55).next_to(spectrum_axes, UP, buff=0.10)

        # The time axis becomes a modular ring of N=64 cells. Both annuli are
        # left as the outgoing state for Scene 3; no Scene 3 logic is executed.
        ring_center = RIGHT * 3.1 + DOWN * 1.35
        outer_ring = Circle(radius=1.05, color=AMBER, stroke_width=2.0).move_to(ring_center)
        inner_ring = Circle(radius=0.72, color=CYAN, stroke_width=2.0).move_to(ring_center)
        outer_cells = VGroup(
            *[
                Dot(
                    ring_center
                    + np.array(
                        [
                            1.05 * np.cos(2 * np.pi * index / 64),
                            1.05 * np.sin(2 * np.pi * index / 64),
                            0.0,
                        ]
                    ),
                    radius=0.022,
                    color=AMBER,
                )
                for index in range(64)
            ]
        )
        inner_cells = VGroup(
            *[
                Dot(
                    ring_center
                    + np.array(
                        [
                            0.72 * np.cos(2 * np.pi * index / 64),
                            0.72 * np.sin(2 * np.pi * index / 64),
                            0.0,
                        ]
                    ),
                    radius=0.018,
                    color=CYAN,
                )
                for index in range(64)
            ]
        )
        ring_label = MathTex(
            r"\mathbb{Z}_{64}\quad (n\bmod64)",
            color=WHITE,
        ).scale(0.58).next_to(ring_center, DOWN, buff=1.1)
        wrap_arrow = Arrow(
            ring_center + LEFT * 1.25,
            ring_center + LEFT * 0.8 + UP * 0.45,
            color=GREEN,
            buff=0.0,
            stroke_width=2.3,
        )

        self._play_for(3.0, Write(header), FadeIn(table), Create(spectrum_axes))
        self._play_for(5.0, Create(curve_a), Create(curve_b), Write(labels))
        self._play_for(
            5.0,
            ReplacementTransform(VGroup(curve_a, curve_b), product_curve),
        )
        self._play_for(
            5.0,
            FadeOut(spectrum_axes),
            FadeOut(labels),
            FadeOut(product_curve),
            Create(outer_ring),
            Create(inner_ring),
            FadeIn(outer_cells),
            FadeIn(inner_cells),
        )
        self._play_for(
            3.0,
            Write(ring_label),
            GrowArrow(wrap_arrow),
            table.animate.scale(0.72).move_to(LEFT * 3.8 + DOWN * 1.2),
        )
        self._play_for(
            1.0,
            FadeIn(
                MathTex(
                    r"\text{cola temporal}\ \circlearrowleft",
                    color=GREEN,
                ).scale(0.58).to_edge(DOWN, buff=0.12)
            ),
        )
        self._finish_shot(SHOT_DURATIONS_SECONDS[5])

        # Keep the two rings on screen as the Scene 3 incoming visual state.
        self._scene2_exit_rings = VGroup(
            outer_ring,
            inner_ring,
            outer_cells,
            inner_cells,
            ring_label,
        )


if __name__ == "__main__":
    print(
        f"Scene 2: {SCENE_DURATION_SECONDS}s, "
        f"{SCENE_FRAME_COUNT} frames at {SCENE_FRAME_RATE} fps; "
        f"shot durations={SHOT_DURATIONS_SECONDS}"
    )
