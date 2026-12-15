"""Scene 6 — Quaternion Fourier Transform, Stokes sphere and bearing diagnosis.

Render from the repository root with the project's Manim extra enabled:

    uv run manim -qh --fps 60 production/manim/v5/scene_06_qft_stokes_bearings.py \
        Scene06QFTStokesBearings

The numerical routines live in src/dft_studio/experiments/scene_06_qft_stokes_bearings.py.
This scene contains only presentation logic and reads all displayed numerical metrics
from those executable routines or explicitly tagged source metadata.
"""

from __future__ import annotations

import numpy as np
from manim import (
    DEGREES,
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    Arrow,
    Axes,
    Create,
    FadeIn,
    FadeOut,
    GrowArrow,
    Line,
    MathTex,
    ParametricFunction,
    Rectangle,
    Sphere,
    Square,
    Text,
    ThreeDAxes,
    ThreeDScene,
    Transform,
    VGroup,
    Write,
    config,
)

from manim.utils.color.core import ManimColor

from dft_studio.experiments.scene_06_qft_stokes_bearings import (
    SOURCE_REPORTED_METRICS,
    concentration_kernel_matrix,
    concordia_spectral_symmetry_demo,
    synthetic_bearing_diagnostic,
)


# The CLI is still the source of truth for renderer selection and output format;
# these explicit values make the requested master profile unambiguous.
config.pixel_width = 1920
config.pixel_height = 1080
config.frame_rate = 60
config.background_color = "#0B101B"

BACKGROUND = "#0B101B"
IVORY = "#F8FAFC"
CYAN = "#38BDF8"
CORAL = "#F43F5E"
AMBER = "#F59E0B"
VIOLET = "#A78BFA"
GREEN = "#10B981"
MUTED = "#64748B"
SHOT_DURATIONS = (34.0, 38.0, 38.0, 44.0, 51.0)
TOTAL_DURATION = 205.0
TOTAL_FRAMES = 12_300


