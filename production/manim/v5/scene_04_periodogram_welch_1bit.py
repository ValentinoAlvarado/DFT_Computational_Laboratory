"""Scene 04: periodogram inconsistency, Welch and stochastic 1-bit quantization."""
from __future__ import annotations

import numpy as np
from manim import (
    BLUE, DEGREES, DOWN, GREEN, LEFT, ORIGIN, RED, RIGHT, UP, WHITE, YELLOW,
    Axes, Create, Dot, FadeIn, FadeOut, Line, MathTex, Text, ThreeDAxes,
    ThreeDScene, Transform, VGroup, VMobject, Write, config,
)

from dft_studio.experiments.scene_04_periodogram_welch import (
    compute_welch_manual, estimate_conditional_mean, run_scene04_experiment,
)

BG = "#0B101B"
THEORY = "#F8FAFC"
PERIODOGRAM = "#F43F5E"
WELCH = "#38BDF8"
BINARY = "#10B981"
DITHER = "#F59E0B"
FPS = 60
TOTAL_FRAMES = 12_000
SHOT_FRAMES = {"E4.1": 1_920, "E4.2": 2_520, "E4.3": 2_520, "E4.4": 2_640, "E4.5": 2_400}
assert sum(SHOT_FRAMES.values()) == TOTAL_FRAMES


