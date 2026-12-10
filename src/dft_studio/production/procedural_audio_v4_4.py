from __future__ import annotations

import argparse
import json
import math
import wave
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from dft_studio.production.sonification_v4_4 import (
    load_approved_scene_durations,
)

FloatArray = NDArray[np.float64]
SAMPLE_RATE_HZ = 48_000
BIT_DEPTH = 24
CHANNELS = 2
SCENE_IDS = tuple(f"SC{index:02d}" for index in range(1, 13))

# These pitches and levels are original sound-design controls, not source data.
SCENE_ROOT_HZ = np.array(
    [55.0, 65.406, 73.416, 82.407, 98.0, 110.0, 123.471, 110.0, 98.0, 82.407, 73.416, 65.406],
    dtype=np.float64,
)
PARTIAL_RATIOS = np.array([1.0, 1.5, 2.0, 2.5], dtype=np.float64)
PARTIAL_GAINS = np.array([0.18, 0.10, 0.06, 0.03], dtype=np.float64)


def _validate_scene_durations(scene_durations: dict[str, float]) -> FloatArray:
    if tuple(scene_durations) != SCENE_IDS:
        raise ValueError("Scene durations must be ordered SC01-SC12.")
    durations = np.asarray(list(scene_durations.values()), dtype=np.float64)
    if (
        not np.all(np.isfinite(durations))
        or np.any(durations <= 0.0)
        or not math.isclose(float(np.sum(durations)), 3096.0, abs_tol=1.0 / 60.0)
    ):
        raise ValueError("Approved scene durations must total exactly 3096 seconds.")
    return durations


def _music_phase_starts(
    scene_durations: FloatArray,
    transition_seconds: float,
) -> tuple[FloatArray, FloatArray, FloatArray]:
    phase_starts = np.zeros((len(PARTIAL_RATIOS), len(SCENE_IDS)), dtype=np.float64)
    frequencies_start = np.zeros_like(phase_starts)
    frequencies_end = np.zeros_like(phase_starts)
    accumulated_cycles = np.zeros(len(PARTIAL_RATIOS), dtype=np.float64)

    for scene_index, duration in enumerate(scene_durations):
        next_index = (scene_index + 1) % len(SCENE_IDS)
        start = SCENE_ROOT_HZ[scene_index] * PARTIAL_RATIOS
        end = SCENE_ROOT_HZ[next_index] * PARTIAL_RATIOS
        transition = min(transition_seconds, float(duration))
        phase_starts[:, scene_index] = accumulated_cycles
        frequencies_start[:, scene_index] = start
        frequencies_end[:, scene_index] = end

        constant_duration = float(duration) - transition
        accumulated_cycles += (
            start * constant_duration
            + transition * 0.5 * (start + end)
        )
    return phase_starts, frequencies_start, frequencies_end