class Scene06QFTStokesBearings(ThreeDScene):
    """Five continuous shots; total 205.0 seconds / 12,300 frames at 60 FPS."""

    def construct(self) -> None:
        self.camera.background_color = BACKGROUND
        if config.pixel_width != 1920 or config.pixel_height != 1080 or config.frame_rate != 60:
            raise RuntimeError(
                "Render profile mismatch: Scene06 requires 1920x1080 at 60 FPS."
            )
        if sum(SHOT_DURATIONS) != TOTAL_DURATION or int(TOTAL_DURATION * 60) != TOTAL_FRAMES:
            raise RuntimeError("Scene 6 shot durations do not sum to 12,300 frames at 60 FPS.")

        self._fixed_in_frame: list[object] = []
        shots = (
            ("E6.1", self._shot_e6_1_concordia_unbalanced_fft, SHOT_DURATIONS[0]),
            ("E6.2", self._shot_e6_2_quaternion_qft_symmetry_3d, SHOT_DURATIONS[1]),
            ("E6.3", self._shot_e6_3_stokes_poincare_sphere_3d, SHOT_DURATIONS[2]),
            ("E6.4", self._shot_e6_4_bearing_welch_lda_results, SHOT_DURATIONS[3]),
            ("E6.5", self._shot_e6_5_arc2_close_to_slepian, SHOT_DURATIONS[4]),
        )
        scene_start_frame = round(self.time * 60)
        for shot_id, shot_renderer, duration in shots:
            start_frame = round(self.time * 60)
            shot_renderer(duration=duration)
            end_frame = round(self.time * 60)
            expected_frames = int(duration * 60)
            actual_frames = end_frame - start_frame
            if actual_frames != expected_frames:
                raise RuntimeError(
                    f"{shot_id} duration gate failed: {actual_frames} frames; "
                    f"expected {expected_frames}."
                )
        total_frames = round(self.time * 60) - scene_start_frame
        if total_frames != TOTAL_FRAMES:
            raise RuntimeError(
                f"Scene 6 duration gate failed: {total_frames} frames; "
                f"expected {TOTAL_FRAMES}."
            )

    def _add_fixed(self, *mobjects: object) -> None:
        self.add_fixed_in_frame_mobjects(*mobjects)
        self._fixed_in_frame.extend(mobjects)

    def _clear_shot(self, *, phi: float = 68.0, theta: float = -45.0, zoom: float = 0.9) -> None:
        if getattr(self, "_fixed_in_frame", None):
            self.remove_fixed_in_frame_mobjects(*self._fixed_in_frame)
            self._fixed_in_frame.clear()
        self.clear()
        self.set_camera_orientation(phi=phi * DEGREES, theta=theta * DEGREES, zoom=zoom)

    def _header(self, label: str) -> Text:
        header = Text(label, font_size=25, color=IVORY).to_edge(UP, buff=0.32)
        self._add_fixed(header)
        return header

    def _shot_e6_1_concordia_unbalanced_fft(self, duration: float) -> None:
        """Balanced circle -> unbalanced ellipse; expose classical FFT asymmetry."""
        self._clear_shot(phi=72.0, theta=-90.0, zoom=0.94)
        self._header("E6.1  ·  CONCORDIA  /  DESEQUILIBRIO TRIFÁSICO")

        # SC05 hands over the Stokes sphere at the world origin. It is moved into
        # the left Concordia panel during the first geometric transition.
        inherited_sphere = Sphere(radius=0.92, resolution=(10, 20))
        inherited_sphere.set_fill(color=VIOLET, opacity=0.12)
        inherited_sphere.set_stroke(color=VIOLET, opacity=0.24, width=0.6)
        inherited_vector = Arrow(
            start=ORIGIN,
            end=np.array([0.45, 0.50, 0.66]),
            buff=0,
            color=GREEN,
            stroke_width=5,
        )

        spectral_demo = concordia_spectral_symmetry_demo()
        ellipse_points = np.column_stack(
            (spectral_demo["alpha_unbalanced"], spectral_demo["beta_unbalanced"])
        )
        ellipse_points = ellipse_points - np.mean(ellipse_points, axis=0, keepdims=True)
        covariance = np.cov(ellipse_points.T)
        eigenvalues, eigenvectors = np.linalg.eigh(covariance)
        order = np.argsort(eigenvalues)[::-1]
        principal = eigenvectors[:, order]
        semiaxes = np.sqrt(np.maximum(eigenvalues[order], 0.0))
        rotation = principal[:, 0]
        ellipse_angle = float(np.arctan2(rotation[1], rotation[0]))
        ellipse_major = 1.15
        ellipse_minor = ellipse_major * float(semiaxes[1] / semiaxes[0])

        concordia_axes = ThreeDAxes(
            x_range=[-1.6, 1.6, 0.8],
            y_range=[-1.4, 1.4, 0.7],
            z_range=[-0.5, 0.5, 0.5],
            x_length=3.2,
            y_length=2.8,
            z_length=0.8,
        ).shift(LEFT * 2.7 + DOWN * 0.1)
        ring = ParametricFunction(
            lambda t: np.array([-2.7 + 1.05 * np.cos(t), 1.05 * np.sin(t), 0.0]),
            t_range=[0, 2 * np.pi],
            color=CYAN,
            stroke_width=5,
        )
        ellipse = ParametricFunction(
            lambda t: np.array([
                -2.7 + ellipse_major * np.cos(t) * np.cos(ellipse_angle)
                - ellipse_minor * np.sin(t) * np.sin(ellipse_angle),
                ellipse_major * np.cos(t) * np.sin(ellipse_angle)
                + ellipse_minor * np.sin(t) * np.cos(ellipse_angle),
                0.0,
            ]),
            t_range=[0, 2 * np.pi],
            color=CORAL,
            stroke_width=5,
        )
        axes_label = MathTex(r"v_q(t)=i_\alpha(t)+\mathbf{i}\,i_\beta(t)", color=IVORY)
        axes_label.scale(0.72).move_to(np.array([-2.7, -1.75, 0.0]))

        spectrum = VGroup()
        spectral_origin = np.array([0.25, -1.1, 0.0])
        baseline = Line(
            spectral_origin, spectral_origin + RIGHT * 5.0, color=MUTED, stroke_width=1.4
        )
        spectrum.add(baseline)
        fft_magnitude = np.abs(spectral_demo["fft_unbalanced"])
        frequency_grid = spectral_demo["frequency_hz_unshifted"]
        maximum_magnitude = float(np.max(fft_magnitude))
        selected_bins = np.flatnonzero(fft_magnitude > maximum_magnitude * 1e-3)
        for index in selected_bins:
            x = spectral_origin[0] + 5.0 * frequency_grid[index] / spectral_demo["fs_hz"]
            height = 1.45 * float(fft_magnitude[index] / maximum_magnitude)
            color = CYAN if frequency_grid[index] <= spectral_demo["nyquist_hz"] else CORAL
            spectrum.add(Line(
                np.array([x, spectral_origin[1], 0.0]),
                np.array([x, spectral_origin[1] + height, 0.0]),
                color=color,
                stroke_width=6,
            ))
        spectrum.add(Text("50 Hz", font_size=19, color=CYAN).move_to([1.55, -1.43, 0]))
        spectrum.add(Text("150 Hz", font_size=19, color=CORAL).move_to([3.95, -1.43, 0]))
        spectrum.add(Text("f_N = 100 Hz", font_size=19, color=IVORY).move_to([4.1, 1.0, 0]))
        spectrum.add(Text("FFT clásica · S1", font_size=21, color=IVORY).move_to([2.7, 1.55, 0]))

        # The previous scene's terminal frame is already on screen at t=0.
        self.add(inherited_sphere, inherited_vector)
        self.wait(2.0)
        self.play(
            FadeOut(inherited_sphere, shift=LEFT * 2.7),
            FadeOut(inherited_vector, shift=LEFT * 2.7),
            Create(concordia_axes), Create(ring), run_time=4.0,
        )
        self.play(Create(spectrum), Write(axes_label), run_time=4.0)
        self.play(Transform(ring, ellipse), run_time=2.0)
        self.wait(duration - 12.0)

    def _shot_e6_2_quaternion_qft_symmetry_3d(self, duration: float) -> None:
        """Lift the Concordia plane into H and show the orthogonal j-axis QFT."""
        self._clear_shot(phi=67.0, theta=-48.0, zoom=0.88)
        self._header("E6.2  ·  QFT  /  EJE IMAGINARIO ORTOGONAL")
        axes = ThreeDAxes(
            x_range=[-1.5, 1.5, 1.0],
            y_range=[-1.5, 1.5, 1.0],
            z_range=[-1.5, 1.5, 1.0],
            x_length=4.0,
            y_length=4.0,
            z_length=4.0,
        )
        axis_i = Line(ORIGIN, np.array([1.65, 0.0, 0.0]), color=CYAN, stroke_width=6)
        axis_j = Line(ORIGIN, np.array([0.0, 0.0, 1.65]), color=AMBER, stroke_width=6)
        axis_k = Line(ORIGIN, np.array([0.0, 1.65, 0.0]), color=VIOLET, stroke_width=6)
        helix = ParametricFunction(
            lambda t: np.array([0.78 * np.cos(t), 0.78 * np.sin(t), 0.34 * t - 1.05]),
            t_range=[0, 2 * np.pi * 2],
            color=AMBER,
            stroke_width=4,
        )
        equation = MathTex(
            r"V_q^{QFT}(f)=\frac{1}{2}[(A+\mathbf{i}C-\mathbf{j}B-\mathbf{k}D)\Psi(f-f_0)",
            r"+(A+\mathbf{i}C+\mathbf{j}B+\mathbf{k}D)\Psi(f+f_0)]",
            color=IVORY,
        ).scale(0.48).to_edge(DOWN, buff=0.55)
        symmetry = MathTex(
            r"Q[-k]=-\mathbf{i}\,Q[k]\,\mathbf{i}",
            color=GREEN,
        ).scale(0.9).move_to(np.array([0.0, 2.1, 0.0]))
        two_ffts = MathTex(
            r"\operatorname{QFT}_j(u+\mathbf{i}v)\;\longleftarrow\;2\,\operatorname{FFT}",
            color=AMBER,
        ).scale(0.72).to_edge(UP, buff=0.85)
        spectral_demo = concordia_spectral_symmetry_demo()
        frequency = spectral_demo["frequency_hz_unshifted"]
        classic_magnitude = np.abs(spectral_demo["fft_unbalanced"])
        qft_magnitude = np.linalg.norm(spectral_demo["qft_unbalanced"], axis=1)
        classic_magnitude /= max(float(np.max(classic_magnitude)), np.finfo(float).tiny)
        qft_magnitude /= max(float(np.max(qft_magnitude)), np.finfo(float).tiny)
        spectral_axes = Axes(
            x_range=[0, 200, 100],
            y_range=[0, 1.0, 0.5],
            x_length=3.2,
            y_length=1.55,
            tips=False,
            axis_config={"color": MUTED, "stroke_width": 1.1, "include_numbers": False},
        ).move_to([3.85, -1.18, 0])
        classic_curve = spectral_axes.plot(
            lambda f: float(np.interp(f, frequency, classic_magnitude)),
            x_range=[0, 200],
            color=CORAL,
            stroke_width=2.5,
        )
        qft_curve = spectral_axes.plot(
            lambda f: float(np.interp(f, frequency, qft_magnitude)),
            x_range=[0, 200],
            color=CYAN,
            stroke_width=2.5,
        )
        spectral_labels = VGroup(
            Text("FFT", font_size=16, color=CORAL).move_to([2.6, -0.05, 0]),
            Text("QFT", font_size=16, color=CYAN).move_to([3.25, -0.05, 0]),
            Text("0–200 Hz", font_size=15, color=IVORY).move_to([4.15, -2.18, 0]),
            Text("AM 15 Hz · PM 25 Hz · S1", font_size=13, color=AMBER).move_to([3.55, -2.52, 0]),
        )
        spectral_panel = VGroup(spectral_axes, classic_curve, qft_curve, spectral_labels)

        self.play(Create(axes), Create(axis_i), Create(axis_j), Create(axis_k), run_time=5.0)
        self.play(Create(helix), Write(equation), run_time=3.0)
        self.play(FadeIn(symmetry), FadeIn(two_ffts), FadeIn(spectral_panel), run_time=4.0)
        self.begin_ambient_camera_rotation(rate=0.08)
        self.wait(duration - 12.0)
        self.stop_ambient_camera_rotation()

    def _shot_e6_3_stokes_poincare_sphere_3d(self, duration: float) -> None:
        """Read QPSD geometry as a moving Stokes vector on the Poincare sphere."""
        self._clear_shot(phi=62.0, theta=-40.0, zoom=0.92)
        self._header("E6.3  ·  QPSD  /  ESFERA DE POINCARÉ–STOKES")
        sphere = Sphere(radius=1.48, resolution=(12, 24))
        sphere.set_fill(color=CYAN, opacity=0.10)
        sphere.set_stroke(color=CYAN, opacity=0.28, width=0.6)
        meridians = VGroup(
            ParametricFunction(
                lambda t: np.array([1.49 * np.cos(t), 1.49 * np.sin(t), 0.0]),
                t_range=[0, 2 * np.pi], color=MUTED, stroke_width=1.2,
            ),
            ParametricFunction(
                lambda t: np.array([1.49 * np.cos(t), 0.0, 1.49 * np.sin(t)]),
                t_range=[0, 2 * np.pi], color=VIOLET, stroke_width=1.2,
            ),
            ParametricFunction(
                lambda t: np.array([0.0, 1.49 * np.cos(t), 1.49 * np.sin(t)]),
                t_range=[0, 2 * np.pi], color=AMBER, stroke_width=1.2,
            ),
        )
        stokes_vector = Arrow(
            start=ORIGIN,
            end=np.array([0.42, 0.36, 1.18]),
            buff=0,
            color=GREEN,
            stroke_width=6,
            max_tip_length_to_length_ratio=0.12,
        )
        equator_target = Arrow(
            start=ORIGIN,
            end=np.array([1.08, 0.78, 0.0]),
            buff=0,
            color=CORAL,
            stroke_width=6,
            max_tip_length_to_length_ratio=0.12,
        )
        stokes_hud = MathTex(
            r"\phi(f)=\frac{\sqrt{S_1^2+S_2^2+S_3^2}}{S_0}\;\in[0,1]",
            color=IVORY,
        ).scale(0.75).to_edge(DOWN, buff=0.58)
        pole_labels = VGroup(
            Text("RCP  +S3", font_size=18, color=GREEN).move_to([4.7, 1.38, 0]),
            Text("LCP  −S3", font_size=18, color=VIOLET).move_to([4.7, -1.36, 0]),
            Text("lineal  S1/S2", font_size=18, color=AMBER).move_to([-4.8, -0.05, 0]),
        )
        self._add_fixed(stokes_hud, pole_labels)

        self.play(Create(sphere), Create(meridians), run_time=5.0)
        self.play(GrowArrow(stokes_vector), FadeIn(pole_labels), Write(stokes_hud), run_time=4.0)
        self.play(Transform(stokes_vector, equator_target), run_time=3.0)
        self.begin_ambient_camera_rotation(rate=0.055)
        self.wait(duration - 12.0)
        self.stop_ambient_camera_rotation()

    def _shot_e6_4_bearing_welch_lda_results(self, duration: float) -> None:
        """Compare sourced R2 headline metrics with an independently computed S1 demo."""
        self._clear_shot(phi=0.0, theta=-90.0, zoom=1.0)
        self._header("E6.4  ·  DIAGNÓSTICO DE COJINETES  /  QPSD + LDA")

        # These values are source-reported figures. The S1 classifier below is a separate
        # reproducible synthetic illustration; no source confusion matrix is reconstructed.
        source = SOURCE_REPORTED_METRICS
        s0 = source["classification_accuracy_percent"]["S0"] / 100.0
        s3 = source["classification_accuracy_percent"]["S3"] / 100.0
        mono = source["single_phase_table_percent"]
        metric_labels = ["S0", "S3", "I₁", "I₂", "I₃"]
        metric_values = [
            s0, s3, mono["phase_1"] / 100, mono["phase_2"] / 100, mono["phase_3"] / 100
        ]
        bar_group = VGroup()
        for index, (label, value) in enumerate(zip(metric_labels, metric_values, strict=True)):
            x = -3.9 + index * 1.18
            bar = Rectangle(
                width=0.50,
                height=max(0.05, 2.15 * value),
                stroke_width=0,
                fill_color=GREEN if index < 2 else MUTED,
                fill_opacity=0.92,
            ).move_to([x, -0.2 + max(0.05, 2.15 * value) / 2.0, 0])
            value_label = Text(f"{value * 100:.1f}%", font_size=18, color=IVORY).move_to(
                [x, 2.1, 0]
            )
            class_label = Text(
                label, font_size=20, color=CYAN if index < 2 else IVORY
            ).move_to([x, -1.55, 0])
            bar_group.add(bar, value_label, class_label)
        source_label = Text(
            "R2 · Egole Rikam et al. (2022), Tabla 7 · 1,200 señales · banda 54 Hz",
            font_size=17,
            color=IVORY,
        ).move_to([0.0, 2.72, 0])
        source_note = Text(
            "Tabla 7: fases 85.5 / 82.6 / 84.3%; la prosa difiere · "
            "91.7%† sin etiqueta recuperable",
            font_size=12,
            color=AMBER,
        ).move_to([0.0, -2.42, 0])
        auc_note = Text(
            "R2 · AUC citadas en el guion: 0.99 / 0.98 (no recalculadas sin los datos fuente)",
            font_size=13,
            color=IVORY,
        ).move_to([0.0, -2.08, 0])
        resolution_warning = Text(
            "LÍMITE METROLÓGICO: fs=4 kHz, NFFT=512 ⇒ Δf=7.8125 Hz; no resuelve 54±0.5 Hz.",
            font_size=14,
            color=CORAL,
        ).move_to([0.0, -3.15, 0])

        demo = synthetic_bearing_diagnostic(n_per_class=4, n_samples=1536)
        roc = demo["roc"]
        roc_axes = self._small_axes(x0=-3.9, y0=-3.0, width=2.7, height=1.8)
        roc_curve = roc_axes.plot(
            lambda x: float(np.interp(x, roc["fpr"], roc["tpr"])),
            x_range=[0.0, 1.0],
            color=CYAN,
            stroke_width=3,
        )
        diagonal = Line(roc_axes.c2p(0, 0), roc_axes.c2p(1, 1), color=MUTED, stroke_width=1.2)
        roc_label = Text(
            f"S1 · ROC sintética · AUC={demo['macro_ovr_auc']:.2f}",
            font_size=15,
            color=CYAN,
        ).move_to([-2.5, -1.83, 0])

        confusion = demo["confusion_matrix"].astype(np.float64)
        normalized = confusion / np.maximum(confusion.sum(axis=1, keepdims=True), 1.0)
        matrix_group = VGroup()
        cell_size = 0.145
        matrix_origin = np.array([2.15, 0.52, 0.0])
        for row in range(confusion.shape[0]):
            for col in range(confusion.shape[1]):
                strength = float(normalized[row, col])
                cell = Square(side_length=cell_size, stroke_width=0.28, stroke_color=MUTED)
                cell.set_fill(ManimColor(BACKGROUND).interpolate(ManimColor(GREEN), strength), opacity=0.98)
                cell.move_to(matrix_origin + np.array([col * cell_size, -row * cell_size, 0]))
                matrix_group.add(cell)
        matrix_label = Text("S1 · matriz 12 × 12", font_size=16, color=IVORY).move_to(
            [3.0, 0.78, 0]
        )
        s1_note = Text(
            f"S1 sintético · fs={demo['fs_hz']:.0f} Hz · "
            f"{demo['n_signals']} registros · LDA {demo['accuracy']:.0%}",
            font_size=16,
            color=AMBER,
        ).move_to([2.95, -1.55, 0])
        protocol = Text("Hamming · NFFT=512 · overlap=300", font_size=15, color=IVORY).move_to(
            [2.95, -1.93, 0]
        )

        self.play(
            FadeIn(bar_group), FadeIn(source_label), Write(source_note),
            FadeIn(auc_note), FadeIn(resolution_warning), run_time=3.0,
        )
        self.play(
            Create(roc_axes), Create(diagonal), Create(roc_curve), FadeIn(roc_label),
            run_time=4.0,
        )
        self.play(
            FadeIn(matrix_group), FadeIn(matrix_label), FadeIn(s1_note), FadeIn(protocol),
            run_time=4.0,
        )
        self.wait(duration - 11.0)

    @staticmethod
    def _small_axes(x0: float, y0: float, width: float, height: float):
        from manim import Axes

        return Axes(
            x_range=[0, 1, 0.5],
            y_range=[0, 1, 0.5],
            x_length=width,
            y_length=height,
            tips=False,
            axis_config={"color": MUTED, "stroke_width": 1.2, "include_numbers": False},
        ).move_to([x0 + width / 2.0, y0 + height / 2.0, 0])

    def _shot_e6_5_arc2_close_to_slepian(self, duration: float) -> None:
        """Compress the evidence into the finite-window concentration operator."""
        self._clear_shot(phi=0.0, theta=-90.0, zoom=1.0)
        self._header("E6.5  ·  DEL DIAGNÓSTICO A LA CONCENTRACIÓN ÓPTIMA")

        temporal_window = VGroup()
        taper_samples = 32
        taper = 0.54 - 0.46 * np.cos(
            2.0 * np.pi * np.arange(taper_samples) / taper_samples
        )
        for index, amplitude in enumerate(taper):
            x = -4.45 + index * 0.285
            height = 1.15 * float(amplitude)
            temporal_window.add(
                Line([x, -0.85, 0], [x, -0.85 + height, 0], color=CYAN, stroke_width=4)
            )
        band = Rectangle(
            width=4.4, height=0.65, stroke_color=AMBER, fill_color=AMBER, fill_opacity=0.12
        )
        band.move_to([2.0, 0.65, 0])
        band_label = MathTex(r"[-W,W]", color=AMBER).scale(0.75).move_to([2.0, 0.65, 0])
        window_label = (
            MathTex(r"v[n],\quad 0\leq n<N", color=CYAN)
            .scale(0.7)
            .move_to([-2.0, -1.35, 0])
        )
        objective = MathTex(
            r"\lambda_0=\max_{\mathbf{v}\ne0}\;"
            r"\frac{\int_{-W}^{W}|V(f)|^2\,df}{\sum_{n=0}^{N-1}|v[n]|^2}",
            color=IVORY,
        ).scale(0.72).move_to([0.0, 1.8, 0])

        kernel = concentration_kernel_matrix(18, 0.125)
        maximum = float(np.max(np.abs(kernel)))
        matrix = VGroup()
        cell_size = 0.205
        for row in range(kernel.shape[0]):
            for col in range(kernel.shape[1]):
                value = float(kernel[row, col])
                color = ManimColor(VIOLET).interpolate(ManimColor(CYAN), 0.5 + 0.5 * value / maximum)
                cell = Square(side_length=cell_size, stroke_width=0.22, stroke_color=MUTED)
                cell.set_fill(color, opacity=0.92)
                cell.move_to(np.array([(col - 8.5) * cell_size, (8.5 - row) * cell_size - 0.05, 0]))
                matrix.add(cell)
        matrix_label = MathTex(r"A_{m,n}=2W\,\operatorname{sinc}(2W(m-n))", color=AMBER)
        matrix_label.scale(0.75).to_edge(DOWN, buff=0.48)
        eigen_equation = MathTex(r"A\mathbf{v}=\lambda\mathbf{v}", color=GREEN).scale(0.9)
        eigen_equation.move_to([0.0, -2.25, 0])

        hamming_label = Text(
            "VENTANA HAMMING · Welch", font_size=18, color=CYAN
        ).move_to([-2.0, 0.55, 0])
        self.play(
            Create(temporal_window), FadeIn(band), FadeIn(band_label),
            Write(window_label), FadeIn(hamming_label), run_time=5.0,
        )
        self.play(Write(objective), run_time=5.0)
        self.play(
            FadeOut(temporal_window), FadeOut(band), FadeOut(band_label),
            FadeOut(window_label), FadeOut(hamming_label), run_time=5.0,
        )
        self.play(FadeIn(matrix), Write(matrix_label), FadeIn(eigen_equation), run_time=5.0)
        self.wait(duration - 21.0)
        # The final second unfolds the sinc matrix as the receiving operator for Scene 7.
        self.play(matrix.animate.scale(1.18), run_time=1.0)