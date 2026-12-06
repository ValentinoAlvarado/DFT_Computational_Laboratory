from __future__ import annotations

import argparse
import json
import math
import subprocess
import time
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from matplotlib.font_manager import FontProperties, findfont

from dft_studio.cinema.audio_signature import FrequencySignature, HarmonicPartial
from dft_studio.cinema.base import BaseShot
from dft_studio.cinema.camera import CameraKeyframe, KeyframedCameraRig
from dft_studio.cinema.field_geometry import DivergingFieldPalette, DivergingFieldScale, PerspectiveProjection
from dft_studio.cinema.models import FrameContext, ShotSpec, TimeRange
from dft_studio.cinema.typography import EquationSpec, FrameCompositor, MathematicalGutter, TypographyPanelSpec
from dft_studio.mathematics.gibbs_norms import GibbsNormComparison

ROOT = Path(__file__).resolve().parents[2]
OUT, QA, AUDIO = ROOT / "outputs", ROOT / "qa", ROOT / "audio"
for folder in (OUT, QA, AUDIO):
    folder.mkdir(parents=True, exist_ok=True)

WIDTH, HEIGHT, FPS, DURATION = 1920, 1080, 24, 35.0
TOTAL_FRAMES = int(FPS * DURATION)
PANEL_WIDTH, SEPARATOR = 640, 12
FIELD_CENTER = (1288.0, 535.0)
ORDERS = (5, 15, 50, 200)

# Separate one-sided meshes: no polygon is drawn across theta=0 or the end of the local window.
THETA_LEFT = np.concatenate((np.linspace(-0.5 * np.pi, -0.05, 160, endpoint=False),
                             np.linspace(-0.05, -1e-5, 1150)))
THETA_RIGHT = np.concatenate((np.linspace(1e-5, 0.05, 1150, endpoint=False),
                              np.linspace(0.05, 0.5 * np.pi, 160)))
FONT_PATH = findfont(FontProperties(family="STIXGeneral"))
FONT_SMALL = ImageFont.truetype(FONT_PATH, 21)
FONT_TINY = ImageFont.truetype(FONT_PATH, 17)


def smoothstep(value: float) -> float:
    x = float(np.clip(value, 0.0, 1.0))
    return x * x * (3.0 - 2.0 * x)


def arrow(draw: ImageDraw.ImageDraw, start, end, color, width=2, head=12) -> None:
    sx, sy = start
    ex, ey = end
    dx, dy = ex - sx, ey - sy
    length = math.hypot(dx, dy)
    if length < 2.0:
        return
    ux, uy = dx / length, dy / length
    head = min(head, length * 0.35)
    bx, by = ex - head * ux, ey - head * uy
    px, py = -uy * head * 0.48, ux * head * 0.48
    draw.line((sx, sy, ex, ey), fill=color, width=width)
    draw.polygon(((ex, ey), (bx + px, by + py), (bx - px, by - py)), fill=color)


