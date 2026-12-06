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
from dft_studio.cinema.field_geometry import (
    DivergingFieldPalette,
    DivergingFieldScale,
    PerspectiveProjection,
)
from dft_studio.cinema.models import FrameContext, ShotSpec, TimeRange
from dft_studio.cinema.typography import (
    EquationSpec,
    FrameCompositor,
    MathematicalGutter,
    TypographyPanelSpec,
)
from dft_studio.mathematics.gibbs import GibbsPhenomenon

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs"
QA = ROOT / "qa"
AUDIO = ROOT / "audio"
for folder in (OUT, QA, AUDIO):
    folder.mkdir(parents=True, exist_ok=True)

WIDTH, HEIGHT, FPS = 1920, 1080, 24
DURATION = 30.0
TOTAL_FRAMES = round(DURATION * FPS)
PANEL_WIDTH = 640
SEPARATOR = 12
FIELD_CENTER = (1288.0, 540.0)
ORDERS = (5, 8, 15, 25, 50, 80, 120, 200)

FONT_PATH = findfont(FontProperties(family="STIXGeneral"))
FONT_SMALL = ImageFont.truetype(FONT_PATH, 21)
FONT_TINY = ImageFont.truetype(FONT_PATH, 17)
FONT_MEDIUM = ImageFont.truetype(FONT_PATH, 25)


def smoothstep(value: float) -> float:
    x = float(np.clip(value, 0.0, 1.0))
    return x * x * (3.0 - 2.0 * x)


def _arrow(draw: ImageDraw.ImageDraw, start, end, color, width=2, head=10) -> None:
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