def synthesize_music_chunk(
    start_frame: int,
    frame_count: int,
    scene_durations: dict[str, float],
    *,
    sample_rate_hz: int = SAMPLE_RATE_HZ,
    transition_seconds: float = 10.0,
) -> FloatArray:
    """Synthesize a phase-continuous original ambient score at absolute time."""
    if start_frame < 0 or frame_count <= 0:
        raise ValueError("start_frame must be non-negative and frame_count positive.")
    if sample_rate_hz < 8_000 or transition_seconds <= 0.0:
        raise ValueError("Invalid sample rate or transition duration.")

    durations = _validate_scene_durations(scene_durations)
    starts = np.concatenate(([0.0], np.cumsum(durations)[:-1]))
    ends = np.cumsum(durations)
    phase_starts, frequencies_start, frequencies_end = _music_phase_starts(
        durations,
        transition_seconds,
    )

    frame_indices = start_frame + np.arange(frame_count, dtype=np.int64)
    times = frame_indices.astype(np.float64) / sample_rate_hz
    scene_indices = np.searchsorted(ends, times, side="right")
    scene_indices = np.clip(scene_indices, 0, len(SCENE_IDS) - 1)

    mono = np.zeros(frame_count, dtype=np.float64)
    for scene_index in np.unique(scene_indices):
        mask = scene_indices == scene_index
        local_time = times[mask] - starts[scene_index]
        duration = float(durations[scene_index])
        transition = min(transition_seconds, duration)
        constant_duration = duration - transition
        transition_elapsed = np.clip(local_time - constant_duration, 0.0, transition)
        mix_progress = transition_elapsed / transition
        current_frequencies = frequencies_start[:, scene_index]
        next_frequencies = frequencies_end[:, scene_index]

        local_signal = np.zeros(local_time.size, dtype=np.float64)
        constant_mask = local_time <= constant_duration
        transition_mask = ~constant_mask

        for partial_index, gain in enumerate(PARTIAL_GAINS):
            frequency_start = current_frequencies[partial_index]
            frequency_end = next_frequencies[partial_index]
            cycles = np.empty(local_time.size, dtype=np.float64)

            cycles[constant_mask] = (
                phase_starts[partial_index, scene_index]
                + frequency_start * local_time[constant_mask]
            )
            if np.any(transition_mask):
                elapsed = transition_elapsed[transition_mask]
                progress = mix_progress[transition_mask]
                integral_curve = (
                    progress**3 - 0.5 * progress**4
                ) * transition
                cycles[transition_mask] = (
                    phase_starts[partial_index, scene_index]
                    + frequency_start * constant_duration
                    + frequency_start * elapsed
                    + (frequency_end - frequency_start) * integral_curve
                )

            local_signal += gain * np.sin(2.0 * np.pi * cycles)

        mono[mask] = local_signal

    fade_in = np.clip(times / 4.0, 0.0, 1.0)
    fade_out = np.clip((float(np.sum(durations)) - times) / 4.0, 0.0, 1.0)
    slow_envelope = 0.88 + 0.12 * np.sin(2.0 * np.pi * 0.025 * times)
    signal = mono * np.minimum(fade_in, fade_out) * slow_envelope
    pan = 0.12 * np.sin(2.0 * np.pi * 0.003 * times)
    stereo = np.column_stack(
        (signal * (0.90 - pan), signal * (0.90 + pan))
    )
    return np.clip(stereo, -0.95, 0.95)


def synthesize_ambience_chunk(
    start_frame: int,
    frame_count: int,
    *,
    sample_rate_hz: int = SAMPLE_RATE_HZ,
    seed: int = 4404,
) -> FloatArray:
    """Synthesize a continuous, low-level inharmonic air-bed from programme time."""
    if start_frame < 0 or frame_count <= 0 or sample_rate_hz < 8_000:
        raise ValueError("Invalid ambience chunk parameters.")

    times = (
        start_frame + np.arange(frame_count, dtype=np.int64)
    ).astype(np.float64) / sample_rate_hz
    frequencies = np.array(
        [37.1, 53.7, 79.3, 113.9, 167.2, 239.3, 337.7, 463.1],
        dtype=np.float64,
    )
    gains = np.array(
        [0.0060, 0.0045, 0.0036, 0.0030, 0.0024, 0.0019, 0.0014, 0.0010],
        dtype=np.float64,
    )
    phases = np.arange(frequencies.size, dtype=np.float64) * 1.61803398875
    texture = np.zeros(frame_count, dtype=np.float64)
    for frequency, gain, phase in zip(frequencies, gains, phases, strict=True):
        texture += gain * np.sin(2.0 * np.pi * frequency * times + phase)

    slow_air = 0.82 + 0.12 * np.sin(2.0 * np.pi * 0.011 * times + seed * 0.001)
    left = texture * slow_air
    right = texture * (
        slow_air + 0.06 * np.sin(2.0 * np.pi * 0.007 * times + 0.7)
    )
    fade_in = np.clip(times / 3.0, 0.0, 1.0)
    fade_out = np.clip((3096.0 - times) / 3.0, 0.0, 1.0)
    fade = np.minimum(fade_in, fade_out)
    return np.clip(np.column_stack((left * fade, right * fade)), -0.95, 0.95)