class Scene04PeriodogramWelch1Bit(ThreeDScene):
    """Five planned shots; all numerical curves come from the experiment module."""

    def construct(self) -> None:
        if int(config.frame_rate) != FPS:
            raise RuntimeError(f"Scene 04 requires {FPS} FPS")
        self.camera.background_color = BG
        self._scheduled_frames = 0
        self.exp = run_scene04_experiment(seed=42)
        self._shot_e4_1_periodogram_inconsistency_3d()
        self._shot_e4_2_welch_convergence_tradeoff()
        self._shot_e4_3_binary_sign_dither_linearity()
        self._shot_e4_4_yakimov_discrete_events_lag0()
        self._shot_e4_5_three_way_comparison_transition()
        if self._scheduled_frames != TOTAL_FRAMES:
            raise RuntimeError(f"Expected {TOTAL_FRAMES}, scheduled {self._scheduled_frames}")

    def _play_frames(self, frames: int, *animations) -> None:
        if isinstance(frames, bool) or not isinstance(frames, int) or frames < 0:
            raise ValueError("frames must be a non-negative integer")
        self._scheduled_frames += frames
        duration = frames / FPS
        if animations:
            self.play(*animations, run_time=duration)
        elif frames:
            self.wait(duration)

    def _move_camera_frames(self, frames: int, **camera_kwargs) -> None:
        """Animate a 3D camera move while accounting for the exact frame budget."""
        if isinstance(frames, bool) or not isinstance(frames, int) or frames <= 0:
            raise ValueError("camera movement frames must be a positive integer")
        self._scheduled_frames += frames
        self.move_camera(run_time=frames / FPS, **camera_kwargs)

    @staticmethod
    def _db(values: np.ndarray) -> np.ndarray:
        # The display floor prevents log(0); raw PSD arrays remain unaltered.
        return 10.0 * np.log10(np.maximum(np.asarray(values, dtype=float), 1e-12))

    @staticmethod
    def _polyline(points: list[np.ndarray], color, width: float = 2.5) -> VMobject:
        curve = VMobject(color=color, stroke_width=width)
        curve.set_points_as_corners(points)
        return curve

    def _section_header(self, code: str, title: str):
        """Consistent screen-space hierarchy; independent of the plot camera."""
        kicker = Text(code.upper(), color=WELCH, font_size=17).move_to(UP * 3.43)
        heading = Text(title, color=THEORY, font_size=25).move_to(UP * 2.99)
        self.add_fixed_in_frame_mobjects(kicker, heading)
        return VGroup(kicker, heading)

    def _hud_at(self, formula: str, point, color=THEORY, scale: float = 0.62):
        text = MathTex(formula, color=color).scale(scale).move_to(point)
        self.add_fixed_in_frame_mobjects(text)
        return text

    def _line_3d(self, axes, frequencies, power, z, color, stride=4):
        keep = np.arange(0, len(frequencies), stride)
        keep = keep[np.asarray(frequencies)[keep] <= 500.0]
        vals = np.clip(self._db(np.asarray(power)[keep]), -85.0, 8.0)
        pts = [axes.c2p(float(frequencies[i]), float(v), float(z)) for i, v in zip(keep, vals)]
        return self._polyline(pts, color)

    def _shot_e4_1_periodogram_inconsistency_3d(self) -> None:
        header = self._section_header("E4.1 · 10:16–10:48", "INCONSISTENCIA DEL PERIODOGRAMA")
        formula = self._hud_at(r"\operatorname{Var}\{I_N(\omega)\}\not\to0\qquad(N\to\infty)", UP*2.36, scale=0.62)
        axes = ThreeDAxes(
            x_range=[0,500,100], y_range=[-85,35,20], z_range=[0,4,1],
            x_length=10.0, y_length=4.15, z_length=2.35,
            axis_config={"color":"#64748B","stroke_width":1.45},
        ).shift(DOWN*0.28)
        lengths=(512,2048,8192)
        colors=("#FDA4AF","#FB7185",PERIODOGRAM)
        # Keep the SC03 boundary spectrum raw: 256 samples and 129 rFFT bins.
        incoming_frequency_hz=(self.exp.incoming_sc03_bin_index*self.exp.sample_rate_hz/self.exp.incoming_sc03_signal.size)
        incoming_db=20.0*np.log10(np.maximum(self.exp.incoming_sc03_spectrum,1e-12))
        incoming_layer=self._polyline(
            [axes.c2p(float(freq),float(value),0.0) for freq,value in zip(incoming_frequency_hz,incoming_db)],
            WELCH,3.0,
        )
        layers=[
            self._line_3d(axes,self.exp.periodogram_frequencies[n], self.exp.periodograms[n], i+1, colors[i],
                          stride=max(1,n//560))
            for i,n in enumerate(lengths)
        ]
        for layer in layers: layer.set_stroke(width=2.9)
        theory=self._line_3d(axes,self.exp.frequencies_hz,self.exp.theoretical_psd,3.6,THEORY,8).set_stroke(width=2.6)
        axis_note=Text("X · FRECUENCIA [Hz]     Y · POTENCIA [dB]     Z · LONGITUD N",color="#CBD5E1",font_size=18).move_to(DOWN*2.83)
        items=[
            Text("SC03 RAW · 256",color=WELCH,font_size=20),
            Text("N = 512",color=colors[0],font_size=20),
            Text("N = 2048",color=colors[1],font_size=20),
            Text("N = 8192",color=colors[2],font_size=20),
            Text("PSD teórica",color=THEORY,font_size=20),
        ]
        legend=VGroup(*items).arrange(RIGHT,buff=0.27).scale(0.82).move_to(DOWN*3.34)
        self.add_fixed_in_frame_mobjects(axis_note,legend)
        self.set_camera_orientation(phi=76*DEGREES,theta=-70*DEGREES,zoom=0.92)
        self._play_frames(160,Create(axes),FadeIn(header),FadeIn(formula),FadeIn(axis_note),FadeIn(legend))
        self._play_frames(300,Create(incoming_layer))
        for layer in layers: self._play_frames(300,Create(layer))
        self._play_frames(100,Create(theory))
        self._move_camera_frames(320,theta=-57*DEGREES,phi=78*DEGREES,zoom=0.96)
        self._play_frames(140,FadeOut(VGroup(axes,header,formula,axis_note,legend,incoming_layer,*layers,theory)))

    def _close_tone_spectrum(self, segment_length: int):
        fs = self.exp.sample_rate_hz
        t = np.arange(self.exp.signal.size, dtype=float) / fs
        rng = np.random.default_rng(204)
        x = 0.85 * np.sin(2 * np.pi * 120 * t) + 0.85 * np.sin(2 * np.pi * 130 * t)
        x += 0.18 * rng.normal(size=t.size)
        return compute_welch_manual(x, fs, segment_length, segment_length // 2, "hann")[:2]

    def _shot_e4_2_welch_convergence_tradeoff(self) -> None:
        header=self._section_header("E4.2 · 10:48–11:30","WELCH: VARIANZA FRENTE A RESOLUCIÓN")
        formula=self._hud_at(r"\hat P_{\mathrm W}(f)=\frac1K\sum_{m=0}^{K-1}I_m(f)",UP*2.36,color=WELCH,scale=0.62)
        self.set_camera_orientation(phi=0,theta=-90*DEGREES,zoom=1.0)
        timeline=VGroup()
        for start in range(0,8192-256+1,128):
            x0=-5.4+10.8*start/8192; x1=-5.4+10.8*(start+256)/8192
            timeline.add(Line([x0,1.47,0],[x1,1.47,0],color=WELCH,stroke_width=4.2))
        heading=Text("HANN · 50 % DE SOLAPAMIENTO · K = 63",color=WELCH,font_size=20).move_to(UP*1.87)
        axes=Axes(
            x_range=[90,190,20],y_range=[-65,8,15],x_length=10.7,y_length=3.1,tips=False,
            axis_config={"color":"#64748B","stroke_width":1.4},
        ).shift(DOWN*0.78)
        tone_markers=VGroup(*[
            Line(axes.c2p(tone,-65),axes.c2p(tone,8),color="#64748B",stroke_width=1.2,stroke_opacity=0.58)
            for tone in (120,130)
        ])
        curves=[]; labels=[]
        for length,color in zip((64,256,1024),("#93C5FD",WELCH,"#38BDF8")):
            f,p=self._close_tone_spectrum(length); mask=(f>=90)&(f<=190)
            curves.append(axes.plot_line_graph(x_values=f[mask],y_values=np.clip(self._db(p[mask]),-65,8),
                add_vertex_dots=False,line_color=color,stroke_width=3.2))
            labels.append(MathTex(rf"L={length},\quad\Delta f={1000/length:.2f}\,\mathrm{{Hz}}",color=color)
                          .scale(0.62).move_to(DOWN*3.18))
        footnote=Text("DOS TONOS SEPARADOS 10 Hz · 120 Hz Y 130 Hz",color="#94A3B8",font_size=17).move_to(DOWN*2.82)
        self.add_fixed_in_frame_mobjects(footnote)
        self._play_frames(240,FadeIn(header),FadeIn(formula),Create(timeline),FadeIn(heading),Create(axes),Create(tone_markers),FadeIn(footnote))
        self._play_frames(650,Create(curves[0]),FadeIn(labels[0]))
        self._play_frames(650,Transform(curves[0],curves[1]),Transform(labels[0],labels[1]))
        self._play_frames(650,Transform(curves[0],curves[2]),Transform(labels[0],labels[2]))
        self._play_frames(330,FadeOut(VGroup(header,formula,timeline,heading,axes,tone_markers,curves[0],labels[0],footnote)))

    def _shot_e4_3_binary_sign_dither_linearity(self) -> None:
        header=self._section_header("E4.3 · 11:30–12:12","CUANTIZACIÓN DE 1 BIT CON DITHER")
        x=self.exp.signal[:96]; rng=np.random.default_rng(905); dither=rng.uniform(-1,1,size=x.size)
        y=np.where(x+dither>=0,1.0,-1.0)
        formula=self._hud_at(r"y[n]=\operatorname{sign}(x[n]+\xi[n]),\qquad\mathbb E\{y\mid x\}=x/A",UP*2.34,scale=0.56)
        self.set_camera_orientation(phi=0,theta=-90*DEGREES,zoom=1.0)
        time_axes=Axes(x_range=[0,95,16],y_range=[-2,2,0.5],x_length=5.8,y_length=3.05,tips=False,
                       axis_config={"color":"#64748B","stroke_width":1.4}).shift(LEFT*3.1+DOWN*0.12)
        mean_axes=Axes(x_range=[-1,1,0.5],y_range=[-1,1,0.5],x_length=5.3,y_length=3.05,tips=False,
                       axis_config={"color":"#64748B","stroke_width":1.4}).shift(RIGHT*3.05+DOWN*0.12)
        time_graph=time_axes.plot_line_graph(x_values=np.arange(x.size),y_values=x,add_vertex_dots=False,line_color=BLUE,stroke_width=3.0)
        dither_graph=time_axes.plot_line_graph(x_values=np.arange(x.size),y_values=x+dither,add_vertex_dots=False,line_color=DITHER,stroke_width=2.2)
        binary_stems=VGroup(*[
            Line(time_axes.c2p(i,0),time_axes.c2p(i,y[i]),color=BINARY,stroke_width=2.4) for i in range(x.size)
        ])
        levels=np.linspace(-0.9,0.9,17)
        conditional_mean=estimate_conditional_mean(levels,1.0,realizations=500,seed=43)
        diagonal=Line(mean_axes.c2p(-1,-1),mean_axes.c2p(1,1),color=THEORY,stroke_width=2.6)
        points=VGroup(*[
            Dot(mean_axes.c2p(float(a),float(b)),radius=0.052,color=BINARY) for a,b in zip(levels,conditional_mean)
        ])
        left_label=Text("01 · SEÑAL + DITHER → SIGNO",font_size=19,color=DITHER).move_to(LEFT*3.05+UP*1.72)
        right_label=Text("02 · MEDIA CONDICIONAL · 500 ENSAYOS",font_size=19,color=BINARY).move_to(RIGHT*3.05+UP*1.72)
        footnote=Text("DITHER UNIFORME INDEPENDIENTE · ξ[n] ∼ U(−A, A) · A = 1",color="#94A3B8",font_size=17).move_to(DOWN*3.28)
        self.add_fixed_in_frame_mobjects(footnote)
        self._play_frames(240,FadeIn(header),FadeIn(formula),Create(time_axes),Create(mean_axes),FadeIn(left_label),FadeIn(right_label),FadeIn(footnote))
        self._play_frames(600,Create(time_graph),Create(dither_graph))
        self._play_frames(600,Create(binary_stems))
        self._play_frames(600,Create(diagonal),FadeIn(points))
        self._play_frames(480,FadeOut(VGroup(time_axes,mean_axes,time_graph,dither_graph,binary_stems,diagonal,points,formula,header,left_label,right_label,footnote)))

    def _shot_e4_4_yakimov_discrete_events_lag0(self) -> None:
        header=self._section_header("E4.4 · 12:12–12:56","CÁLCULO POR EVENTOS Y CORRECCIÓN DE LAG CERO")
        self.set_camera_orientation(phi=0,theta=-90*DEGREES,zoom=1.0)
        y=self.exp.binary_signal[:256]; events=np.flatnonzero(np.diff(y)!=0)+1
        visible_n=96; y_visible=y[:visible_n]; visible_events=events[events<visible_n]
        axes=Axes(x_range=[0,visible_n-1,16],y_range=[-1.5,1.5,1],x_length=10.8,y_length=2.15,tips=False,
                  axis_config={"color":"#64748B","stroke_width":1.4}).shift(UP*0.94)
        boundaries=np.concatenate(([0],visible_events,[visible_n]))
        runs=VGroup(*[
            Line(axes.c2p(a,y_visible[a]),axes.c2p(max(a,b-1),y_visible[a]),color=BINARY,stroke_width=3.1)
            for a,b in zip(boundaries[:-1],boundaries[1:])
        ])
        markers=VGroup(*[
            Line(axes.c2p(int(i),-1.18),axes.c2p(int(i),1.18),color=DITHER,stroke_width=1.35,stroke_opacity=0.68)
            for i in visible_events
        ])
        visual_note=Text(f"VISTA AMPLIADA · {visible_n} DE 256 MUESTRAS · {len(events)} TRANSICIONES EN EL BLOQUE",
                         color="#CBD5E1",font_size=17).move_to(UP*2.14)
        architecture=Text("EVENTOS → TABLA DE VENTANA → ACUMULADOR ±",color=DITHER,font_size=20).move_to(DOWN*0.48)
        event_formula=VGroup(
            MathTex(r"Y_w[k]=y[0]W_k(0)+\sum_i\Delta y_iW_k(t_i)",color=THEORY).scale(0.60),
            MathTex(r"W_k(t)=\sum_{n=t}^{N-1}w[n]e^{-j2\pi kn/N}",color=THEORY).scale(0.60),
        ).arrange(DOWN,buff=0.08).move_to(DOWN*1.34)
        warning=MathTex(r"\mathbb E\{y\mid x\}=x/A\;\not\Rightarrow\;P_{yy}=P_{xx}/A^2",color=YELLOW).scale(0.64).move_to(DOWN*2.23)
        lag_zero=MathTex(r"b_{0,m}=\frac{\sum_nw[n]^2(1-x_m[n]^2/A^2)}{\sum_nw[n]^2}",color=YELLOW).scale(0.53).move_to(DOWN*3.12)
        self._play_frames(240,FadeIn(header),Create(axes),Create(runs),FadeIn(markers),FadeIn(visual_note))
        self._play_frames(720,Write(event_formula),FadeIn(architecture))
        self._play_frames(600,Write(warning),FadeIn(lag_zero))
        self._play_frames(600,FadeOut(VGroup(runs,markers)))
        self._play_frames(480,FadeOut(VGroup(header,axes,visual_note,event_formula,warning,lag_zero,architecture)))

    def _shot_e4_5_three_way_comparison_transition(self) -> None:
        header=self._section_header("E4.5 · 12:56–13:36","COMPARACIÓN FINAL DE LOS TRES ESTIMADORES")
        self.set_camera_orientation(phi=0,theta=-90*DEGREES,zoom=1.0)
        f=self.exp.welch_frequencies_hz
        axes=Axes(x_range=[90,195,15],y_range=[-75,5,10],x_length=10.7,y_length=3.75,tips=False,
                  axis_config={"color":"#64748B","stroke_width":1.45}).shift(DOWN*0.48)
        ordinary_f=self.exp.periodogram_frequencies[8192]; om=(ordinary_f>=90)&(ordinary_f<=195); wm=(f>=90)&(f<=195)
        markers=VGroup(*[
            Line(axes.c2p(tone,-75),axes.c2p(tone,5),color="#64748B",stroke_width=1.1,stroke_opacity=0.56)
            for tone in (120,165)
        ])
        curves=[
            axes.plot_line_graph(x_values=ordinary_f[om],y_values=np.clip(self._db(self.exp.periodograms[8192][om]),-75,5),
                                 add_vertex_dots=False,line_color=PERIODOGRAM,stroke_width=2.0),
            axes.plot_line_graph(x_values=f[wm],y_values=np.clip(self._db(self.exp.welch_psd[wm]),-75,5),
                                 add_vertex_dots=False,line_color=WELCH,stroke_width=3.4),
            axes.plot_line_graph(x_values=self.exp.binary_frequencies_hz[wm],y_values=np.clip(self._db(self.exp.binary_corrected_psd[wm]),-75,5),
                                 add_vertex_dots=False,line_color=BINARY,stroke_width=2.9),
            axes.plot_line_graph(x_values=self.exp.frequencies_hz[(self.exp.frequencies_hz>=90)&(self.exp.frequencies_hz<=195)],
                                 y_values=np.clip(self._db(self.exp.theoretical_psd[(self.exp.frequencies_hz>=90)&(self.exp.frequencies_hz<=195)]),-75,5),
                                 add_vertex_dots=False,line_color=THEORY,stroke_width=2.0),
        ]
        formula=self._hud_at(r"\hat P_{1\mathrm{bit}}(f)=A^2[\hat P_{yy}(f)-P_{b_0}(f)]",UP*2.37,scale=0.58)
        band=(f>=90)&(f<=195)
        corr=float(np.corrcoef(self.exp.welch_psd[band],self.exp.binary_corrected_psd[band])[0,1])
        rmse=float(np.sqrt(np.mean((self.exp.welch_psd[band]-self.exp.binary_corrected_psd[band])**2))/
                   np.sqrt(np.mean(self.exp.welch_psd[band]**2)))
        metrics=MathTex(rf"r_{{PSD}}={corr:.3f}\qquad\mathrm{{RMSE}}_{{rel}}={100*rmse:.1f}\%",color=WHITE).scale(0.60).move_to(UP*1.87)
        legend=VGroup(*[
            Text(label,font_size=21,color=color) for label,color in (
                ("I_N · periodograma",PERIODOGRAM),("Welch",WELCH),("1 bit · lag 0",BINARY),("PSD teórica",THEORY)
            )
        ]).arrange(RIGHT,buff=0.34).scale(0.86).to_edge(DOWN,buff=0.24)
        self._play_frames(200,FadeIn(header),Create(axes),Create(markers),FadeIn(legend),FadeIn(formula))
        self._play_frames(600,Create(curves[0]),Create(curves[1]))
        self._play_frames(600,Create(curves[2]),Create(curves[3]))
        self._play_frames(520,FadeIn(metrics))
        # Schematic transition only: physical DIII-D frequencies are not invented.
        mix_axes=Axes(x_range=[0,5,1],y_range=[0,1.25,0.5],x_length=8.9,y_length=2.15,tips=False,
                      axis_config={"color":"#64748B","stroke_width":1.4}).shift(DOWN*0.62)
        xs,hs=(0.38,1.27,2.34,3.21,4.57),(0.82,1.08,0.94,1.17,0.88)
        stems=VGroup()
        for k,(x,h) in enumerate(zip(xs,hs),1):
            stems.add(Line(mix_axes.c2p(x,0),mix_axes.c2p(x,h),color=YELLOW,stroke_width=4.2))
            stems.add(MathTex(rf"f_{{{k}}}",color=YELLOW).scale(0.62).next_to(mix_axes.c2p(x,h),UP,buff=0.09))
        scheme_header=self._section_header("CONTINUIDAD · SC05","CINCO COMPONENTES DE MEZCLA")
        handoff=MathTex(r"M=115\;\mathrm{muestras}\qquad f_s=500\;\mathrm{kHz}\qquad\text{(esquema)}",color=THEORY).scale(0.62).move_to(UP*2.34)
        note=Text("VALORES FÍSICOS Y FASES: PENDIENTES DE LOS DATOS VALIDADOS DE SC05",font_size=18,color=YELLOW).move_to(DOWN*3.25)
        next_scene=MathTex(r"\text{SC05}\;\longleftarrow\;\text{MSE · DIII-D}",color=WHITE).scale(0.65).move_to(DOWN*2.55)
        schematic=VGroup(mix_axes,stems,handoff,note,next_scene)
        current=VGroup(axes,markers,*curves,formula,legend,metrics,header)
        self._play_frames(480,FadeOut(current),FadeIn(scheme_header),FadeIn(schematic))


        self.set_camera_orientation(phi=0, theta=-90 * DEGREES, zoom=1.0)
        f = self.exp.welch_frequencies_hz
        axes = Axes(
            x_range=[90, 195, 15], y_range=[-75, 5, 10], x_length=10.7, y_length=4.3,
            tips=False, axis_config={"color": "#64748B"},
        ).shift(DOWN * 0.4)
        ordinary_f = self.exp.periodogram_frequencies[8192]
        om = (ordinary_f >= 90) & (ordinary_f <= 195)
        wm = (f >= 90) & (f <= 195)
        curves = [
            axes.plot_line_graph(x_values=ordinary_f[om],
                y_values=np.clip(self._db(self.exp.periodograms[8192][om]), -75, 5),
                add_vertex_dots=False, line_color=PERIODOGRAM, stroke_width=1.8),
            axes.plot_line_graph(x_values=f[wm],
                y_values=np.clip(self._db(self.exp.welch_psd[wm]), -75, 5),
                add_vertex_dots=False, line_color=WELCH, stroke_width=3.0),
            axes.plot_line_graph(x_values=self.exp.binary_frequencies_hz[wm],
                y_values=np.clip(self._db(self.exp.binary_corrected_psd[wm]), -75, 5),
                add_vertex_dots=False, line_color=BINARY, stroke_width=2.6),
            axes.plot_line_graph(x_values=self.exp.frequencies_hz[(self.exp.frequencies_hz>=90)&(self.exp.frequencies_hz<=195)],
                y_values=np.clip(self._db(self.exp.theoretical_psd[(self.exp.frequencies_hz>=90)&(self.exp.frequencies_hz<=195)]), -75, 5),
                add_vertex_dots=False, line_color=THEORY, stroke_width=1.4),
        ]
        formula = self._hud(r"\hat P_{1\mathrm{bit}}(f)=A^2[\hat P_{yy}(f)-P_{b_0}(f)]", scale=0.58)
        legend = VGroup(*[
            Text(label, font_size=19, color=color)
            for label, color in (("I_N", PERIODOGRAM), ("Welch", WELCH), ("1 bit · lag 0", BINARY), ("PSD teórica · S1", THEORY))
        ]).arrange(RIGHT, buff=0.35).to_edge(DOWN, buff=0.25)
        band = (f >= 90) & (f <= 195)
        corr = float(np.corrcoef(self.exp.welch_psd[band], self.exp.binary_corrected_psd[band])[0, 1])
        rmse = float(np.sqrt(np.mean((self.exp.welch_psd[band]-self.exp.binary_corrected_psd[band])**2)) /
                     np.sqrt(np.mean(self.exp.welch_psd[band]**2)))
        metrics = MathTex(rf"r_{{PSD}}={corr:.3f}\qquad\mathrm{{RMSE}}_{{rel}}={100*rmse:.1f}\%", color=WHITE).scale(0.62).to_edge(UP, buff=0.95)
        self._play_frames(200, Create(axes), FadeIn(legend), FadeIn(formula))
        self._play_frames(600, Create(curves[0]), Create(curves[1]))
        self._play_frames(600, Create(curves[2]), Create(curves[3]))
        self._play_frames(520, FadeIn(metrics))
        # Final eight seconds: schematic frequency handoff; no DIII-D frequency is invented.
        mix_axes = Axes(x_range=[0, 5, 1], y_range=[0, 1.25, 0.5], x_length=9.2, y_length=2.2,
                        tips=False, axis_config={"color": "#64748B"}).shift(DOWN * 1.0)
        xs, hs = (0.38, 1.27, 2.34, 3.21, 4.57), (0.82, 1.08, 0.94, 1.17, 0.88)
        stems = VGroup()
        for k, (x, h) in enumerate(zip(xs, hs), 1):
            stems.add(Line(mix_axes.c2p(x, 0), mix_axes.c2p(x, h), color=YELLOW, stroke_width=4))
            stems.add(MathTex(rf"f_{{{k}}}", color=YELLOW).scale(0.54).next_to(mix_axes.c2p(x, h), UP, buff=0.08))
        handoff = MathTex(r"M=115\;\mathrm{muestras}\quad f_s=500\;\mathrm{kHz}\quad\text{(esquema)}", color=THEORY).scale(0.62).to_edge(UP, buff=0.8)
        note = Text("CINCO COMPONENTES DE MEZCLA · VALORES FÍSICOS EN SC05", font_size=18, color=YELLOW).to_edge(DOWN, buff=0.2)
        next_scene = MathTex(r"\text{SC05}\;\longleftarrow\;\text{MSE · DIII-D}", color=WHITE).scale(0.6).next_to(mix_axes, UP, buff=0.2)
        schematic = VGroup(mix_axes, stems, handoff, note, next_scene)
        current = VGroup(axes, *curves, formula, legend, metrics)
        self._play_frames(480, FadeOut(current), FadeIn(schematic))