class GibbsSurfaceLayer:
    """3D odd-harmonic surface and continuously rescaled universal Gibbs profile."""

    def __init__(self, model: GibbsPhenomenon) -> None:
        self.model = model
        self.asymptotic_peak = model.asymptotic_peak_value()
        self.palette = DivergingFieldPalette(
            DivergingFieldScale(minimum=-1.24, maximum=1.24)
        )
        self.projection = PerspectiveProjection(FIELD_CENTER, focal_length_px=1370.0)
        self.theta = np.concatenate(
            (
                np.linspace(-0.72, -0.04, 36, endpoint=False),
                np.linspace(-0.04, 0.04, 181, endpoint=False),
                np.linspace(0.04, 0.72, 36),
            )
        )
        self.universal_u = np.linspace(-2.0 * np.pi, 2.0 * np.pi, self.theta.size)
        self.base_values = np.stack(
            [model.partial_sum(self.theta, order) for order in ORDERS], axis=0
        )
        self.scaled_values = np.stack(
            [model.local_profile(self.universal_u, order) for order in ORDERS],
            axis=0,
        )
        self.order_y = (
            np.log(np.asarray(ORDERS, dtype=np.float64) / ORDERS[0])
            / np.log(ORDERS[-1] / ORDERS[0])
            * 2.35
        )

    def _surface_world(self, context: FrameContext) -> tuple[np.ndarray, np.ndarray]:
        t = context.time_seconds
        morph = smoothstep((t - 17.0) / 4.0)
        x_initial = (self.theta / 0.72) * 2.55
        x_scaled = (self.universal_u / (2.0 * np.pi)) * 2.55
        xline = (1.0 - morph) * x_initial + morph * x_scaled
        values = (1.0 - morph) * self.base_values + morph * self.scaled_values
        alpha = smoothstep((t - 1.0) / 2.0)
        values = values * alpha
        world = np.zeros((len(ORDERS), self.theta.size, 3), dtype=np.float64)
        world[:, :, 0] = xline[None, :]
        world[:, :, 1] = self.order_y[:, None]
        world[:, :, 2] = values * 0.98
        return world, values

    def render(self, context: FrameContext) -> np.ndarray:
        image = Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))
        draw = ImageDraw.Draw(image, "RGBA")
        t = context.time_seconds
        camera_state = dict(context.camera_state)
        world, values = self._surface_world(context)
        projected = self.projection.project(world, camera_state)
        screen = projected.pixels
        depth = projected.depth
        row_count = min(
            len(ORDERS),
            max(2, 2 + int(smoothstep((t - 1.0) / 9.0) * (len(ORDERS) - 2))),
        )

        # Depth-sorted quads: fixed diverging scale encodes signed real amplitude, never phase.
        face_columns = np.arange(0, self.theta.size - 4, 4)
        scalar_faces = 0.25 * (
            values[:-1, face_columns]
            + values[:-1, face_columns + 4]
            + values[1:, face_columns + 4]
            + values[1:, face_columns]
        )
        rgba_faces = self.palette.map(scalar_faces)
        depth_faces = 0.25 * (
            depth[:-1, face_columns]
            + depth[:-1, face_columns + 4]
            + depth[1:, face_columns + 4]
            + depth[1:, face_columns]
        )
        faces = []
        for row in range(row_count - 1):
            for face_index, col in enumerate(face_columns):
                face_depth = float(depth_faces[row, face_index])
                if face_depth <= 0.08:
                    continue
                corners = (
                    (int(screen[row, col, 0]), int(screen[row, col, 1])),
                    (int(screen[row, col + 4, 0]), int(screen[row, col + 4, 1])),
                    (int(screen[row + 1, col + 4, 0]), int(screen[row + 1, col + 4, 1])),
                    (int(screen[row + 1, col, 0]), int(screen[row + 1, col, 1])),
                )
                color = tuple(int(c) for c in rgba_faces[row, face_index])
                faces.append((face_depth, corners, color))
        faces.sort(key=lambda item: item[0], reverse=True)
        for _, corners, color in faces:
            draw.polygon(corners, fill=color)

        # Thin engineering wireframe and sparse cross-sections.
        for row in range(row_count):
            points = [tuple(map(int, point)) for point in screen[row]]
            mean_value = float(np.mean(values[row]))
            rgba = tuple(
                int(v) for v in self.palette.map(np.asarray(mean_value), 0.82).reshape(4)
            )
            draw.line(points, fill=rgba, width=1, joint="curve")
        for col in range(0, self.theta.size, 46):
            points = [tuple(map(int, screen[row, col])) for row in range(row_count)]
            draw.line(points, fill=(168, 190, 209, 80), width=1)

        highlighted = {5: 0, 15: 2, 50: 4, 200: 7}
        marker_colors = {
            5: (137, 200, 238, 245),
            15: (100, 219, 203, 245),
            50: (255, 190, 107, 245),
            200: (255, 235, 190, 250),
        }
        reveal = smoothstep((t - 4.0) / 3.0)
        for order, row in highlighted.items():
            if row >= row_count:
                continue
            color = marker_colors[order]
            row_points = [tuple(map(int, p)) for p in screen[row]]
            draw.line(row_points, fill=color, width=2)
            metrics = self.model.first_peak(order)
            morph = smoothstep((t - 17.0) / 4.0)
            x_value = (
                (1.0 - morph) * (metrics.theta_peak_radians / 0.72) + morph * 0.5
            ) * 2.55
            point_world = np.array(
                [[[x_value, self.order_y[row], metrics.peak_value * 0.98]]],
                dtype=np.float64,
            )
            peak_screen = self.projection.project(point_world, camera_state).pixels[0, 0]
            px, py = int(peak_screen[0]), int(peak_screen[1])
            radius = 4 + int(3 * reveal)
            draw.ellipse(
                (px - radius, py - radius, px + radius, py + radius),
                fill=color,
                outline=(245, 248, 252, 235),
                width=1,
            )

        # Plateau reference plane (not a second data scale).
        if t > 9.0:
            plateau_world = np.zeros((self.theta.size, 3), dtype=np.float64)
            morph = smoothstep((t - 17.0) / 4.0)
            xcoords = (
                (1.0 - morph) * (self.theta / 0.72) * 2.55
                + morph * (self.universal_u / (2.0 * np.pi)) * 2.55
            )
            plateau_world[:, 0] = xcoords
            plateau_world[:, 2] = 0.98
            plateau = self.projection.project(plateau_world, camera_state).pixels
            draw.line(
                [tuple(map(int, p)) for p in plateau],
                fill=(177, 195, 211, 88),
                width=1,
            )

        # In scaled coordinates the universal first crest sits at u=pi.
        if t >= 21.0:
            peak_world = np.array(
                [
                    [[0.5 * 2.55, self.order_y[row], self.asymptotic_peak * 0.98]]
                    for row in range(row_count)
                ],
                dtype=np.float64,
            )
            peak_screen = self.projection.project(peak_world, camera_state).pixels[:, 0, :]
            for point in peak_screen:
                px, py = int(point[0]), int(point[1])
                draw.ellipse(
                    (px - 3, py - 3, px + 3, py + 3),
                    fill=(255, 245, 214, 245),
                )

        label_alpha = int(225 * smoothstep((t - 5.0) / 1.3))
        if label_alpha:
            draw.text(
                (720, 112),
                "SOBREPICO DE GIBBS · CAMPO DE SUMAS PARCIALES",
                font=FONT_SMALL,
                fill=(178, 201, 219, label_alpha),
            )
            subtitle = (
                "LA CRESTA SE ESTRECHA AL CRECER N; SU ALTURA NO DESAPARECE"
                if t < 17.0
                else "ESCALA UNIVERSAL u = (M+1)θ · CONVERGENCIA DE LA CRESTA"
            )
            draw.text(
                (720, 148),
                subtitle,
                font=FONT_TINY,
                fill=(132, 163, 185, label_alpha),
            )

        if t >= 24.0:
            alpha = int(240 * smoothstep((t - 24.0) / 1.0))
            point_world = np.array(
                [
                    [2.55 * 0.5, 0.0, 0.98],
                    [2.55 * 0.5, 0.0, 1.1789797444721675 * 0.98],
                ],
                dtype=np.float64,
            )
            projected_line = self.projection.project(point_world, camera_state).pixels
            p0, p1 = [tuple(map(int, point)) for point in projected_line]
            draw.line((p0, p1), fill=(255, 238, 198, alpha), width=3)
            _arrow(draw, p0, p1, (255, 238, 198, alpha), width=2, head=12)
            draw.text(
                (1540, 858),
                "+8.95% DEL SALTO",
                font=FONT_TINY,
                fill=(255, 235, 191, alpha),
            )
        return np.asarray(image, dtype=np.uint8)


