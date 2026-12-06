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
from dft_studio.cinema.models import FrameContext, ShotSpec, TimeRange
from dft_studio.cinema.typography import (
    EquationSpec,
    FrameCompositor,
    MathematicalGutter,
    TypographyPanelSpec,
)
from dft_studio.mathematics.dirichlet import DirichletSquareWave

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs"
QA = ROOT / "qa"
AUDIO = ROOT / "audio"
for folder in (OUT, QA, AUDIO):
    folder.mkdir(parents=True, exist_ok=True)

WIDTH, HEIGHT, FPS = 1920, 1080, 24
DURATION = 28.0
TOTAL_FRAMES = round(DURATION * FPS)
PANEL_WIDTH = 640
SEPARATOR = 12
FIELD_CENTER = (1288.0, 530.0)

FONT_PATH = findfont(FontProperties(family="STIXGeneral"))
FONT_SMALL = ImageFont.truetype(FONT_PATH, 21)
FONT_TINY = ImageFont.truetype(FONT_PATH, 17)


def smoothstep(value: float) -> float:
    x = float(np.clip(value, 0.0, 1.0))
    return x * x * (3.0 - 2.0 * x)


def diverging_color(value: float, opacity: float = 1.0) -> tuple[int, int, int, int]:
    """Signed real amplitude: blue for negative, neutral at zero, amber positive."""
    v = float(np.clip(value / 1.22, -1.0, 1.0))
    neutral = np.array([26.0, 36.0, 49.0])
    negative = np.array([43.0, 147.0, 220.0])
    positive = np.array([255.0, 157.0, 61.0])
    target = negative if v < 0 else positive
    rgb = neutral + abs(v) ** 0.72 * (target - neutral)
    rgb = np.rint(np.clip(rgb, 0, 255)).astype(int)
    return int(rgb[0]), int(rgb[1]), int(rgb[2]), int(255 * opacity)


def normalize(vector: np.ndarray) -> np.ndarray:
    norm = float(np.linalg.norm(vector))
    if norm <= 1e-12:
        raise ValueError("Camera basis contains a zero-length vector.")
    return vector / norm


