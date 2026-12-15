"""Scene 10: frontier energy machines and frequency-domain control.

Native Manim master render (1920x1080, 60 fps):
    uv run manim -pqh production/manim/v5/scene_10_frontier_energy_machines_control.py Scene10FrontierEnergyMachinesControl

Timeline: exactly 210.000 s / 12,600 frames. Each shot uses Manim animations
and frame updaters; numerical arrays are computed in
dft_studio.experiments.scene_10_frontier_energy_machines_control.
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
    Circle,
    Axes,
    Create,
    Dot,
    DecimalNumber,
    ValueTracker,
    always_redraw,
    linear,
    FadeIn,
    FadeOut,
    GrowFromCenter,
    Line,
    MathTex,
    Rectangle,
    Surface,
    Text,
    ThreeDScene,
    VGroup,
    VMobject,
    config,
)

from dft_studio.experiments.scene_10_frontier_energy_machines_control import (
    simulate_2dof_suspension_fdc,
    simulate_fbg_and_pmsm,
    simulate_microgrid_drift_stfft,
    simulate_wind_farm_mallat,
)

# Output contract for the v5 master.
config.pixel_width = 1920
config.pixel_height = 1080
config.frame_rate = 60

BG = "#0B101B"
GRID = "#26384B"
TEXT = "#F8FAFC"
LEAK = "#F43F5E"
AMBER = "#F59E0B"
ADAPTIVE = "#10B981"
CYAN = "#38BDF8"
VIOLET = "#A78BFA"
MUTED = "#94A3B8"

SCENE_DURATION = 210.0
FPS = 60
TOTAL_FRAMES = 12_600
SHOT_DURATIONS = (44.0, 40.0, 42.0, 46.0, 38.0)
SHOT_FRAMES = tuple(int(round(seconds * FPS)) for seconds in SHOT_DURATIONS)


def _title(text: str, *, size: int = 30) -> Text:
    return Text(text, font_size=size, color=TEXT, weight="BOLD")


def _label(text: str, *, size: int = 18, color: str = MUTED) -> Text:
    return Text(text, font_size=size, color=color)


def _line_graph(
    axes: Axes, x: np.ndarray, y: np.ndarray, color: str, *, stroke: float = 2.5
) -> VMobject:
    points = [axes.c2p(float(a), float(b)) for a, b in zip(x, y, strict=True)]
    curve = VMobject()
    curve.set_points_as_corners(points)
    curve.set_stroke(color=color, width=stroke)
    return curve


class Scene10FrontierEnergyMachinesControl(ThreeDScene):
    """Five connected shots; the complete timeline is 210.0 seconds."""

    def construct(self) -> None:
        if not np.isclose(sum(SHOT_DURATIONS), SCENE_DURATION, atol=0.0):
            raise RuntimeError("scene 10 shot durations do not sum to 210 seconds")
        if sum(SHOT_FRAMES) != TOTAL_FRAMES:
            raise RuntimeError("scene 10 shot frames do not sum to 12,600 at 60 fps")
        self.camera.background_color = BG
        # E10.1 uses a deliberate high-angle view; subsequent engineering plots
        # reset to a true front-facing orthographic composition.
        self.set_camera_orientation(phi=28 * np.pi / 180, theta=-90 * np.pi / 180)
        self._shot_e10_1_shipboard_microgrid_drift(duration=44.0)
        self._shot_e10_2_wind_farm_mallat_am_fm(duration=40.0)
        self._shot_e10_3_fbg_370mva_and_pmsm_chirp_nls(duration=42.0)
        self._shot_e10_4_semiactive_suspension_fdc_1hz(duration=46.0)
        self._shot_e10_5_transition_biosignals_1bit_imaging(duration=38.0)

    def _shot_e10_1_shipboard_microgrid_drift(self, duration: float = 44.0) -> None:
        """E10.1 — four 3D spectra under 60→64 Hz drift."""
        data = simulate_microgrid_drift_stfft()
        self.camera.background_color = BG
        heading = _title("MICRO-RED NAVAL · DERIVA 60 → 64 Hz", size=27).to_edge(UP)
        subheading = _label(
            "f_s = 100 kHz · t_d = 0.18 s · t_resp = 0.025 s", size=14
        )
        dft_note = _label("DFT estándar = 12 ciclos · open-loop", size=13)
        subheading.next_to(heading, DOWN, buff=0.10)
        dft_note.next_to(subheading, DOWN, buff=0.08)

        methods = (
            ("MPM · esquemático", "mpm_schematic", VIOLET, -2.55, 1.02),
            ("ST-FFT · ventana fija", "fixed_stfft", LEAK, 2.55, 1.02),
            ("DFT · 12 ciclos", "standard_dft_12_cycles", AMBER, -2.55, -1.95),
            ("ST-FFT · adaptativa S1", "adaptive_stfft_oracle_s1", ADAPTIVE, 2.55, -1.95),
        )
        surfaces = VGroup()
        labels = VGroup()
        panel_frames = VGroup()
        for title, key, color, x0, y0 in methods:
            values = data.spectrogram_db[key]
            peak = np.max(values)
            normalized = np.clip((values - peak + 48.0) / 48.0, 0.0, 1.0)

            def surface_point(u: float, v: float, z_data=normalized, ox=x0, oy=y0) -> np.ndarray:
                # Bilinear sampling avoids a blocky surface; compress the
                # dynamic range so isolated spectral peaks remain subordinate
                # to the shared frequency/time geometry.
                col_f = float(np.clip(u, 0.0, 1.0)) * (z_data.shape[1] - 1)
                row_f = float(np.clip(v, 0.0, 1.0)) * (z_data.shape[0] - 1)
                c0, r0 = int(np.floor(col_f)), int(np.floor(row_f))
                c1 = min(c0 + 1, z_data.shape[1] - 1)
                r1 = min(r0 + 1, z_data.shape[0] - 1)
                dc, dr = col_f - c0, row_f - r0
                z00, z01 = float(z_data[r0, c0]), float(z_data[r0, c1])
                z10, z11 = float(z_data[r1, c0]), float(z_data[r1, c1])
                z_norm = (
                    (1.0 - dr) * ((1.0 - dc) * z00 + dc * z01)
                    + dr * ((1.0 - dc) * z10 + dc * z11)
                )
                z = 0.055 * z_norm**1.35
                return np.array([ox + (u - 0.5) * 2.85, oy + (v - 0.5) * 1.02, z])

            surface = Surface(
                surface_point,
                u_range=[0.0, 1.0],
                v_range=[0.0, 1.0],
                resolution=(24, 16),
                fill_opacity=0.72,
                checkerboard_colors=[color, color],
                stroke_color=color,
                stroke_width=0.22,
            )
            surfaces.add(surface)
            panel_frames.add(
                Rectangle(width=3.25, height=1.48, color=color, stroke_width=1.05)
                .move_to([x0, y0, 0.0])
            )
            label = _label(title, size=17, color=color).move_to([x0, y0 + 0.94, 0.1])
            labels.add(label)

        axes = VGroup(
            Line([-4.55, -0.43, 0], [4.55, -0.43, 0], color=GRID, stroke_width=1.0),
        )
        foot = _label(
            "MPM conceptual · ventana adaptada = oráculo S1 (sin estimador por autovalores)",
            size=13,
        ).to_edge(DOWN)
        self.add_fixed_in_frame_mobjects(heading, subheading, dft_note, foot)
        self.play(FadeIn(heading), FadeIn(subheading), FadeIn(dft_note), run_time=1.5)
        self.play(Create(axes), Create(panel_frames), FadeIn(labels), run_time=1.5)
        self.play(*[GrowFromCenter(surface) for surface in surfaces], run_time=2.5)
        drift = ValueTracker(0.0)
        sweep = ValueTracker(0.0)
        frequency_display = always_redraw(
            lambda: Text(
                f"f(t) = {60.0 + 4.0 * drift.get_value():.2f} Hz",
                font_size=19,
                color=ADAPTIVE,
                weight="BOLD",
            ).move_to([4.85, 1.92, 0])
        )
        self.add_fixed_in_frame_mobjects(frequency_display)

        sweep_cursors = VGroup()
        for _, _, color, x0, y0 in methods:
            def make_cursor(ox=x0, oy=y0, line_color=color):
                cursor_x = ox - 1.42 + 2.84 * sweep.get_value()
                return Line(
                    [cursor_x, oy - 0.55, 0.30],
                    [cursor_x, oy + 0.55, 0.30],
                    color=WHITE,
                    stroke_width=2.1,
                )
            sweep_cursors.add(always_redraw(make_cursor))

        self.add(sweep_cursors)
        self.play(FadeIn(frequency_display), FadeIn(sweep_cursors), run_time=2.0)
        self.play(
            drift.animate.set_value(1.0),
            sweep.animate.set_value(1.0),
            run_time=30.0,
            rate_func=linear,
        )
        self.wait(duration - 38.3)
        self.play(
            FadeOut(surfaces), FadeOut(panel_frames), FadeOut(labels),
            FadeOut(axes), FadeOut(sweep_cursors), FadeOut(frequency_display),
            run_time=0.8,
        )
        self.clear()

    def _shot_e10_2_wind_farm_mallat_am_fm(self, duration: float = 40.0) -> None:
        """E10.2 — Mallat envelope/detail and Kolmogorov cascade."""
        self.set_camera_orientation(phi=0.01, theta=-np.pi / 2)
        data = simulate_wind_farm_mallat()
        heading = _title("PARQUE EÓLICO · MODULACIÓN AM / FM", size=28).to_edge(UP)
        left_axes = Axes(
            x_range=[0, 64, 16], y_range=[0, 1.0, 0.25], x_length=6.25, y_length=3.35,
            tips=False, axis_config={"color": MUTED, "stroke_width": 1.3},
        ).shift(LEFT * 3.45 + DOWN * 0.4)
        stride = 16
        x = data.time_s[::stride]
        p = data.power_pu[::stride]
        e = data.slow_envelope_pu[::stride]
        signal = _line_graph(left_axes, x, p, CYAN, stroke=1.7)
        envelope = _line_graph(left_axes, x, e, AMBER, stroke=3.2)
        left_caption = _label("Mallat · envolvente lenta + detalle turbulento", size=18).next_to(
            left_axes, DOWN, buff=0.2
        )
        cursor_t = ValueTracker(0.0)
        cursor = always_redraw(lambda: Line(
            left_axes.c2p(cursor_t.get_value(), 0.0),
            left_axes.c2p(cursor_t.get_value(), 1.0),
            color=WHITE, stroke_width=1.8
        ))
        right_origin = np.array([1.0, -0.6, 0.0])
        cascade = VGroup()
        names = ("VÓRTICES", "REGIÓN INERCIAL", "DISIPACIÓN")
        radii = (0.72, 0.48, 0.28)
        colors = (CYAN, ADAPTIVE, AMBER)
        for index, (name, radius, color) in enumerate(zip(names, radii, colors, strict=True)):
            x0 = right_origin[0] + index * 1.45
            circle = Circle(radius=radius, color=color, stroke_width=2.5).move_to(
                [x0, right_origin[1], 0]
            )
            caption = _label(name, size=15, color=color).next_to(circle, DOWN, buff=0.18)
            cascade.add(circle, caption)
            if index < 2:
                cascade.add(Arrow([x0 + radius + 0.12, right_origin[1], 0],
                                  [x0 + 1.45 - radii[index + 1] - 0.12, right_origin[1], 0],
                                  buff=0, color=MUTED, stroke_width=1.6))
        transfer = MathTex(
            r"|G_F(i\omega)|=\frac{V_F}{(1+(\omega T_F)^2)^{5/12}}",
            color=TEXT,
        ).scale(0.78).move_to([3.0, 1.25, 0])
        note = _label("|G_F| ∼ ω⁻⁵ᐟ⁶ · S1", size=16, color=ADAPTIVE)
        note.move_to([3.0, 0.35, 0])
        self.add_fixed_in_frame_mobjects(heading)
        self.play(FadeIn(heading), run_time=1.0)
        self.play(Create(left_axes), Create(signal), run_time=3.0)
        self.play(Create(envelope), FadeIn(left_caption), run_time=2.5)
        self.play(FadeIn(cascade), FadeIn(transfer), FadeIn(note), run_time=2.5)
        self.add(cursor)
        self.play(cursor_t.animate.set_value(64.0), run_time=24.0, rate_func=linear)
        self.wait(duration - 34.0)
        self.play(
            FadeOut(
                VGroup(left_axes, signal, envelope, left_caption, cascade, transfer, note, cursor, heading)
            ),
            run_time=1.0,
        )
        self.clear()

    def _shot_e10_3_fbg_370mva_and_pmsm_chirp_nls(self, duration: float = 42.0) -> None:
        """E10.3 — FBG classification and chirp-driven resonances."""
        self.set_camera_orientation(phi=0.01, theta=-np.pi / 2)
        data = simulate_fbg_and_pmsm()
        heading = _title("MÁQUINAS ELÉCTRICAS · FBG + PMSM", size=28).to_edge(UP)
        generator_frame = Rectangle(width=5.6, height=4.6, color=VIOLET, stroke_width=1.8)
        generator_frame.shift(LEFT * 3.35 + DOWN * 0.1)
        generator_label = _title("370 MVA", size=32).move_to([-3.35, 1.15, 0])
        sensor_dots = VGroup(*[
            Dot([-5.65 + (index % 4) * 1.45, 0.45 - (index // 4) * 0.75, 0],
                radius=0.055, color=VIOLET)
            for index in range(12)
        ])
        fbg_psd_axes = Axes(
            x_range=[0, 500, 100], y_range=[0, 2.0, 0.5], x_length=5.2, y_length=1.65,
            tips=False, axis_config={"color": MUTED, "stroke_width": 1.1},
        ).move_to([-3.35, -1.45, 0])
        fbg_band = data.fbg_psd_frequency_hz <= 500.0
        psd_a = _line_graph(
            fbg_psd_axes, data.fbg_psd_frequency_hz[fbg_band],
            data.fbg_psd_by_regime[0, fbg_band] / np.max(data.fbg_psd_by_regime), CYAN
        )
        psd_b = _line_graph(
            fbg_psd_axes, data.fbg_psd_frequency_hz[fbg_band],
            data.fbg_psd_by_regime[1, fbg_band] / np.max(data.fbg_psd_by_regime), AMBER
        )
        source_warning = VGroup(
            _label("Guion: 12 FBG · 2 kHz · 310 / −5.6 MW", size=13, color=AMBER),
            _label("80 / 55 °C · s=0.597 · fuente primaria pendiente", size=13, color=AMBER),
        ).arrange(DOWN, buff=0.05)
        source_warning.next_to(generator_frame, DOWN, buff=0.12)

        right_frame = Rectangle(width=5.7, height=4.6, color=CYAN, stroke_width=1.8)
        right_frame.shift(RIGHT * 3.35 + DOWN * 0.1)
        chirp_axes = Axes(
            x_range=[0, 600, 100], y_range=[0, 1.0, 0.25], x_length=5.0, y_length=2.55,
            tips=False, axis_config={"color": MUTED, "stroke_width": 1.1},
        ).move_to([3.35, -0.55, 0])
        chirp_band = data.chirp_frequency_hz <= 600.0
        response = data.chirp_response_magnitude[chirp_band]
        response_norm = response / max(float(np.max(response)), 1e-12)
        chirp_curve = _line_graph(
            chirp_axes, data.chirp_frequency_hz[chirp_band], response_norm, CYAN
        )
        resonance_marks = VGroup(*[
            Line(chirp_axes.c2p(freq, 0), chirp_axes.c2p(freq, 0.95),
                 color=VIOLET, stroke_width=1.3, stroke_opacity=0.7)
            for freq in data.fitted_resonance_frequencies_hz
        ])
        chirp_note = MathTex(
            r"\hat f_r=" + r",\,".join(f"{f:.0f}" for f in data.fitted_resonance_frequencies_hz)
            + r"\,\mathrm{Hz};\quad RMSE_{NLS}=" + f"{data.chirp_nls_rmse:.1e}",
            color=TEXT,
        ).scale(0.52)
        chirp_note.move_to([3.35, 1.57, 0])
        sweep_hz = ValueTracker(0.0)
        sweep_cursor = always_redraw(lambda: Line(
            chirp_axes.c2p(sweep_hz.get_value(), 0.0),
            chirp_axes.c2p(sweep_hz.get_value(), 1.0),
            color=WHITE, stroke_width=1.5
        ))
        self.add_fixed_in_frame_mobjects(heading)
        self.play(FadeIn(heading), run_time=1.0)
        self.play(
            Create(generator_frame), FadeIn(generator_label), FadeIn(sensor_dots), run_time=2.5
        )
        self.play(
            Create(fbg_psd_axes), Create(psd_a), Create(psd_b), FadeIn(source_warning), run_time=3.0
        )
        self.play(
            Create(right_frame), Create(chirp_axes), Create(chirp_curve), FadeIn(resonance_marks),
            FadeIn(chirp_note), run_time=3.5,
        )
        self.add(sweep_cursor)
        self.play(sweep_hz.animate.set_value(500.0), run_time=22.0, rate_func=linear)
        self.wait(duration - 33.0)
        self.play(FadeOut(VGroup(generator_frame, generator_label, sensor_dots, fbg_psd_axes,
                                 psd_a, psd_b, source_warning, right_frame, chirp_axes,
                                 chirp_curve, resonance_marks, chirp_note, sweep_cursor, heading)), run_time=1.0)
        self.clear()

    def _shot_e10_4_semiactive_suspension_fdc_1hz(self, duration: float = 46.0) -> None:
        """E10.4 — 2-DOF quarter-car and one-hertz spectral controller."""
        self.set_camera_orientation(phi=0.01, theta=-np.pi / 2)
        data = simulate_2dof_suspension_fdc(duration_s=25.0)
        heading = _title("SUSPENSIÓN SEMIACTIVA · FDC A 1 Hz", size=28).to_edge(UP)
        motion_time = ValueTracker(0.0)

        def moving_quarter_car() -> VGroup:
            idx = int(np.clip(round(motion_time.get_value() * 100.0), 0, data.time_s.size - 1))
            body_y = 0.95 + 34.0 * float(data.sprung_displacement_m["fdc_stft_1hz"][idx])
            wheel_y = -1.40 + 34.0 * float(data.unsprung_displacement_m["fdc_stft_1hz"][idx])
            body = Rectangle(width=2.2, height=0.55, color=LEAK, fill_opacity=0.12).move_to([-3.0, body_y, 0])
            wheel_m = Rectangle(width=1.0, height=0.65, color=AMBER, fill_opacity=0.18).move_to([-3.0, wheel_y, 0])
            spring_m = Line([-3.28, body_y-0.28, 0], [-3.28, wheel_y+0.33, 0], color=CYAN, stroke_width=3)
            damper_m = Line([-2.65, body_y-0.28, 0], [-2.65, wheel_y+0.33, 0], color=ADAPTIVE, stroke_width=3)
            return VGroup(body, wheel_m, spring_m, damper_m)

        moving_car = always_redraw(moving_quarter_car)
        model_caption = _label("mₛ · cₐ variable · mₜ", size=17, color=TEXT)
        model_caption.move_to([-3.0, 1.55, 0])
        band_caption = VGroup(
            _label("1–2 Hz · chasis", size=17, color=CYAN),
            _label("10–14 Hz · rueda", size=17, color=AMBER),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.14).move_to([-3.0, -2.25, 0])

        control = VGroup(
            Rectangle(width=2.0, height=0.65, color=CYAN).move_to([0.1, 0.85, 0]),
            _label("STFT", size=21, color=CYAN).move_to([0.1, 0.85, 0]),
            Rectangle(width=2.0, height=0.65, color=ADAPTIVE).move_to([0.1, -0.25, 0]),
            _label("FDC", size=21, color=ADAPTIVE).move_to([0.1, -0.25, 0]),
            Arrow([0.1, 0.5, 0], [0.1, 0.12, 0], color=TEXT, buff=0.04),
            Arrow([1.15, -0.25, 0], [2.1, -0.25, 0], color=TEXT, buff=0.04),
        )
        update = _label("Δt_ctrl = 1.0 s", size=16, color=AMBER).move_to([0.1, -1.0, 0])
        published = {
            "SMA": 31.6,
            "SWS": 46.3,
            "DTD": 20.7,
            "MR bench · SMA": 18.3,
        }
        bar_rows = VGroup()
        for index, (name, value) in enumerate(published.items()):
            y = 1.15 - index * 0.62
            bar_rows.add(_label(name, size=15, color=TEXT).move_to([2.18, y, 0]))
            bar_rows.add(Rectangle(width=value / 17.0, height=0.22, color=ADAPTIVE,
                                   fill_opacity=0.78, stroke_width=0).move_to([4.12, y, 0]))
            bar_rows.add(_label(f"{value:.1f}%", size=15, color=ADAPTIVE).move_to([5.88, y, 0]))
        published_note = VGroup(
            _label("RESULTADOS REPORTADOS EN LA PUBLICACIÓN", size=11, color=AMBER),
            _label("No son salidas de la simulación S1", size=11, color=AMBER),
        ).arrange(DOWN, buff=0.04)
        published_note.move_to([3.95, -1.75, 0])
        self.add_fixed_in_frame_mobjects(heading)
        self.play(FadeIn(heading), run_time=1.0)
        self.play(
            FadeIn(moving_car), FadeIn(model_caption), FadeIn(band_caption), run_time=3.0,
        )
        self.play(FadeIn(control), FadeIn(update), run_time=2.5)
        self.play(FadeIn(bar_rows), FadeIn(published_note), run_time=2.5)
        self.play(motion_time.animate.set_value(25.0), run_time=25.0, rate_func=linear)
        self.wait(duration - 35.0)
        self.play(FadeOut(VGroup(moving_car, model_caption, band_caption,
                                 control, update, bar_rows, published_note, heading)), run_time=1.0)
        self.clear()

    def _shot_e10_5_transition_biosignals_1bit_imaging(self, duration: float = 38.0) -> None:
        """E10.5 — four-quadrant outgoing state for scene 11."""
        self.set_camera_orientation(phi=0.01, theta=-np.pi / 2)
        heading = _title("DEL ESPECTRO ENERGÉTICO A LA IMAGEN COMPUTACIONAL", size=25).to_edge(UP)
        quadrants = (
            ("EEG / SSVEP", "11.6 · 11.8 · 12.0 Hz", CYAN),
            ("CUANTIZACIÓN 1 BIT", "y[n] ∈ {−1,+1}", AMBER),
            ("MRI · ESPACIO-k", "k_x / k_y · muestreo", VIOLET),
            ("IMAGEN ESPECTRAL THz", "frecuencia · número de onda", ADAPTIVE),
        )
        centers = ((-3.5, 1.0), (3.5, 1.0), (-3.5, -1.75), (3.5, -1.75))
        panels = VGroup()
        for index, ((title, subtitle, color), (cx, cy)) in enumerate(
            zip(quadrants, centers, strict=True)
        ):
            box = Rectangle(width=6.2, height=2.35, color=color, stroke_width=2.2)
            box.move_to([cx, cy, 0])
            t = _title(title, size=21).move_to([cx, cy + 0.52, 0])
            st = _label(subtitle, size=18, color=color).move_to([cx, cy - 0.05, 0])
            graphic = VGroup()
            if index == 0:
                for f, offset in zip((11.6, 11.8, 12.0), (-0.9, 0.0, 0.9), strict=True):
                    graphic.add(Line([cx - 1.1, cy - 0.58 + offset * 0.05, 0],
                                     [cx + 1.1, cy - 0.58 + offset * 0.05, 0],
                                     color=color, stroke_width=1.7))
            elif index == 1:
                for j in range(13):
                    height = 0.30 if j % 2 else -0.30
                    graphic.add(Line([cx - 1.3 + j * 0.22, cy - 0.6, 0],
                                     [cx - 1.3 + j * 0.22, cy - 0.6 + height, 0],
                                     color=color, stroke_width=2.0))
            elif index == 2:
                for j in range(4):
                    graphic.add(Line([cx - 0.8 + j * 0.4, cy - 0.8, 0],
                                     [cx - 0.8 + j * 0.4, cy - 0.3, 0],
                                     color=color, stroke_width=1.4))
            else:
                for j in range(5):
                    graphic.add(Line([cx - 1.0 + j * 0.5, cy - 0.75, 0],
                                     [cx - 1.0 + j * 0.5, cy - 0.25 - (j % 2) * 0.18, 0],
                                     color=color, stroke_width=1.8))
            panels.add(box, t, st, graphic)
        phase = ValueTracker(0.0)

        def ssvep_wave(frequency: float, baseline: float, color: str) -> VMobject:
            xvals = np.linspace(-1.1, 1.1, 160)
            yvals = 0.13 * np.sin(2.0 * np.pi * frequency * (xvals + 1.1) / 4.4 + phase.get_value())
            pts = [np.array([-3.5 + x, baseline + y, 0.0]) for x, y in zip(xvals, yvals, strict=True)]
            return VMobject().set_points_smoothly(pts).set_stroke(color=color, width=1.8)

        ssvep_motion = always_redraw(lambda: VGroup(
            ssvep_wave(11.6, 0.43, CYAN),
            ssvep_wave(11.8, 0.20, VIOLET),
            ssvep_wave(12.0, -0.03, ADAPTIVE),
        ))

        def moving_kspace() -> VGroup:
            group = VGroup()
            center = np.array([-3.5, -2.36, 0.0])
            angle = phase.get_value() * 0.12
            for j in range(12):
                theta = angle + j * np.pi / 12.0
                end = center + np.array([0.50*np.cos(theta), 0.24*np.sin(theta), 0.0])
                group.add(Line(center, end, color=VIOLET, stroke_width=1.1))
            return group

        kspace_motion = always_redraw(moving_kspace)
        focus = Rectangle(width=6.45, height=2.50, color=WHITE, stroke_width=1.3)
        focus.move_to([-3.5, 1.0, 0])
        outgoing = _label(
            "SALIDA SC10 → ENTRADA SC11 · SSVEP PRIMER CUADRANTE", size=16, color=CYAN
        )
        outgoing.to_edge(DOWN)
        self.add_fixed_in_frame_mobjects(heading, outgoing)
        self.play(FadeIn(heading), run_time=1.0)
        self.play(*[FadeIn(mob) for mob in panels], run_time=3.0)
        self.play(FadeIn(ssvep_motion), FadeIn(kspace_motion), Create(focus),
                  FadeIn(outgoing), run_time=2.0)
        self.play(phase.animate.set_value(12.0 * np.pi), run_time=25.0, rate_func=linear)
        # Leave the four-panel state intact: scene 11 enlarges the first quadrant.
        self.wait(duration - 31.0)


if __name__ == "__main__":
    # Manim CLI imports the class above; this branch is intentionally inert.
    pass