class GibbsPhenomenonShot(BaseShot):
    """Act I / Shot 1.4: the non-vanishing relative overshoot near a jump."""

    def __init__(self) -> None:
        self._spec = ShotSpec(
            shot_id="I/1.4",
            title="El fenómeno de Gibbs y el sobrepico invariante",
            duration_seconds=DURATION,
            fps=FPS,
            resolution=(WIDTH, HEIGHT),
            time_range=TimeRange(93.0, 93.0 + DURATION),
            source_refs=("DFT-STUDIO_Guion_Definitivo_v3.pdf:p5",),
            evidence_class="theorem_demonstration",
        )
        self.model = GibbsPhenomenon()
        self.layer = GibbsSurfaceLayer(self.model)
        self.camera = KeyframedCameraRig(
            (
                CameraKeyframe(0.0, (4.35, -6.1, 4.05), (0.0, 1.10, 0.0), 39.0),
                CameraKeyframe(7.0, (3.95, -5.6, 3.75), (0.0, 1.12, 0.0), 37.0),
                CameraKeyframe(15.0, (3.05, -4.95, 3.15), (0.0, 1.08, 0.0), 35.0),
                CameraKeyframe(22.0, (2.75, -4.75, 2.90), (0.0, 1.10, 0.0), 34.0),
                CameraKeyframe(27.0, (3.25, -5.4, 3.45), (0.0, 1.15, 0.0), 38.0),
                CameraKeyframe(30.0, (3.45, -5.7, 3.60), (0.0, 1.15, 0.0), 39.0),
            )
        )
        self.compositor = FrameCompositor(panel_width=PANEL_WIDTH, separator_width=SEPARATOR)
        self.panels = self._build_panels()

    @property
    def spec(self) -> ShotSpec:
        return self._spec

    def build_layers(self):
        return (self.layer,)

    def update(self, context: FrameContext) -> None:
        return None

    def validate_configuration(self) -> tuple[str, ...]:
        errors: list[str] = []
        expected = 8.948987223608
        measured = 100.0 * self.model.asymptotic_overshoot_fraction()
        if not np.isclose(measured, expected, atol=1e-9):
            errors.append("Universal Gibbs ratio does not match 8.948987 percent of the jump.")
        finite = self.model.convergence_table((5, 15, 50, 200))
        ratios = [item.fraction_of_total_jump for item in finite]
        if not (ratios[0] > ratios[1] > ratios[2] > ratios[3]):
            errors.append("Finite-order Gibbs ratios must approach the universal constant.")
        if not np.all(np.isfinite(self.layer.base_values)):
            errors.append("Gibbs surface contains non-finite values.")
        return tuple(errors)

    @staticmethod
    def _build_panels() -> tuple[Image.Image, ...]:
        gutter = MathematicalGutter()
        specs = (
            TypographyPanelSpec(
                label="SOBREPICO DE GIBBS",
                equations=(
                    EquationSpec(
                        r"S_N(\theta)=\frac{4}{\pi}\sum_{\substack{1\leq n\leq N\\n\ {\rm impar}}}\frac{\sin(n\theta)}{n}",
                        17,
                    ),
                    EquationSpec(r"N=5,\;15,\;50,\;200", 22),
                ),
                notes=("Suma parcial de onda cuadrada.", "Altura medida respecto al salto."),
            ),
            TypographyPanelSpec(
                label="COMPRESIÓN ESPACIAL",
                equations=(
                    EquationSpec(r"\theta_{\max}=\frac{\pi}{M+1}", 24),
                    EquationSpec(r"\Delta\theta\propto\frac{1}{N}", 24),
                    EquationSpec(r"u=(M+1)\theta", 25),
                ),
                notes=(
                    "La oscilación se estrecha como 1/N.",
                    "La altura converge hacia el límite universal.",
                ),
            ),
            TypographyPanelSpec(
                label="LÍMITE UNIVERSAL",
                equations=(
                    EquationSpec(r"\lim_{N\to\infty}S_N\!\left(\frac{\pi}{N}\right)", 18),
                    EquationSpec(r"=\frac{2}{\pi}\int_0^{\pi}\frac{\sin u}{u}\,du", 20),
                    EquationSpec(r"\approx1.17898", 24),
                    EquationSpec(r"G\approx8.95\%\;\text{del salto}", 20),
                ),
                notes=(
                    "N=5: 9.418% · N=15: 9.014%",
                    "N=50: 8.956% · N=200: 8.949%",
                ),
            ),
        )
        return tuple(gutter.build(spec) for spec in specs)

    def panel_at(self, t: float) -> Image.Image:
        """Fade equations out and back in through black; never overlay formulas."""
        black = Image.new("RGBA", (PANEL_WIDTH, HEIGHT), (0, 0, 0, 255))
        if t < 7.0:
            return self.panels[0]
        if t < 7.6:
            return Image.blend(self.panels[0], black, smoothstep((t - 7.0) / 0.6))
        if t < 8.2:
            return Image.blend(black, self.panels[1], smoothstep((t - 7.6) / 0.6))
        if t < 17.0:
            return self.panels[1]
        if t < 17.6:
            return Image.blend(self.panels[1], black, smoothstep((t - 17.0) / 0.6))
        if t < 18.2:
            return Image.blend(black, self.panels[2], smoothstep((t - 17.6) / 0.6))
        return self.panels[2]

    def frame(self, frame_index: int) -> np.ndarray:
        t = frame_index / FPS
        context = FrameContext(
            frame_index=frame_index,
            time_seconds=t,
            fps=FPS,
            resolution=(WIDTH, HEIGHT),
            camera_state=self.camera.sample(t),
        )
        self.update(context)
        return self.compositor.compose(
            self.layer.render(context),
            self.panel_at(t),
            f"t={t:05.2f} s   N={ORDERS[0]}…{ORDERS[-1]}   G→8.95% del salto",
        )