class DirichletSurfaceLayer:
    """3D convergence field: Fourier partial sum versus angle and harmonic order."""

    def __init__(self, model: DirichletSquareWave, max_order: int = 63, samples: int = 161):
        self.model = model
        self.orders = np.arange(1, max_order + 1, 2, dtype=int)
        self.theta = np.linspace(-np.pi, np.pi, samples, dtype=np.float64)
        self.values = np.stack(
            [model.partial_sum(self.theta, int(order)) for order in self.orders], axis=0
        )
        self.world = np.zeros((len(self.orders), samples, 3), dtype=np.float64)
        self.world[:, :, 0] = (self.theta[None, :] / np.pi) * 2.25
        self.world[:, :, 1] = np.linspace(0.0, 2.05, len(self.orders))[:, None]
        self.world[:, :, 2] = np.clip(self.values, -1.28, 1.28) * 0.88

    @staticmethod
    def camera_basis(camera_state: dict[str, object]) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        position = np.asarray(camera_state["position"], dtype=np.float64)
        target = np.asarray(camera_state["target"], dtype=np.float64)
        forward = normalize(target - position)
        world_up = np.array([0.0, 0.0, 1.0])
        right = normalize(np.cross(forward, world_up))
        camera_up = normalize(np.cross(right, forward))
        return position, right, camera_up, forward

    def project(
        self,
        points: np.ndarray,
        camera_state: dict[str, object],
        focal: float,
    ) -> tuple[np.ndarray, np.ndarray]:
        position, right, camera_up, forward = self.camera_basis(camera_state)
        relative = points.reshape(-1, 3) - position[None, :]
        depth = relative @ forward
        safe_depth = np.maximum(depth, 0.08)
        px = FIELD_CENTER[0] + focal * (relative @ right) / safe_depth
        py = FIELD_CENTER[1] - focal * (relative @ camera_up) / safe_depth
        screen = np.stack((px, py), axis=-1).reshape(points.shape[:-1] + (2,))
        return screen, depth.reshape(points.shape[:-1])

    @staticmethod
    def _ease_visible_rows(t: float, row_count: int) -> int:
        progress = smoothstep((t - 4.0) / 14.5)
        return min(row_count, max(3, 2 + int(progress * (row_count - 2))))

    def render(self, context: FrameContext) -> np.ndarray:
        image = Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))
        draw = ImageDraw.Draw(image, "RGBA")
        t = context.time_seconds
        camera_state = dict(context.camera_state)
        focal = 995.0 + 310.0 * smoothstep((t - 17.0) / 10.0)
        visible_rows = self._ease_visible_rows(t, len(self.orders))
        screen, depth = self.project(self.world[:visible_rows], camera_state, focal)

        # Sort filled quadrilateral cells by camera depth, far-to-near.
        faces: list[tuple[float, tuple[tuple[int, int], ...], tuple[int, int, int, int]]] = []
        for row in range(visible_rows - 1):
            for col in range(self.theta.size - 1):
                face_depth = float(np.mean(depth[row:row + 2, col:col + 2]))
                if face_depth <= 0.08:
                    continue
                corners = (
                    (int(screen[row, col, 0]), int(screen[row, col, 1])),
                    (int(screen[row, col + 1, 0]), int(screen[row, col + 1, 1])),
                    (int(screen[row + 1, col + 1, 0]), int(screen[row + 1, col + 1, 1])),
                    (int(screen[row + 1, col, 0]), int(screen[row + 1, col, 1])),
                )
                mean_value = float(np.mean(self.values[row:row + 2, col:col + 2]))
                faces.append((face_depth, corners, diverging_color(mean_value)))
        faces.sort(key=lambda item: item[0], reverse=True)
        for _, corners, color in faces:
            draw.polygon(corners, fill=color)

        # Fine engineering wireframe: harmonic layers and selected angular sections.
        for row in range(visible_rows):
            row_points = [tuple(map(int, p)) for p in screen[row]]
            mean_value = float(np.mean(self.values[row]))
            line_color = diverging_color(mean_value, 0.76)
            draw.line(row_points, fill=line_color, width=1, joint="curve")
        section_indices = [0, 20, 40, 60, 80, 100, 120, 140, 160]
        for col in section_indices:
            points = [tuple(map(int, screen[row, col])) for row in range(visible_rows)]
            mean_value = float(np.mean(self.values[:visible_rows, col]))
            draw.line(points, fill=diverging_color(mean_value, 0.62), width=1)

        # The jump track is exactly at the midpoint for every odd partial sum.
        jump_col = int(np.argmin(np.abs(self.theta)))
        jump_points = [tuple(map(int, screen[row, jump_col])) for row in range(visible_rows)]
        if len(jump_points) > 1:
            draw.line(jump_points, fill=(242, 246, 250, 245), width=3)

        # At theta=pi/2 the partial sums converge to +1. Highlight this path.
        continuity_col = int(np.argmin(np.abs(self.theta - np.pi / 2.0)))
        continuity_points = [
            tuple(map(int, screen[row, continuity_col])) for row in range(visible_rows)
        ]
        if len(continuity_points) > 1:
            draw.line(continuity_points, fill=(109, 222, 184, 245), width=3)

        # Piecewise limiting function is drawn as two separate one-sided branches.
        # The gap is intentional: the midpoint is shown as a distinct Fourier value.
        front_y = 0.03
        left_theta = self.theta[self.theta < -1e-8]
        right_theta = self.theta[self.theta > 1e-8]
        left_world = np.stack(
            (
                (left_theta / np.pi) * 2.25,
                np.full_like(left_theta, front_y),
                np.full_like(left_theta, -self.model.amplitude * 0.88),
            ),
            axis=-1,
        )
        right_world = np.stack(
            (
                (right_theta / np.pi) * 2.25,
                np.full_like(right_theta, front_y),
                np.full_like(right_theta, self.model.amplitude * 0.88),
            ),
            axis=-1,
        )
        left_screen, _ = self.project(left_world, camera_state, focal)
        right_screen, _ = self.project(right_world, camera_state, focal)
        draw.line(
            [tuple(map(int, p)) for p in left_screen],
            fill=(231, 239, 248, 225),
            width=2,
        )
        draw.line(
            [tuple(map(int, p)) for p in right_screen],
            fill=(231, 239, 248, 225),
            width=2,
        )

        # Explicit one-sided limits and exact midpoint at the jump.
        jump_world = np.array(
            [
                [0.0, front_y, -self.model.amplitude * 0.88],
                [0.0, front_y, 0.0],
                [0.0, front_y, self.model.amplitude * 0.88],
            ],
            dtype=np.float64,
        )
        jump_screen, _ = self.project(jump_world, camera_state, focal)
        lower, middle, upper = [tuple(map(int, point)) for point in jump_screen]
        alpha_jump = int(255 * smoothstep((t - 18.0) / 3.0))
        if alpha_jump > 0:
            draw.line((lower, upper), fill=(246, 196, 111, alpha_jump), width=3)
            radius = 8
            draw.ellipse(
                (
                    middle[0] - radius,
                    middle[1] - radius,
                    middle[0] + radius,
                    middle[1] + radius,
                ),
                fill=(250, 250, 255, alpha_jump),
            )

        # Axis vectors remain thin and subordinate to the mathematical field.
        axis_origin_world = np.array(
            [[0.0, 0.0, -1.18], [2.5, 0.0, -1.18], [0.0, 2.22, -1.18]]
        )
        axis_screen, _ = self.project(axis_origin_world, camera_state, focal)
        origin, x_end, y_end = [tuple(map(int, point)) for point in axis_screen]
        draw.line((origin, x_end), fill=(133, 164, 188, 180), width=1)
        draw.line((origin, y_end), fill=(133, 164, 188, 180), width=1)

        label_alpha = int(225 * smoothstep((t - 9.0) / 1.2))
        if label_alpha:
            draw.text(
                (710, 115),
                "SUPERFICIE S_N(theta, N)",
                font=FONT_SMALL,
                fill=(171, 196, 214, label_alpha),
            )
            draw.text(
                (710, 150),
                "ALTURA = SUMA PARCIAL · COLOR = AMPLITUD CON SIGNO",
                font=FONT_TINY,
                fill=(130, 157, 179, label_alpha),
            )

        return np.asarray(image, dtype=np.uint8)