def pcm24_bytes(stereo: FloatArray) -> bytes:
    samples = np.asarray(stereo, dtype=np.float64)
    if samples.ndim != 2 or samples.shape[1] != CHANNELS:
        raise ValueError("PCM24 input must be an N x 2 stereo array.")
    if not np.all(np.isfinite(samples)):
        raise ValueError("Audio samples must be finite.")
    integer = np.rint(
        np.clip(samples, -1.0, 1.0 - 1.0 / 8_388_608.0) * 8_388_607.0
    ).astype(np.int32)
    unsigned = integer.reshape(-1).view(np.uint32)
    packed = np.empty((integer.size, 3), dtype=np.uint8)
    packed[:, 0] = unsigned & 0xFF
    packed[:, 1] = (unsigned >> 8) & 0xFF
    packed[:, 2] = (unsigned >> 16) & 0xFF
    return packed.tobytes()


def render_procedural_stems(
    output_dir: Path,
    scene_durations: dict[str, float],
    *,
    sample_rate_hz: int = SAMPLE_RATE_HZ,
    chunk_seconds: float = 2.0,
) -> dict[str, Any]:
    durations = _validate_scene_durations(scene_durations)
    if sample_rate_hz < 8_000 or chunk_seconds <= 0.0:
        raise ValueError("Invalid sample rate or chunk duration.")
    total_duration = float(np.sum(durations))
    total_frames = int(round(total_duration * sample_rate_hz))
    chunk_frames = max(1, int(round(chunk_seconds * sample_rate_hz)))
    output_dir.mkdir(parents=True, exist_ok=True)

    music_path = output_dir / "V4_4_MUSIC_MASTER.wav"
    ambience_path = output_dir / "V4_4_AMBIENCE_MASTER.wav"
    written_frames = 0

    with wave.open(str(music_path), "wb") as music, wave.open(
        str(ambience_path), "wb"
    ) as ambience:
        for output in (music, ambience):
            output.setnchannels(CHANNELS)
            output.setsampwidth(BIT_DEPTH // 8)
            output.setframerate(sample_rate_hz)

        for start_frame in range(0, total_frames, chunk_frames):
            count = min(chunk_frames, total_frames - start_frame)
            music_chunk = synthesize_music_chunk(
                start_frame,
                count,
                scene_durations,
                sample_rate_hz=sample_rate_hz,
            )
            ambience_chunk = synthesize_ambience_chunk(
                start_frame,
                count,
                sample_rate_hz=sample_rate_hz,
            )
            music.writeframesraw(pcm24_bytes(music_chunk))
            ambience.writeframesraw(pcm24_bytes(ambience_chunk))
            written_frames += count

    manifest = {
        "schema_version": "1.0.0",
        "project": "DFT-STUDIO V4.4",
        "programme_duration_seconds": round(total_duration, 6),
        "sample_rate_hz": sample_rate_hz,
        "bit_depth": BIT_DEPTH,
        "channels": CHANNELS,
        "frames_written": written_frames,
        "chunk_seconds": chunk_seconds,
        "stems": {
            "music": music_path.name,
            "ambience": ambience_path.name,
        },
        "sound_design_provenance": {
            "music": (
                "Original procedural harmonic score with analytically integrated "
                "phase and 10-second scene transition interpolation."
            ),
            "ambience": (
                "Original low-level inharmonic air-bed generated from absolute "
                "programme time."
            ),
            "note": (
                "Frequencies and gains are sound-design parameters, not measured "
                "scientific data from the source PDF."
            ),
        },
        "final_mix": False,
    }
    (output_dir / "procedural_audio_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render continuous original music and ambience beds from the approved V4.4 EDL."
    )
    parser.add_argument(
        "--edl",
        type=Path,
        default=Path("production/manifests/approved_edl_v4_4.json"),
    )
    parser.add_argument(
        "--timeline",
        type=Path,
        default=Path("production/manifests/timeline_v4_4_draft.json"),
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs/v4_4_full_production/audio"),
    )
    parser.add_argument("--sample-rate-hz", type=int, default=SAMPLE_RATE_HZ)
    parser.add_argument("--chunk-seconds", type=float, default=2.0)
    args = parser.parse_args()

    scene_durations = load_approved_scene_durations(
        args.edl,
        timeline_path=args.timeline,
    )
    manifest = render_procedural_stems(
        args.output_dir,
        scene_durations,
        sample_rate_hz=args.sample_rate_hz,
        chunk_seconds=args.chunk_seconds,
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