class GibbsNormSurface:
    """One-sided residual field, integrated-energy shadows and jump tangent."""

    def __init__(self, model: GibbsNormComparison):
        self.model = model
        self.palette = DivergingFieldPalette(
            DivergingFieldScale(minimum=-1.0, maximum=1.0, exponent=0.78)
        )
        self.metrics = model.metrics_table(ORDERS)
        self.l2_relative = np.array(
            [m.l2_error_squared_integral / self.metrics[0].l2_error_squared_integral
             for m in self.metrics], dtype=np.float64
        )
        self.left_error = np.stack([model.error_profile(THETA_LEFT, n) for n in ORDERS], axis=0)
        self.right_error = np.stack([model.error_profile(THETA_RIGHT, n) for n in ORDERS], axis=0)
        self.left_squared = self.left_error**2
        self.right_squared = self.right_error**2
        self.row_y = np.linspace(-0.2, 2.0, len(ORDERS), dtype=np.float64)

    @staticmethod
    def _projector(camera_state: dict[str, object]) -> PerspectiveProjection:
        fov = float(camera_state["field_of_view_degrees"])
        focal = (HEIGHT / 2.0) / math.tan(math.radians(fov) / 2.0)
        return PerspectiveProjection(FIELD_CENTER, focal_length_px=focal)

    def _build_world(self, theta: np.ndarray, error: np.ndarray):
        world = np.zeros((len(ORDERS), theta.size, 3), dtype=np.float64)
        world[:, :, 0] = theta[None, :] * 2.0
        world[:, :, 1] = self.row_y[:, None]
        world[:, :, 2] = np.abs(error) * 1.35
        return world

    def _draw_surface_segment(self, draw, projection, camera_state, theta, values, row_count, alpha=235):
        world = self._build_world(theta, values)
        projected = projection.project(world, camera_state)
        screen, depth = projected.pixels, projected.depth
        columns = np.arange(0, theta.size - 3, 3)
        rgba = self.palette.map(values[:, columns], opacity=alpha / 255.0)
        faces = []
        for row in range(row_count - 1):
            for column_index, col in enumerate(columns):
                d = float(np.mean(depth[row:row + 2, col:col + 4:3]))
                if d <= 0.08:
                    continue
                corners = (
                    (int(screen[row, col, 0]), int(screen[row, col, 1])),
                    (int(screen[row, col + 3, 0]), int(screen[row, col + 3, 1])),
                    (int(screen[row + 1, col + 3, 0]), int(screen[row + 1, col + 3, 1])),
                    (int(screen[row + 1, col, 0]), int(screen[row + 1, col, 1])),
                )
                faces.append((d, corners, tuple(int(v) for v in rgba[row, column_index])))
        faces.sort(key=lambda item: item[0], reverse=True)
        for _, corners, color in faces:
            draw.polygon(corners, fill=color)
        for row in range(row_count):
            points = [tuple(map(int, p)) for p in screen[row]]
            line_color = tuple(int(v) for v in self.palette.map(
                np.asarray(float(np.max(values[row]))), opacity=0.92
            ).reshape(4))
            draw.line(points, fill=line_color, width=1, joint="curve")

    def render(self, context: FrameContext) -> np.ndarray:
        t = context.time_seconds
        camera_state = dict(context.camera_state)
        projection = self._projector(camera_state)
        image = Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))
        draw = ImageDraw.Draw(image, "RGBA")
        row_count = min(4, 2 + int(2 * smoothstep(t / 7.0)))
        error_alpha = int(250 * (1.0 - smoothstep((t - 10.8) / 1.4)))
        norm_chart_alpha = int(245 * smoothstep((t - 10.8) / 1.0) * (1.0 - smoothstep((t - 18.0) / 1.0)))
        tangent_alpha = int(245 * smoothstep((t - 18.0) / 1.1) * (1.0 - smoothstep((t - 28.0) / 0.6)))

        # The local field shows the jump at zero only; the full-period L2 norm
        # remains computed by Parseval over [-pi, pi].
        if error_alpha:
            left = self.left_error * error_alpha / 250.0
            right = self.right_error * error_alpha / 250.0
            self._draw_surface_segment(draw, projection, camera_state, THETA_LEFT, left, row_count, error_alpha)
            self._draw_surface_segment(draw, projection, camera_state, THETA_RIGHT, right, row_count, error_alpha)

            # Squared-error contours are an independent isoline layer.
            for row in range(row_count):
                for theta, squared in ((THETA_LEFT, self.left_squared[row]),
                                       (THETA_RIGHT, self.right_squared[row])):
                    world = np.zeros((theta.size, 3), dtype=np.float64)
                    world[:, 0] = theta * 2.0
                    world[:, 1] = self.row_y[row] - 0.095
                    world[:, 2] = squared * 1.35
                    points = projection.project(world, camera_state).pixels
                    draw.line([tuple(map(int, p)) for p in points],
                              fill=(91, 201, 239, int(130 * error_alpha / 250)), width=1)

            # The one-sided limit of |f-S_N| tends to A at the jump for every finite N.
            for row in range(row_count):
                for sign in (-1.0, 1.0):
                    point = np.array([[sign * 1e-5 * 2.0, self.row_y[row],
                                       self.model.amplitude * 1.35]], dtype=np.float64)
                    p = projection.project(point, camera_state).pixels[0]
                    px, py = int(p[0]), int(p[1])
                    draw.ellipse((px - 4, py - 4, px + 4, py + 4),
                                 fill=(255, 241, 205, error_alpha),
                                 outline=(255, 255, 255, error_alpha))

        # L2 norm decreases with N, while the essential-supremum lower bound stays at A.
        if norm_chart_alpha:
            left, right, top, bottom = 755, 1810, 250, 760
            draw.line((left, bottom, right, bottom), fill=(159, 179, 197, norm_chart_alpha), width=2)
            draw.line((left, top, left, bottom), fill=(159, 179, 197, norm_chart_alpha), width=2)
            draw.text((left, top - 48), "ERROR EN FUNCIÓN DEL ORDEN N", font=FONT_SMALL,
                      fill=(176, 199, 216, norm_chart_alpha))
            draw.text((left - 42, top - 12), "A", font=FONT_TINY, fill=(255, 220, 167, norm_chart_alpha))
            draw.text((left - 55, bottom - 6), "0", font=FONT_TINY, fill=(157, 184, 205, norm_chart_alpha))
            max_l2 = max(float(m.l2_error_norm) for m in self.metrics)
            x_positions = np.linspace(left + 80, right - 70, len(self.metrics))
            y_inf = top + 48
            draw.line((left, y_inf, right, y_inf), fill=(255, 184, 104, norm_chart_alpha), width=3)
            l2_points = []
            for x, metric in zip(x_positions, self.metrics, strict=True):
                y_l2 = bottom - (metric.l2_error_norm / max_l2) * (bottom - top - 85)
                l2_points.append((int(x), int(y_l2)))
                draw.ellipse((x - 5, y_l2 - 5, x + 5, y_l2 + 5),
                             fill=(100, 207, 244, norm_chart_alpha))
                draw.ellipse((x - 5, y_inf - 5, x + 5, y_inf + 5),
                             fill=(255, 218, 170, norm_chart_alpha))
                draw.text((x - 24, bottom + 24), str(metric.cutoff), font=FONT_TINY,
                          fill=(165, 190, 209, norm_chart_alpha))
            draw.line(l2_points, fill=(90, 204, 244, norm_chart_alpha), width=4)
            draw.text((right - 285, y_inf - 38), "||f-S_N||inf >= A", font=FONT_TINY,
                      fill=(255, 218, 170, norm_chart_alpha))
            draw.text((right - 285, bottom - 130), "||f-S_N||2 -> 0", font=FONT_TINY,
                      fill=(116, 217, 249, norm_chart_alpha))
            draw.text((left, bottom + 68), "ORDEN DE TRUNCAMIENTO N", font=FONT_TINY,
                      fill=(157, 184, 205, norm_chart_alpha))

        # Local 12x macro of S_N(theta): curves meet at theta=0, while derivatives grow with N.
        if tangent_alpha:
            graph_left, graph_right = 760, 1810
            graph_top, graph_bottom = 220, 830
            graph_cx = (graph_left + graph_right) // 2
            graph_cy = (graph_top + graph_bottom) // 2
            draw.line((graph_left, graph_cy, graph_right, graph_cy),
                      fill=(136, 160, 179, tangent_alpha), width=2)
            draw.line((graph_cx, graph_top, graph_cx, graph_bottom),
                      fill=(136, 160, 179, tangent_alpha), width=2)
            theta = np.linspace(-0.19, 0.19, 2400)
            x_scale = (graph_right - graph_left) / 0.38
            y_scale = 240.0
            palette = (
                (100, 211, 244, tangent_alpha),
                (255, 190, 116, tangent_alpha),
                (139, 228, 195, tangent_alpha),
                (245, 235, 208, tangent_alpha),
            )
            for row, cutoff in enumerate(ORDERS):
                values = self.model.partial_sum(theta, cutoff)
                curve_points = [(int(graph_cx + x * x_scale), int(graph_cy - y * y_scale))
                                for x, y in zip(theta, values, strict=True)]
                draw.line(curve_points, fill=palette[row], width=3 if cutoff == 200 else 2)
                slope = self.metrics[row].derivative_at_jump
                draw.text((graph_left + 10, graph_top + 12 + row * 31),
                          f"N={cutoff} · S'_N(0)={slope:.2f}", font=FONT_TINY, fill=palette[row])

            # Display tangent directions at a fixed screen length; their angles are
            # computed from the true derivative and graph-axis scales.
            for row, metric in enumerate(self.metrics):
                screen_direction = np.array([x_scale, -metric.derivative_at_jump * y_scale], dtype=np.float64)
                screen_direction /= np.linalg.norm(screen_direction)
                half_length = 74.0
                tangent_start = (int(graph_cx - half_length * screen_direction[0]),
                                 int(graph_cy - half_length * screen_direction[1]))
                tangent_end = (int(graph_cx + half_length * screen_direction[0]),
                               int(graph_cy + half_length * screen_direction[1]))
                draw.line((tangent_start, tangent_end), fill=palette[row], width=2)
            draw.text((graph_cx + 12, graph_cy + 18), "theta=0", font=FONT_TINY,
                      fill=(224, 232, 239, tangent_alpha))

        # Through-black mathematical transition: a tangent direction becomes a
        # residual vector perpendicular to the approximation subspace.
        if t >= 28.0:
            fade = smoothstep((t - 28.0) / 0.55)
            plane = np.array([[-1.0, -0.9, 0.0], [1.0, -0.9, 0.0],
                              [1.0, 0.9, 0.0], [-1.0, 0.9, 0.0]], dtype=np.float64)
            projected_plane = projection.project(plane, camera_state).pixels
            draw.polygon([tuple(map(int, p)) for p in projected_plane],
                         fill=(29, 92, 122, int(42 * fade)),
                         outline=(88, 186, 226, int(190 * fade)))
            origin = np.array([0.0, 0.0, 0.0])
            projection_vector = np.array([0.58, 0.18, 0.0])
            residual_vector = np.array([0.58, 0.18, 0.82])
            points = projection.project(np.stack((origin, projection_vector, residual_vector)), camera_state).pixels
            p0, p1, p2 = [tuple(map(int, p)) for p in points]
            arrow(draw, p0, p1, (92, 211, 242, int(245 * fade)), width=3, head=14)
            arrow(draw, p1, p2, (255, 187, 101, int(245 * fade)), width=3, head=14)
            draw.line((p1[0] - 14, p1[1] - 14, p1[0] - 14, p1[1] - 30,
                       p1[0] + 2, p1[1] - 30), fill=(239, 243, 248, int(220 * fade)), width=2)
            draw.text((p1[0] + 12, p1[1] - 23), "S_N in V_N", font=FONT_TINY,
                      fill=(135, 218, 243, int(245 * fade)))
            draw.text((p2[0] + 12, p2[1]), "e_N perp V_N", font=FONT_TINY,
                      fill=(255, 221, 172, int(245 * fade)))

        return np.asarray(image, dtype=np.uint8)