def build_audio(path: Path) -> None:
    sample_rate = 48_000
    motif = FrequencySignature(
        fundamental_hz=41.0,
        modulation_depth_hz=3.2,
        modulation_rate_hz=1.0 / 18.0,
        partials=(
            HarmonicPartial(1, 1.0, 0.0),
            HarmonicPartial(2, 0.375, 0.45),
            HarmonicPartial(3, 1.0 / 6.0, 0.90),
        ),
        stereo_phase_offset=0.035,
        output_gain=0.377,
    )
    stereo = motif.render(93.0, DURATION, sample_rate).astype(np.float64)
    time_axis = np.arange(stereo.shape[0], dtype=np.float64) / sample_rate
    for cue_time, frequency, amplitude in (
        (6.5, 164.8, 0.0025),
        (13.8, 220.0, 0.0030),
        (21.2, 329.6, 0.0035),
        (25.0, 392.0, 0.0020),
    ):
        relative = time_axis - cue_time
        envelope = np.where(
            relative >= 0.0,
            np.exp(-np.maximum(relative, 0.0) * 3.8),
            0.0,
        )
        tone = amplitude * envelope * np.sin(
            2.0 * np.pi * frequency * np.maximum(relative, 0.0)
        )
        stereo[:, 0] += tone
        stereo[:, 1] += tone * 0.985
    pcm = (np.clip(stereo, -1.0, 1.0) * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(pcm.tobytes())


def render_chunk(shot: GibbsPhenomenonShot, start: int, end: int, path: Path) -> None:
    if not 0 <= start < end <= TOTAL_FRAMES:
        raise ValueError("Invalid frame interval.")
    command = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{WIDTH}x{HEIGHT}",
        "-r", str(FPS), "-i", "pipe:0", "-an", "-c:v", "libx264", "-preset", "medium",
        "-crf", "17", "-pix_fmt", "yuv420p", "-g", "48", "-sc_threshold", "0",
        "-movflags", "+faststart", str(path),
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    process = subprocess.Popen(command, stdin=subprocess.PIPE)
    if process.stdin is None:
        raise RuntimeError("FFmpeg input pipe could not be created.")
    samples: list[tuple[int, np.ndarray]] = []
    started = time.time()
    try:
        for index in range(start, end):
            frame = shot.frame(index)
            process.stdin.write(frame.tobytes())
            if index in {start, (start + end) // 2, end - 1}:
                samples.append((index, frame.copy()))
        process.stdin.close()
        code = process.wait()
        if code:
            raise RuntimeError(f"FFmpeg failed with exit code {code} for {path.name}.")
    finally:
        if process.poll() is None:
            process.kill()
    for index, frame in samples:
        Image.fromarray(frame).save(QA / f"SHOT_1_4_FRAME_{index:04d}.jpg", quality=95)
    print(json.dumps({
        "chunk": path.name,
        "frames": end - start,
        "elapsed_seconds": round(time.time() - started, 2),
    }))


def assemble(output: Path) -> dict[str, object]:
    chunks = [
        OUT / f"shot_1_4_chunk_{start:04d}_{min(start + 48, TOTAL_FRAMES):04d}.mp4"
        for start in range(0, TOTAL_FRAMES, 48)
    ]
    missing = [chunk.name for chunk in chunks if not chunk.is_file()]
    if missing:
        raise RuntimeError(f"Cannot assemble; missing chunks: {missing}")
    concat_file = OUT / "shot_1_4_concat.txt"
    concat_file.write_text(
        "".join(f"file '{path.as_posix()}'\n" for path in chunks),
        encoding="utf-8",
    )
    score = AUDIO / "DFT_STUDIO_ACT_I_SHOT_1_4_SCORE.wav"
    build_audio(score)
    subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "concat", "-safe", "0", "-i", str(concat_file),
            "-i", str(score), "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
            "-ar", "48000", "-ac", "2", "-shortest",
            "-movflags", "+faststart", str(output),
        ],
        check=True,
    )
    probe = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries",
            "format=duration,size:stream=codec_name,codec_type,width,height,r_frame_rate,nb_frames,sample_rate,channels",
            "-of", "json", str(output),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    metadata = json.loads(probe.stdout)
    (QA / "SHOT_1_4_FINAL_PROBE.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(output), "-f", "null", "-"],
        check=True,
    )
    (QA / "SHOT_1_4_FULL_DECODE.log").write_text(
        "FFmpeg full decode: PASS\n", encoding="utf-8"
    )
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render DFT-STUDIO Act I Shot 1.4 — Gibbs phenomenon"
    )
    parser.add_argument("--chunk-index", type=int, default=None)
    parser.add_argument("--start-frame", type=int, default=None)
    parser.add_argument("--end-frame", type=int, default=None)
    parser.add_argument("--assemble", action="store_true")
    parser.add_argument(
        "--output",
        type=Path,
        default=OUT / "DFT_STUDIO_ACT_I_SHOT_1_4_GIBBS_1080p24.mp4",
    )
    args = parser.parse_args()
    if args.assemble:
        print(json.dumps(assemble(args.output), indent=2))
        return
    shot = GibbsPhenomenonShot()
    errors = shot.validate_configuration()
    if errors:
        raise RuntimeError("Shot preflight failed: " + "; ".join(errors))
    if args.chunk_index is not None:
        start = args.chunk_index * 48
        end = min(start + 48, TOTAL_FRAMES)
    else:
        start = 0 if args.start_frame is None else args.start_frame
        end = TOTAL_FRAMES if args.end_frame is None else args.end_frame
    chunk_path = OUT / f"shot_1_4_chunk_{start:04d}_{end:04d}.mp4"
    render_chunk(shot, start, end, chunk_path)


if __name__ == "__main__":
    main()