class DirichletPointwiseConvergenceShot(BaseShot):
    """Shot 1.3 as a composable scene built from domain, camera and field layer."""

    def __init__(self) -> None:
        self._spec = ShotSpec(
            shot_id="I/1.3",
            title="Condiciones de Dirichlet y convergencia puntual",
            duration_seconds=DURATION,
            fps=FPS,
            resolution=(WIDTH, HEIGHT),
            time_range=TimeRange(65.0, 65.0 + DURATION),
            source_refs=("DFT-STUDIO_Guion_Definitivo_v3.pdf:p5",),
            evidence_class="theorem_demonstration",
        )
        self.model = DirichletSquareWave()
        self.camera = KeyframedCameraRig(
            (
                CameraKeyframe(0.0, (3.15, -4.8, 2.8), (0.0, 0.88, 0.0), 36.0),
                CameraKeyframe(7.0, (2.65, -4.2, 2.35), (0.0, 0.84, 0.0), 34.0),
                CameraKeyframe(17.0, (1.75, -3.75, 1.85), (0.0, 0.82, 0.0), 32.0),
                # Pull back after the convergence close-up; keep the complete field
                # inside the active viewport at the final frame.
                CameraKeyframe(24.0, (1.80, -4.40, 2.20), (0.0, 0.78, 0.0), 35.0),
                CameraKeyframe(28.0, (2.40, -5.30, 3.00), (0.0, 0.85, 0.0), 37.0),
            )
        )
        self.layer = DirichletSurfaceLayer(self.model)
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
        limits = self.model.limits_at_zero()
        if not np.isclose(limits.midpoint, 0.0):
            return ("Square-wave jump midpoint is not zero.",)
        test_points = np.linspace(-np.pi, np.pi, 257)
        if not np.all(np.isfinite(self.model.partial_sum(test_points, 63))):
            return ("Dirichlet partial sum contains non-finite values.",)
        return ()

    @staticmethod
    def _build_panels() -> tuple[Image.Image, ...]:
        gutter = MathematicalGutter()
        specs = (
            TypographyPanelSpec(
                label="CONDICIONES DE DIRICHLET",
                equations=(
                    EquationSpec(r"f\\in L^1(-\\pi,\\pi)", 25),
                    EquationSpec(r"\\operatorname{Var}_{[-\\pi,\\pi]}(f)<\\infty", 20),
                    EquationSpec(r"S_N(\\theta)=\\sum_{|n|\\leq N}c_ne^{in\\theta}", 19),
                ),
                notes=("Función periódica a trozos.", "Variación acotada en un periodo."),
            ),
            TypographyPanelSpec(
                label="LÍMITES LATERALES EN EL SALTO",
                equations=(
                    EquationSpec(r"f(\\theta_0^-)=-1", 25),
                    EquationSpec(r"f(\\theta_0^+)=+1", 25),
                    EquationSpec(r"S(\\theta_0)=\\frac{f^-+f^+}{2}=0", 22),
                ),
                notes=("La serie toma el promedio aritmético.",),
            ),
            TypographyPanelSpec(
                label="CONVERGENCIA PUNTUAL",
                equations=(
                    EquationSpec(r"S_N(\\theta)\\longrightarrow f(\\theta)", 24),
                    EquationSpec(r"\\theta=\\pi/2:\\quad S_N\\to 1", 21),
                    EquationSpec(r"\\theta=0:\\quad S_N\\to 0", 21),
                ),
                notes=("Continuidad: valor exacto.", "Salto: promedio de límites."),
            ),
            TypographyPanelSpec(
                label="TEOREMA DE DIRICHLET",
                equations=(
                    EquationSpec(r"\\lim_{N\\to\\infty}S_N(\\theta_0)", 23),
                    EquationSpec(
                        r"=\\frac{1}{2}\\left[f(\\theta_0^-)+f(\\theta_0^+)\\right]",
                        19,
                    ),
                ),
                notes=("Convergencia puntual, no uniforme.", "El sobrepico se estudiará en Gibbs."),
            ),
        )
        return tuple(gutter.build(spec) for spec in specs)

    def panel_at(self, t: float) -> Image.Image:
        if t < 7.0:
            index, alpha = 0, 0.0
        elif t < 17.0:
            index, alpha = 1, smoothstep((t - 6.3) / 1.0)
        elif t < 23.0:
            index, alpha = 2, smoothstep((t - 16.3) / 1.0)
        else:
            index, alpha = 3, smoothstep((t - 22.3) / 1.0)
        if index == 0:
            return self.panels[0]
        return Image.blend(self.panels[index - 1], self.panels[index], alpha)

    def frame(self, frame_index: int) -> np.ndarray:
        t = frame_index / FPS
        camera_state = self.camera.sample(t)
        context = FrameContext(
            frame_index=frame_index,
            time_seconds=t,
            fps=FPS,
            resolution=(WIDTH, HEIGHT),
            camera_state=camera_state,
        )
        self.update(context)
        image = self.layer.render(context)
        return self.compositor.compose(
            image,
            self.panel_at(t),
            f"t={t:05.2f} s   N_max=63   salto=2   variación total=4",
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
    stereo = motif.render(65.0, DURATION, sample_rate).astype(np.float64)
    samples = np.arange(stereo.shape[0], dtype=np.float64) / sample_rate

    for cue_time, frequency, amplitude in (
        (5.8, 164.8, 0.0030),
        (18.6, 220.0, 0.0035),
        (22.1, 329.6, 0.0022),
    ):
        relative = samples - cue_time
        envelope = np.where(
            relative >= 0.0,
            np.exp(-np.maximum(relative, 0.0) * 3.5),
            0.0,
        )
        tone = amplitude * envelope * np.sin(
            2.0 * np.pi * frequency * np.maximum(relative, 0.0)
        )
        stereo[:, 0] += tone
        stereo[:, 1] += tone * 0.985

    pcm = (np.clip(stereo, -1.0, 1.0) * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())


def render_chunk(
    shot: DirichletPointwiseConvergenceShot,
    start: int,
    end: int,
    path: Path,
) -> None:
    command = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{WIDTH}x{HEIGHT}",
        "-r",
        str(FPS),
        "-i",
        "pipe:0",
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        "-g",
        "48",
        "-sc_threshold",
        "0",
        "-movflags",
        "+faststart",
        str(path),
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.Popen(command, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    samples: list[tuple[int, np.ndarray]] = []
    started = time.time()
    try:
        for frame_index in range(start, end):
            frame = shot.frame(frame_index)
            proc.stdin.write(frame.tobytes())
            if frame_index in {start, (start + end) // 2, end - 1}:
                samples.append((frame_index, frame.copy()))
        proc.stdin.close()
        exit_code = proc.wait()
        if exit_code:
            raise RuntimeError(f"FFmpeg exited with code {exit_code} for {path.name}.")
    finally:
        if proc.poll() is None:
            proc.kill()
    for index, frame in samples:
        Image.fromarray(frame).save(QA / f"SHOT_1_3_FRAME_{index:04d}.jpg", quality=94)
    print(
        json.dumps(
            {
                "chunk": str(path),
                "frames": end - start,
                "elapsed_s": round(time.time() - started, 2),
            }
        )
    )


def assemble(output: Path) -> dict[str, object]:
    chunks = sorted(OUT.glob("shot_1_3_chunk_*.mp4"))
    expected = math.ceil(TOTAL_FRAMES / 48)
    if len(chunks) != expected:
        raise RuntimeError(f"Expected {expected} chunks; found {len(chunks)}.")
    concat_file = OUT / "shot_1_3_concat.txt"
    concat_file.write_text(
        "".join(f"file '{chunk.as_posix()}'\\n" for chunk in chunks),
        encoding="utf-8",
    )
    score = AUDIO / "DFT_STUDIO_ACT_I_SHOT_1_3_SCORE.wav"
    build_audio(score)
    command = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(concat_file),
        "-i",
        str(score),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-shortest",
        "-movflags",
        "+faststart",
        str(output),
    ]
    subprocess.run(command, check=True)
    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration,size:stream=codec_name,codec_type,width,height,r_frame_rate,nb_frames,sample_rate,channels",
            "-of",
            "json",
            str(output),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    metadata = json.loads(probe.stdout)
    (QA / "SHOT_1_3_FINAL_PROBE.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(output), "-f", "null", "-"],
        check=True,
    )
    (QA / "SHOT_1_3_FULL_DECODE.log").write_text(
        "FFmpeg full decode: PASS\\n", encoding="utf-8"
    )
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render DFT-STUDIO Act I Shot 1.3"
    )
    parser.add_argument("--start-frame", type=int, default=None)
    parser.add_argument("--end-frame", type=int, default=None)
    parser.add_argument("--chunk-index", type=int, default=None)
    parser.add_argument("--assemble", action="store_true")
    parser.add_argument(
        "--output",
        type=Path,
        default=OUT / "DFT_STUDIO_ACT_I_SHOT_1_3_DIRICHLET_1080p24.mp4",
    )
    args = parser.parse_args()

    if args.assemble:
        print(json.dumps(assemble(args.output), indent=2))
        return

    shot = DirichletPointwiseConvergenceShot()
    errors = shot.validate_configuration()
    if errors:
        raise RuntimeError("Shot validation failed: " + "; ".join(errors))

    if args.chunk_index is not None:
        start = args.chunk_index * 48
        end = min(start + 48, TOTAL_FRAMES)
    else:
        start = 0 if args.start_frame is None else args.start_frame
        end = TOTAL_FRAMES if args.end_frame is None else args.end_frame
    if not 0 <= start < end <= TOTAL_FRAMES:
        raise ValueError("Invalid frame interval.")
    chunk_path = OUT / f"shot_1_3_chunk_{start:04d}_{end:04d}.mp4"
    render_chunk(shot, start, end, chunk_path)


if __name__ == "__main__":
    main()