class GibbsNormComparisonShot(BaseShot):
    """Act I / Shot 1.4B — L2 convergence versus non-uniform convergence."""

    def __init__(self) -> None:
        self._spec = ShotSpec(
            shot_id="I/1.4B",
            title="Anatomía diferencial de Gibbs: convergencia L2 frente a fallo L-infinity",
            duration_seconds=DURATION, fps=FPS, resolution=(WIDTH, HEIGHT),
            time_range=TimeRange(123.0, 123.0 + DURATION),
            source_refs=("DFT-STUDIO_Guion_Definitivo_v3.pdf:p6",),
            evidence_class="theorem_demonstration",
        )
        self.model = GibbsNormComparison(tail_terms=500_000)
        self.layer = GibbsNormSurface(self.model)
        self.camera = KeyframedCameraRig((
            CameraKeyframe(0.0, (0.0, -9.2, 5.1), (0.0, 0.9, 0.15), 30.0),
            CameraKeyframe(6.0, (0.0, -8.8, 4.9), (0.0, 0.9, 0.15), 30.0),
            CameraKeyframe(11.0, (0.0, -8.6, 4.7), (0.0, 0.9, 0.15), 32.0),
            CameraKeyframe(18.0, (0.0, -7.5, 3.7), (0.0, 0.0, 0.0), 34.0),
            CameraKeyframe(26.0, (0.0, -7.5, 3.7), (0.0, 0.0, 0.0), 34.0),
            CameraKeyframe(30.0, (4.0, -6.0, 3.8), (0.0, 0.5, 0.0), 38.0),
            CameraKeyframe(35.0, (4.6, -6.6, 4.3), (0.0, 0.3, 0.0), 42.0),
        ))
        self.compositor = FrameCompositor(panel_width=PANEL_WIDTH, separator_width=SEPARATOR)
        self.panels = self._build_panels()

    @property
    def spec(self) -> ShotSpec:
        return self._spec

    def build_layers(self):
        return (self.layer,)

    def update(self, context: FrameContext) -> None:
        return None

    @staticmethod
    def _build_panels() -> tuple[Image.Image, ...]:
        gutter = MathematicalGutter()
        specs = (
            TypographyPanelSpec(
                label="CONVERGENCIA EN L²",
                equations=(
                    EquationSpec(r"e_N(\theta)=f(\theta)-S_N(\theta)", 22),
                    EquationSpec(r"\int_{-\pi}^{\pi}|e_N(\theta)|^2\,d\theta\to0", 19),
                    EquationSpec(r"=\frac{16}{\pi}\sum_{\substack{n>M\\n\,\mathrm{odd}}}\frac{1}{n^2}", 18),
                ),
                notes=("El área cuadrática se contrae.", "Parseval cuantifica la energía residual."),
            ),
            TypographyPanelSpec(
                label="FALLO EN L∞",
                equations=(
                    EquationSpec(r"\liminf_{N\to\infty}\|f-S_N\|_\infty\geq A>0", 17),
                    EquationSpec(r"S_N'(0)=\frac{2(M+1)}{\pi}\propto N", 18),
                ),
                notes=("El error máximo conserva una cota A.",
                       "La pendiente es la de S_N; f no es derivable en el salto."),
            ),
            TypographyPanelSpec(
                label="PROYECCIÓN EN HILBERT",
                equations=(
                    EquationSpec(r"f=S_N+e_N", 24),
                    EquationSpec(r"e_N\perp V_N", 25),
                    EquationSpec(r"\langle e_N,v\rangle=0\quad\forall v\in V_N", 17),
                ),
                notes=("La transición es geométrica, no una identidad de tangentes.",
                       "El residuo es ortogonal al subespacio de aproximación."),
            ),
        )
        return tuple(gutter.build(spec) for spec in specs)

    def panel_at(self, t: float) -> Image.Image:
        black = Image.new("RGBA", (PANEL_WIDTH, HEIGHT), (0, 0, 0, 255))
        if t < 10.0:
            return self.panels[0]
        if t < 10.5:
            return Image.blend(self.panels[0], black, smoothstep((t - 10.0) / 0.5))
        if t < 11.0:
            return Image.blend(black, self.panels[1], smoothstep((t - 10.5) / 0.5))
        if t < 28.0:
            return self.panels[1]
        if t < 28.5:
            return Image.blend(self.panels[1], black, smoothstep((t - 28.0) / 0.5))
        if t < 29.0:
            return Image.blend(black, self.panels[2], smoothstep((t - 28.5) / 0.5))
        return self.panels[2]

    def frame(self, index: int) -> np.ndarray:
        t = index / FPS
        context = FrameContext(index, t, FPS, (WIDTH, HEIGHT), camera_state=self.camera.sample(t))
        return self.compositor.compose(self.layer.render(context), self.panel_at(t),
                                       f"t={t:05.2f} s · N=5,15,50,200 · macro 12x")


