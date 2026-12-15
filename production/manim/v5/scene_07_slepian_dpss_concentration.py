"""Scene 7 — optimal spectral concentration, Slepian/DPSS and KRD bounds.

The scene consumes numerical data from dft_studio.experiments; mathematical
algorithms are intentionally kept out of Manim's construct/shot methods.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from manim import (
    DOWN,
    RIGHT,
    UP,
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
    ManimColor,
    MathTex,
    Rectangle,
    Scene,
    Text,
    TracedPath,
    VGroup,
    VMobject,
    ValueTracker,
    Write,
    always_redraw,
    linear,
)

from dft_studio.experiments.scene_07_slepian_dpss_concentration import (
    SCENE_DURATION_SECONDS,
    SCENE_FRAME_COUNT,
    SHOT_DURATIONS_SECONDS,
    concentration_counts,
    frequency_response_db,
    krd_bounds,
    krd_sweep,
    load_source_contour,
    multitaper_psd,
    nonconvex_2d_concentration,
    psd_to_db,
    slepian_eigensystem,
    synthetic_multitaper_signal,
)

BACKGROUND = "#0B101B"
GRID = "#26394C"
WHITE_BLUE = "#D9E2EA"
CYAN = "#38BDF8"
AMBER = "#F59E0B"
SLATE = "#475569"
GREEN = "#10B981"
CORAL = "#F43F5E"
MUTED = "#8FA3B8"

SCENE_START_TIME = "20:31"
SCENE_END_TIME = "23:56"
REFERENCE_N = 1000
REFERENCE_W = 1.0 / 8.0
REFERENCE_EPS = 1e-3
SOURCE_CONTOUR = Path("assets/digital-twin/nautilus/nautilus_outer_silhouette_v3.svg")


class Scene07SlepianDPSSConcentration(Scene):
    """A five-shot, 205-second visualization of optimal spectral concentration."""

    def construct(self) -> None:
        self.camera.background_color = BACKGROUND
        self._elapsed = 0.0

        # Numerical models are prepared before animation and are not reimplemented
        # in construct() or the shot methods.
        self.prolate = slepian_eigensystem(REFERENCE_N, REFERENCE_W)
        self.counts = concentration_counts(self.prolate.eigenvalues, REFERENCE_EPS)
        self.reference_bounds = krd_bounds(REFERENCE_N, REFERENCE_W, REFERENCE_EPS)
        self.sweep = krd_sweep(n_points=2048, eps=1e-3, n_widths=18)
        self.synthetic_signal = synthetic_multitaper_signal(512)
        self.multitaper = multitaper_psd(
            self.synthetic_signal,
            nw=4.0,
            k_tapers=7,
            nfft=2048,
            fs=1.0,
        )
        self.domain_2d = nonconvex_2d_concentration(grid_size=18)
        self.contour = load_source_contour(SOURCE_CONTOUR, sample_count=720)
        self.mode_spectra = {
            index: frequency_response_db(self.prolate.eigenvectors[:, index], nfft=4096)
            for index in (0, 250, 300)
        }

        self._shot_e7_1_variational_prolate_matrix()
        self._shot_e7_2_eigenvalue_step()
        self._shot_e7_3_krd_bounds()
        self._shot_e7_4_multitaper_and_2d_domains()
        self._shot_e7_5_arc_close_to_nautilus_contour()

        if abs(self._elapsed - SCENE_DURATION_SECONDS) > 1e-9:
            raise RuntimeError(
                f"Scene timeline is {self._elapsed:.9f}s; "
                f"expected {SCENE_DURATION_SECONDS:.9f}s."
            )
        if int(round(self._elapsed * 60)) != SCENE_FRAME_COUNT:
            raise RuntimeError("Scene frame count does not equal 12,300 at 60 FPS.")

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

    def _finish_shot(self, target_seconds: float) -> None:
        consumed = self._elapsed - self._shot_start
        remaining = target_seconds - consumed
        if remaining < -1e-8:
            raise RuntimeError(
                f"Shot exceeded its allocation by {-remaining:.6f}s "
                f"(target {target_seconds:.3f}s)."
            )
        self._wait_for(max(remaining, 0.0))

    @staticmethod
    def _header(title: str, subtitle: str | None = None) -> VGroup:
        title_mob = Text(title, font_size=31, color=WHITE_BLUE, weight="SEMIBOLD")
        title_mob.to_edge(UP, buff=0.30)
        group = VGroup(title_mob)
        if subtitle:
            subtitle_mob = Text(subtitle, font_size=15, color=MUTED)
            subtitle_mob.next_to(title_mob, DOWN, buff=0.10)
            group.add(subtitle_mob)
        return group

    @staticmethod
    def _plot(
        axes: Axes,
        x_values: np.ndarray,
        y_values: np.ndarray,
        *,
        color: str,
        stroke_width: float = 2.4,
    ) -> VMobject:
        graph = axes.plot_line_graph(
            x_values=np.asarray(x_values, dtype=np.float64).tolist(),
            y_values=np.asarray(y_values, dtype=np.float64).tolist(),
            line_color=color,
            stroke_width=stroke_width,
            add_vertex_dots=False,
        )
        return graph

    def _shot_e7_1_variational_prolate_matrix(self) -> None:
        """E7.1 · unfold the inherited sinc matrix into the prolate operator."""
        self._begin_shot()
        header = self._header(
            "EL OPERADOR PROLATO DE SLEPIAN",
            "Una ventana temporal finita y una banda frecuencial "
            "definen la matriz de concentración.",
        )
        display_indices = np.linspace(0, REFERENCE_N - 1, 34, dtype=int)
        matrix_view = self.prolate.matrix[np.ix_(display_indices, display_indices)]
        matrix_max = float(np.max(np.abs(matrix_view)))
        heatmap = VGroup()
        cell = 3.45 / matrix_view.shape[0]
        left_center = np.array([-3.35, -0.15, 0.0])
        for row in range(matrix_view.shape[0]):
            for column in range(matrix_view.shape[1]):
                magnitude = abs(float(matrix_view[row, column])) / matrix_max
                square = Rectangle(
                    width=cell,
                    height=cell,
                    stroke_color=GRID,
                    stroke_width=0.18,
                    fill_color=ManimColor(SLATE).interpolate(
                        ManimColor(CYAN), min(1.0, magnitude)
                    ),
                    fill_opacity=0.96,
                )
                square.move_to(
                    left_center
                    + np.array([(column - 16.5) * cell, (16.5 - row) * cell, 0.0])
                )
                heatmap.add(square)
        heatmap_label = Text("B[m,n] · núcleo sinc", font_size=19, color=CYAN)
        heatmap_label.move_to([-3.35, 2.02, 0.0])
        support_note = Text(
            "Soporte temporal: n = 0, …, N−1", font_size=16, color=WHITE_BLUE
        ).move_to([-3.35, -2.35, 0.0])

        frequencies, response_db = self.mode_spectra[0]
        spectrum_axes = Axes(
            x_range=[-0.5, 0.5, 0.25],
            y_range=[-90, 0, 30],
            x_length=4.85,
            y_length=3.0,
            tips=False,
            axis_config={"color": GRID, "stroke_width": 1.0},
        ).move_to([2.75, -0.20, 0.0])
        band_a = spectrum_axes.c2p(-REFERENCE_W, -90)
        band_b = spectrum_axes.c2p(REFERENCE_W, 0)
        band_region = Rectangle(
            width=abs(float(band_b[0] - band_a[0])),
            height=abs(float(band_b[1] - band_a[1])),
            stroke_width=0,
            fill_color=AMBER,
            fill_opacity=0.12,
        ).move_to([(band_a[0] + band_b[0]) / 2, (band_a[1] + band_b[1]) / 2, 0])
        spectrum_graph = self._plot(
            spectrum_axes, frequencies[::2], response_db[::2],
            color=CYAN, stroke_width=2.8
        )
        band_edges = VGroup(*[
            DashedLine(
                spectrum_axes.c2p(edge, -90), spectrum_axes.c2p(edge, 0),
                color=AMBER, dash_length=0.07, stroke_width=1.6
            )
            for edge in (-REFERENCE_W, REFERENCE_W)
        ])
        spectrum_label = Text("DTFT del modo principal · dB", font_size=19, color=CYAN)
        spectrum_label.move_to([2.75, 2.02, 0.0])
        band_note = Text(
            "Banda admisible: |f| ≤ W = 1/8", font_size=16, color=AMBER
        ).move_to([2.75, -2.35, 0.0])
        formula = MathTex(
            r"B[m,n]=2W\,\operatorname{sinc}(2W(m-n)),\quad{}"
            r"B\,s_k=\lambda_k s_k,\quad"
            r"\sum_k\lambda_k=\operatorname{tr}(B)=2NW",
            color=WHITE_BLUE,
        ).scale(0.60).to_edge(DOWN, buff=0.28)

        # The matrix appears first to continue the visual state from Scene 06.
        self._play_for(4.5, FadeIn(heatmap), FadeIn(heatmap_label), FadeIn(support_note))
        self._play_for(2.5, FadeIn(header))
        self._play_for(
            9.0, Create(spectrum_axes), FadeIn(band_region),
            Create(spectrum_graph), FadeIn(band_edges)
        )
        self._play_for(
            4.0, FadeIn(spectrum_label), FadeIn(band_note), Write(formula)
        )
        self._play_for(
            1.5,
            FadeOut(VGroup(
                header, heatmap, heatmap_label, support_note, spectrum_axes,
                band_region, spectrum_graph, band_edges, spectrum_label,
                band_note, formula
            )),
        )
        self._finish_shot(SHOT_DURATIONS_SECONDS[0])

    def _shot_e7_2_eigenvalue_step(self) -> None:
        """E7.2 · compare s_0, s_250 and s_300 in time and frequency."""
        self._begin_shot()
        header = self._header(
            "LA ESCALERA DE AUTOVALORES DPSS",
            "Tres modos muestran concentración, transición y fuga espectral.",
        )
        temporal_title = Text("FORMAS TEMPORALES · n", font_size=16, color=WHITE_BLUE)
        temporal_title.move_to([-3.05, 2.36, 0.0])
        spectral_title = Text("DTFT · dB   (banda sombreada)", font_size=16, color=CYAN)
        spectral_title.move_to([2.58, 2.36, 0.0])
        gallery_modes = (0, 250, 300)
        row_centers = (1.45, 0.50, -0.45)
        colors = {0: CYAN, 250: AMBER, 300: SLATE}
        sample_indices = np.arange(0, REFERENCE_N, 4, dtype=np.float64)
        mode_rows = VGroup()

        for mode_index, y_center in zip(gallery_modes, row_centers, strict=True):
            mode_color = colors[mode_index]
            time_axes = Axes(
                x_range=[0, 1000, 500],
                y_range=[-0.075, 0.075, 0.075],
                x_length=3.45,
                y_length=0.48,
                tips=False,
                axis_config={"color": GRID, "stroke_width": 0.7},
            ).move_to([-3.05, y_center, 0.0])
            time_graph = self._plot(
                time_axes, sample_indices, self.prolate.eigenvectors[::4, mode_index],
                color=mode_color, stroke_width=1.8
            )
            frequencies, response_db = self.mode_spectra[mode_index]
            spectral_axes = Axes(
                x_range=[-0.5, 0.5, 0.5],
                y_range=[-90, 0, 45],
                x_length=3.55,
                y_length=0.48,
                tips=False,
                axis_config={"color": GRID, "stroke_width": 0.7},
            ).move_to([2.58, y_center, 0.0])
            band_a = spectral_axes.c2p(-REFERENCE_W, -90)
            band_b = spectral_axes.c2p(REFERENCE_W, 0)
            band_region = Rectangle(
                width=abs(float(band_b[0] - band_a[0])),
                height=abs(float(band_b[1] - band_a[1])),
                stroke_width=0,
                fill_color=AMBER,
                fill_opacity=0.13,
            ).move_to([(band_a[0] + band_b[0]) / 2, (band_a[1] + band_b[1]) / 2, 0])
            band_edges = VGroup(*[
                DashedLine(
                    spectral_axes.c2p(edge, -90), spectral_axes.c2p(edge, 0),
                    color=AMBER, dash_length=0.045, stroke_width=1.0
                )
                for edge in (-REFERENCE_W, REFERENCE_W)
            ])
            spectral_graph = self._plot(
                spectral_axes, frequencies[::4], response_db[::4],
                color=mode_color, stroke_width=1.8
            )
            eigenvalue = float(self.prolate.eigenvalues[mode_index])
            mode_label = MathTex(
                rf"\mathbf{{s}}_{{{mode_index}}}", color=mode_color
            ).scale(0.68).move_to([-5.95, y_center, 0.0])
            lambda_label = Text(
                f"λ = {eigenvalue:.3f}", font_size=15, color=mode_color
            ).move_to([5.70, y_center, 0.0])
            mode_rows.add(
                time_axes, time_graph, spectral_axes, band_region, band_edges,
                spectral_graph, mode_label, lambda_label
            )

        profile_axes = Axes(
            x_range=[0, 400, 100],
            y_range=[0, 1, 0.5],
            x_length=11.50,
            y_length=0.55,
            tips=False,
            axis_config={"color": GRID, "stroke_width": 0.9},
        ).move_to([0.0, -2.00, 0.0])
        values = self.prolate.eigenvalues[:401]
        concentrated = self._plot(
            profile_axes, np.arange(0, 244, dtype=np.float64), values[:244],
            color=CYAN, stroke_width=2.5
        )
        transition = self._plot(
            profile_axes, np.arange(244, 256, dtype=np.float64), values[244:256],
            color=AMBER, stroke_width=3.2
        )
        low = self._plot(
            profile_axes, np.arange(256, 401, dtype=np.float64), values[256:401],
            color=SLATE, stroke_width=2.5
        )
        lower = profile_axes.c2p(243.5, 0)
        upper = profile_axes.c2p(255.5, 1)
        transition_box = Rectangle(
            width=abs(float(upper[0] - lower[0])),
            height=abs(float(upper[1] - lower[1])),
            stroke_color=AMBER, stroke_width=1.0,
            fill_color=AMBER, fill_opacity=0.12
        ).move_to([(lower[0] + upper[0]) / 2, (lower[1] + upper[1]) / 2, 0])
        profile_title = Text(
            "PERFIL COMPLETO DE AUTOVALORES · λₖ",
            font_size=15, color=WHITE_BLUE
        ).move_to([0.0, -1.53, 0.0])
        thresholds = MathTex(
            r"\lambda_k\geq1-\varepsilon\quad|\quad"
            r"\varepsilon<\lambda_k<1-\varepsilon\quad|\quad"
            r"\lambda_k\leq\varepsilon",
            color=AMBER
        ).scale(0.40).move_to([0.0, -2.77, 0.0])
        counts = Text(
            "244 concentrados  ·  12 en transición  ·  744 poco concentrados",
            font_size=16, color=WHITE_BLUE
        ).move_to([0.0, -3.20, 0.0])
        reference = MathTex(
            r"N=1000,\quad W=\frac18,\quad \varepsilon=10^{-3},\quad"
            r"\operatorname{tr}(B)=2NW=250",
            color=MUTED
        ).scale(0.48).move_to([0.0, -3.58, 0.0])

        self._play_for(3.0, FadeIn(header))
        self._play_for(16.0, FadeIn(temporal_title), FadeIn(spectral_title), FadeIn(mode_rows))
        self._play_for(
            9.5, Create(profile_axes), FadeIn(transition_box), FadeIn(profile_title),
            Create(VGroup(concentrated, transition, low))
        )
        self._play_for(5.0, Write(thresholds), FadeIn(counts), Write(reference))
        self._play_for(
            1.5,
            FadeOut(VGroup(
                header, temporal_title, spectral_title, mode_rows, profile_axes,
                concentrated, transition, low, transition_box, profile_title,
                thresholds, counts, reference
            )),
        )
        self._finish_shot(SHOT_DURATIONS_SECONDS[1])

    def _shot_e7_3_krd_bounds(self) -> None:
        """E7.3 · compare legacy bounds with the KRD transition estimates."""
        self._begin_shot()
        header = self._header(
            "LA FRONTERA DE TRANSICIÓN",
            "El operador B − B² aísla los modos intermedios: ε < λₖ < 1 − ε.",
        )
        sweep_axes = Axes(
            x_range=[0, 520, 130],
            y_range=[0, 36, 9],
            x_length=6.5,
            y_length=2.8,
            tips=False,
            axis_config={"color": GRID, "stroke_width": 1.0},
        ).move_to([-3.15, -0.20, 0.0])
        nw_values = self.sweep["time_bandwidth_products"]
        observed = self.sweep["transition_counts"]
        theorem_1 = self.sweep["krd_theorem_1"]
        theorem_2 = self.sweep["krd_theorem_2"]
        sweep_graphs = VGroup(
            self._plot(sweep_axes, nw_values, observed, color=CYAN, stroke_width=2.6),
            self._plot(sweep_axes, nw_values, theorem_1, color=GREEN, stroke_width=2.1),
            self._plot(sweep_axes, nw_values, theorem_2, color=CORAL, stroke_width=2.1),
        )
        sweep_title = Text("Barrido DPSS propio · N = 2048", font_size=19, color=CYAN)
        sweep_title.move_to([-3.15, 1.72, 0.0])
        legend = VGroup(
            Text("real", font_size=15, color=CYAN),
            Text("KRD T1", font_size=15, color=GREEN),
            Text("KRD T2", font_size=15, color=CORAL),
        ).arrange(RIGHT, buff=0.35).move_to([-3.15, -2.13, 0.0])

        bounds = self.reference_bounds
        labels = (
            ("Zhu–Wakin", bounds["zhu_wakin"], SLATE),
            ("Boulsane et al.", bounds["boulsane_et_al"], SLATE),
            ("Slepian rápido", bounds["fast_slepian"], MUTED),
            ("KRD · T1", bounds["krd_theorem_1"], GREEN),
            ("KRD · T2", bounds["krd_theorem_2"], CORAL),
            ("Empírico", self.counts.transition, AMBER),
        )
        bound_rows = VGroup()
        for index, (name, value, color) in enumerate(labels):
            y = 1.20 - index * 0.59
            row = Text(name, font_size=16, color=WHITE_BLUE).move_to([1.65, y, 0.0])
            value_text = Text(str(value), font_size=19, color=color, weight="BOLD")
            value_text.move_to([5.85, y, 0.0])
            width = 2.6 * np.log10(max(value, 1) + 1.0) / np.log10(2001.0)
            bar = Rectangle(
                width=max(0.03, float(width)),
                height=0.16,
                stroke_width=0.0,
                fill_color=color,
                fill_opacity=0.82,
            ).move_to([3.80, y - 0.20, 0.0])
            bound_rows.add(row, bar, value_text)
        bound_title = Text("Cotas para N=1000, W=1/8, ε=10⁻³", font_size=18, color=WHITE_BLUE)
        bound_title.move_to([3.65, 1.72, 0.0])
        log_note = Text("Longitud de barra ∝ log₁₀(cota)", font_size=13, color=MUTED)
        log_note.move_to([3.65, -2.35, 0.0])
        formula = MathTex(
            r"\lambda_k(1-\lambda_k)>\varepsilon(1-\varepsilon)"
            r"\iff \varepsilon<\lambda_k<1-\varepsilon",
            color=AMBER,
        ).scale(0.60).to_edge(DOWN, buff=0.25)

        self._play_for(3.0, FadeIn(header))
        self._play_for(
            14.0,
            Create(sweep_axes),
            FadeIn(sweep_title),
            Create(sweep_graphs),
            FadeIn(legend),
        )
        self._play_for(12.0, FadeIn(bound_title), FadeIn(bound_rows), FadeIn(log_note))
        self._play_for(5.0, Write(formula))
        self._play_for(
            1.5,
            FadeOut(
                VGroup(
                    header,
                    sweep_axes,
                    sweep_title,
                    sweep_graphs,
                    legend,
                    bound_title,
                    bound_rows,
                    log_note,
                    formula,
                )
            ),
        )
        self._finish_shot(SHOT_DURATIONS_SECONDS[2])

    def _shot_e7_4_multitaper_and_2d_domains(self) -> None:
        """E7.4 · form a multitaper PSD and contrast interior/boundary 2-D modes."""
        self._begin_shot()
        header = self._header(
            "DE LA BASE DPSS AL MULTITAPER",
            "Promediar tapers ortogonales reduce la variabilidad del espectro; S1 sintético.",
        )
        time_axes = Axes(
            x_range=[0, 512, 256],
            y_range=[-3, 3, 3],
            x_length=5.35,
            y_length=1.15,
            tips=False,
            axis_config={"color": GRID, "stroke_width": 0.9},
        ).move_to([-3.55, 1.28, 0.0])
        time_x = np.arange(0, self.synthetic_signal.size, 2, dtype=np.float64)
        time_graph = self._plot(
            time_axes,
            time_x,
            self.synthetic_signal[::2],
            color=WHITE_BLUE,
            stroke_width=1.25,
        )
        time_title = Text(
            "Dos tonos + ruido coloreado · señal S1",
            font_size=16,
            color=WHITE_BLUE,
        )
        time_title.move_to([-3.55, 2.16, 0.0])

        frequencies = self.multitaper.frequencies
        shared_peak = float(np.max(self.multitaper.individual_psd))
        mean_db = psd_to_db(self.multitaper.mean_psd, reference_peak=shared_peak)
        individual_db = [
            psd_to_db(row, reference_peak=shared_peak)
            for row in self.multitaper.individual_psd
        ]
        psd_axes = Axes(
            x_range=[0, 0.5, 0.25],
            y_range=[-90, 0, 45],
            x_length=5.35,
            y_length=1.55,
            tips=False,
            axis_config={"color": GRID, "stroke_width": 0.9},
        ).move_to([-3.55, -0.83, 0.0])
        taper_colors = ("#4D7CFE", "#7C6CF2", "#A78BFA", "#D8A6FF", "#5EEAD4", "#60A5FA", "#A3E635")
        taper_graphs = VGroup(
            *[
                self._plot(
                    psd_axes,
                    frequencies[::2],
                    taper_db[::2],
                    color=taper_colors[index],
                    stroke_width=1.05,
                )
                for index, taper_db in enumerate(individual_db)
            ]
        )
        mean_graph = self._plot(
            psd_axes,
            frequencies[::2],
            mean_db[::2],
            color=AMBER,
            stroke_width=2.8,
        )
        psd_title = Text("Estimaciones por taper y promedio K=7", font_size=16, color=AMBER)
        psd_title.move_to([-3.55, 0.16, 0.0])

        domain_title = Text(
            "Dominio 2D no convexo · cuadrado menos disco",
            font_size=17,
            color=WHITE_BLUE,
        )
        domain_title.move_to([3.15, 2.16, 0.0])
        interior_title = Text("modo concentrado", font_size=15, color=CYAN)
        interior_title.move_to([1.60, 1.63, 0.0])
        boundary_title = Text("modo de transición", font_size=15, color=AMBER)
        boundary_title.move_to([4.75, 1.63, 0.0])
        grid_size = self.domain_2d.spatial_mask.shape[0]
        map_width = 2.55
        map_cell = map_width / grid_size
        position_index = {
            (int(y), int(x)): index
            for index, (y, x) in enumerate(self.domain_2d.positions_yx)
        }
        mode_maps = VGroup()
        for mode_number, color in (
            (0, CYAN),
            (self.domain_2d.transition_mode_index, AMBER),
        ):
            map_group = VGroup()
            vector = self.domain_2d.eigenvectors[:, mode_number]
            max_amplitude = max(float(np.max(np.abs(vector))), np.finfo(float).tiny)
            center_x = 1.60 if mode_number == 0 else 4.75
            for y_index in range(grid_size):
                for x_index in range(grid_size):
                    square = Rectangle(
                        width=map_cell,
                        height=map_cell,
                        stroke_color=GRID,
                        stroke_width=0.22,
                        fill_color=BACKGROUND,
                        fill_opacity=1.0,
                    )
                    square.move_to(
                        [
                            center_x + (x_index - (grid_size - 1) / 2) * map_cell,
                            -0.18 + ((grid_size - 1) / 2 - y_index) * map_cell,
                            0.0,
                        ]
                    )
                    position = position_index.get((y_index, x_index))
                    if position is not None:
                        amplitude = abs(float(vector[position])) / max_amplitude
                        square.set_fill(
                            ManimColor(SLATE).interpolate(
                                ManimColor(color), min(1.0, amplitude)
                            ),
                            opacity=0.95,
                        )
                    map_group.add(square)
            mode_maps.add(map_group)

        # The spatial domain is a square with a circular hole. Draw the true
        # disk boundary explicitly; the dark cells alone are not an adequate
        # geometric representation of the excluded set.
        hole_geometry = VGroup()
        for center_x, color in ((1.60, CYAN), (4.75, AMBER)):
            hole_boundary = Circle(
                radius=0.19 * map_width,
                color=color,
                stroke_width=1.7,
            ).move_to([center_x, -0.18, 0.0])
            hole_boundary.set_stroke(opacity=0.98)
            hole_center = Dot(
                [center_x, -0.18, 0.0],
                radius=0.025,
                color=color,
            )
            hole_geometry.add(hole_boundary, hole_center)

        evidence_note = Text(
            "S1: dominio/señal sintéticos; no se ajusta la constante geométrica del teorema 2D.",
            font_size=12,
            color=MUTED,
        ).move_to([3.15, -2.26, 0.0])
        multitaper_formula = MathTex(
            r"\widehat P_{MT}(f)=\frac{1}{K}\sum_{k=0}^{K-1}|X_k(f)|^2",
            color=AMBER,
        ).scale(0.56).move_to([-3.55, -2.16, 0.0])

        self._play_for(3.0, FadeIn(header))
        self._play_for(7.0, Create(time_axes), Create(time_graph), FadeIn(time_title))
        self._play_for(
            9.0,
            Create(psd_axes),
            Create(taper_graphs),
            Create(mean_graph),
            FadeIn(psd_title),
        )
        self._play_for(
            11.0,
            FadeIn(domain_title),
            FadeIn(interior_title),
            FadeIn(boundary_title),
            FadeIn(mode_maps),
            FadeIn(hole_geometry),
        )
        self._play_for(3.0, Write(multitaper_formula), FadeIn(evidence_note))
        self._play_for(
            1.5,
            FadeOut(
                VGroup(
                    header,
                    time_axes,
                    time_graph,
                    time_title,
                    psd_axes,
                    taper_graphs,
                    mean_graph,
                    psd_title,
                    domain_title,
                    interior_title,
                    boundary_title,
                    mode_maps,
                    hole_geometry,
                    evidence_note,
                    multitaper_formula,
                )
            ),
        )
        self._finish_shot(SHOT_DURATIONS_SECONDS[3])

    def _shot_e7_5_arc_close_to_nautilus_contour(self) -> None:
        """E7.5 · reconstruct the source contour with rotating Fourier epicycles."""
        self._begin_shot()
        header = self._header(
            "DE LA CONCENTRACIÓN A LA GEOMETRÍA",
            "La frontera Γ se reconstruye como suma de círculos rotatorios de Fourier.",
        )
        contour_points = np.asarray(
            [
                [
                    (float(point[0]) - 0.5) * 8.3,
                    (0.5 - float(point[1])) * 5.4,
                ]
                for point in self.contour.points
            ],
            dtype=np.float64,
        )
        contour_path = VMobject()
        contour_path.set_points_as_corners(
            [np.array([point[0], point[1], 0.0]) for point in contour_points]
            + [np.array([contour_points[0, 0], contour_points[0, 1], 0.0])]
        )
        contour_path.set_stroke(color=SLATE, width=1.35, opacity=0.62)

        # Fourier coefficients of the ordered, uniformly sampled closed contour.
        # Each coefficient becomes one rotating radius and one visible circle.
        complex_samples = contour_points[:, 0] + 1j * contour_points[:, 1]
        origin = complex(np.mean(complex_samples))
        centered_samples = complex_samples - origin
        all_coefficients = np.fft.fft(centered_samples) / centered_samples.size
        all_frequencies = np.rint(
            np.fft.fftfreq(centered_samples.size, d=1.0 / centered_samples.size)
        ).astype(np.int64)
        candidates = np.flatnonzero(
            (all_frequencies != 0) & (np.abs(all_coefficients) > 1e-6)
        )
        strongest = sorted(
            candidates,
            key=lambda index: float(abs(all_coefficients[index])),
            reverse=True,
        )[:36]
        selected = sorted(
            strongest,
            key=lambda index: (
                abs(int(all_frequencies[index])),
                int(all_frequencies[index]),
            ),
        )
        if len(selected) < 8:
            raise RuntimeError("The source contour did not yield enough Fourier harmonics.")

        frequencies = all_frequencies[selected]
        coefficients = all_coefficients[selected]
        radii = np.abs(coefficients)
        origin_point = np.array([origin.real, origin.imag, 0.0])
        phase = ValueTracker(0.0)

        def epicycle_positions() -> list[np.ndarray]:
            """Return the chained centers and tips at the current Fourier phase."""
            current_phase = phase.get_value()
            positions = [origin_point.copy()]
            for frequency, coefficient in zip(
                frequencies, coefficients, strict=True
            ):
                rotating_term = coefficient * np.exp(
                    2j * np.pi * int(frequency) * current_phase
                )
                displacement = np.array(
                    [rotating_term.real, rotating_term.imag, 0.0]
                )
                positions.append(positions[-1] + displacement)
            return positions

        def epicycle_geometry() -> VGroup:
            """Draw the rotating circles and radius vectors for the current phase."""
            positions = epicycle_positions()
            circles = VGroup()
            vectors = VGroup()
            for index, (center, tip, radius) in enumerate(
                zip(positions[:-1], positions[1:], radii, strict=True)
            ):
                if float(radius) < 0.015:
                    continue
                circle_color = (CYAN, GREEN, AMBER)[index % 3]
                ring = Circle(
                    radius=float(radius),
                    color=circle_color,
                    stroke_width=0.85,
                ).move_to(center)
                ring.set_stroke(opacity=0.48)
                circles.add(ring)
                vector = Line(
                    center,
                    tip,
                    color=AMBER if index == len(radii) - 1 else WHITE_BLUE,
                    stroke_width=1.25,
                )
                vectors.add(vector)
            return VGroup(circles, vectors)

        epicycle_system = always_redraw(epicycle_geometry)
        epicycle_tip = always_redraw(
            lambda: Dot(
                epicycle_positions()[-1],
                radius=0.055,
                color=AMBER,
            )
        )
        epicycle_trace = TracedPath(
            lambda: epicycle_positions()[-1],
            stroke_color=WHITE_BLUE,
            stroke_width=2.4,
            dissipating_time=None,
        )
        epicycle_caption = Text(
            f"{len(selected)} EPICICLOS · DFT DE LA FRONTERA",
            font_size=16,
            color=CYAN,
        ).move_to([-2.15, 2.02, 0.0])

        start_point = np.array(
            [contour_points[0, 0], contour_points[0, 1], 0.0]
        )
        tangent = np.array(
            [float(self.contour.first_tangent[0]), -float(self.contour.first_tangent[1]), 0.0]
        )
        normal = np.array(
            [float(self.contour.first_normal[0]), -float(self.contour.first_normal[1]), 0.0]
        )
        tangent = tangent / np.linalg.norm(tangent)
        normal = normal / np.linalg.norm(normal)
        tangent_arrow = Arrow(
            start_point,
            start_point + 0.75 * tangent,
            buff=0.0,
            color=GREEN,
            stroke_width=3.0,
            max_tip_length_to_length_ratio=0.18,
        )
        normal_arrow = Arrow(
            start_point,
            start_point + 0.75 * normal,
            buff=0.0,
            color=AMBER,
            stroke_width=3.0,
            max_tip_length_to_length_ratio=0.18,
        )
        gamma_label = MathTex(
            r"\Gamma\subset\mathbb{R}^2\cong\mathbb{C}",
            color=WHITE_BLUE,
        ).scale(0.74).move_to([4.55, 1.58, 0.0])
        source_label = Text(
            f"{len(selected)} círculos rotatorios · DFT",
            font_size=14,
            color=CYAN,
        ).move_to([4.20, 0.88, 0.0])
        fourier_formula = MathTex(
            r"\Gamma(t)\simeq\sum_{k\in\mathcal{K}}c_ke^{2\pi i kt}",
            color=WHITE_BLUE,
        ).scale(0.48).move_to([4.20, 0.28, 0.0])
        frame_label = Text(
            "T: tangente   ·   N: normal",
            font_size=14,
            color=MUTED,
        ).move_to([4.20, -0.48, 0.0])
        projection_note = Text(
            "Proyección 2D; sin inferir volumen interno",
            font_size=12,
            color=MUTED,
        ).move_to([4.20, -0.90, 0.0])
        tangent_label = (
            MathTex(r"\mathbf{T}", color=GREEN)
            .scale(0.7)
            .next_to(tangent_arrow, UP, buff=0.08)
        )
        normal_label = (
            MathTex(r"\mathbf{N}", color=AMBER)
            .scale(0.7)
            .next_to(normal_arrow, RIGHT, buff=0.08)
        )
        handoff = Text(
            "SALIDA → SCENE 08 · extracción/validación de máscara y parametrización de Γ",
            font_size=15,
            color=WHITE_BLUE,
        ).to_edge(DOWN, buff=0.28)

        self._play_for(3.0, FadeIn(header))
        self._play_for(
            4.0,
            FadeIn(contour_path),
            FadeIn(epicycle_system),
            FadeIn(epicycle_tip),
            FadeIn(epicycle_caption),
        )
        self.add(epicycle_trace)
        self._play_for(16.0, phase.animate.set_value(1.0), rate_func=linear)
        self._play_for(
            5.0,
            GrowArrow(tangent_arrow),
            GrowArrow(normal_arrow),
        )
        self._play_for(
            5.0,
            Write(gamma_label),
            FadeIn(source_label),
            Write(fourier_formula),
            FadeIn(frame_label),
            FadeIn(projection_note),
            FadeIn(tangent_label),
            FadeIn(normal_label),
        )
        self._play_for(4.0, FadeIn(handoff))
        self._finish_shot(SHOT_DURATIONS_SECONDS[4])
        # The outgoing frame intentionally retains the circles, radius vectors,
        # reconstructed trace, source contour, and Frenet frame for Scene 08.
        self._wait_for(0.0)