def build_audio(path: Path) -> None:
    sample_rate = 48_000
    motif = FrequencySignature(
        fundamental_hz=41.0, modulation_depth_hz=3.2, modulation_rate_hz=1.0/18.0,
        partials=(HarmonicPartial(1, 1.0), HarmonicPartial(2, 0.375, 0.45),
                  HarmonicPartial(3, 1.0/6.0, 0.90)),
        stereo_phase_offset=0.035, output_gain=0.377,
    )
    audio = motif.render(123.0, DURATION, sample_rate)
    pcm = (np.clip(audio, -1.0, 1.0) * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(pcm.tobytes())


def render_chunk(shot: GibbsNormComparisonShot, start: int, end: int, path: Path) -> None:
    if not 0 <= start < end <= TOTAL_FRAMES:
        raise ValueError("Invalid frame interval")
    command = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "pipe:0",
        "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
        "-g", "48", "-sc_threshold", "0", "-movflags", "+faststart", str(path),
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    process = subprocess.Popen(command, stdin=subprocess.PIPE)
    if process.stdin is None:
        raise RuntimeError("FFmpeg input pipe unavailable")
    samples = []
    started = time.time()
    try:
        for frame_index in range(start, end):
            frame = shot.frame(frame_index)
            process.stdin.write(frame.tobytes())
            if frame_index in {start, (start + end) // 2, end - 1}:
                samples.append((frame_index, frame.copy()))
        process.stdin.close()
        code = process.wait()
        if code:
            raise RuntimeError(f"FFmpeg failed for {path.name}: {code}")
    finally:
        if process.poll() is None:
            process.kill()
    for frame_index, frame in samples:
        Image.fromarray(frame).save(QA / f"SHOT_1_4B_FRAME_{frame_index:04d}.jpg", quality=95)
    print(json.dumps({"chunk": path.name, "frames": end-start,
                      "elapsed_seconds": round(time.time()-started, 2)}))


def assemble(output: Path) -> dict[str, object]:
    chunks = [
        OUT / f"shot_1_4b_chunk_{start:04d}_{min(start + 48, TOTAL_FRAMES):04d}.mp4"
        for start in range(0, TOTAL_FRAMES, 48)
    ]
    missing = [path.name for path in chunks if not path.is_file()]
    if missing:
        raise RuntimeError(f"Missing chunks: {missing}")
    concat = OUT / "shot_1_4b_concat.txt"
    concat.write_text("".join(f"file '{path.as_posix()}'\n" for path in chunks), encoding="utf-8")
    score = AUDIO / "DFT_STUDIO_ACT_I_SHOT_1_4B_SCORE.wav"
    build_audio(score)
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0",
        "-i", str(concat), "-i", str(score), "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
        "-shortest", "-movflags", "+faststart", str(output)
    ], check=True)
    probe = subprocess.run([
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration,size:stream=codec_name,codec_type,width,height,r_frame_rate,nb_frames,sample_rate,channels",
        "-of", "json", str(output)
    ], capture_output=True, text=True, check=True)
    metadata = json.loads(probe.stdout)
    (QA / "SHOT_1_4B_FINAL_PROBE.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(output), "-f", "null", "-"], check=True)
    (QA / "SHOT_1_4B_FULL_DECODE.log").write_text("FFmpeg full decode: PASS\n", encoding="utf-8")
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description="Render DFT-STUDIO Act I Shot 1.4B — L2 vs L-infinity")
    parser.add_argument("--chunk-index", type=int, default=None)
    parser.add_argument("--start-frame", type=int, default=None)
    parser.add_argument("--end-frame", type=int, default=None)
    parser.add_argument("--assemble", action="store_true")
    parser.add_argument("--output", type=Path, default=OUT / "DFT_STUDIO_ACT_I_SHOT_1_4B_GIBBS_NORMS_1080p24.mp4")
    args = parser.parse_args()
    if args.assemble:
        print(json.dumps(assemble(args.output), indent=2))
        return
    shot = GibbsNormComparisonShot()
    if args.chunk_index is not None:
        start = args.chunk_index * 48
        end = min(start + 48, TOTAL_FRAMES)
    else:
        start = 0 if args.start_frame is None else args.start_frame
        end = TOTAL_FRAMES if args.end_frame is None else args.end_frame
    render_chunk(shot, start, end, OUT / f"shot_1_4b_chunk_{start:04d}_{end:04d}.mp4")


if __name__ == "__main__":
    main()
