"""Generate a restrained, mathematically linked sonification for the discovery film.

The audible register is an explicitly documented frequency mapping, not a claim that
ultrasonic/optical frequencies are directly audible. The score uses the same scene
boundaries and duration scale as the picture master.
"""
from __future__ import annotations

import argparse
import json
import wave
from pathlib import Path

import numpy as np

SAMPLE_RATE = 48_000
CHUNK_SECONDS = 2.0
FADE_SECONDS = 0.35
SCENE_NAMES = (
    "S01", "S02", "S03", "S04", "S05", "S06",
    "S07", "S08", "S09", "S10", "S11", "S12",
)


def scene_signal(scene_id: str, t: np.ndarray, duration: float) -> tuple[np.ndarray, np.ndarray]:
    """Return stereo samples for one scene using its mathematical sound motif."""
    safe_duration = max(duration, 1e-9)
    u = np.clip(t / safe_duration, 0.0, 1.0)
    tau = np.maximum(t, 0.0)
    two_pi = 2.0 * np.pi

    if scene_id == "S01":
        # Harmonic reconstruction: successively richer partials.
        signal = sum(
            amplitude * np.sin(two_pi * frequency * tau + phase)
            for frequency, amplitude, phase in (
                (110.0, 0.26, 0.0),
                (330.0, 0.16, 0.7),
                (550.0, 0.10, 1.4),
                (770.0, 0.055, 2.0),
            )
        )
        pan = 0.48 * np.sin(two_pi * 0.08 * tau)
    elif scene_id == "S02":
        # A finite odd-harmonic Fourier series gradually exposes its Gibbs-rich edge.
        signal = np.zeros_like(tau)
        for index, harmonic in enumerate((1, 3, 5, 7, 9, 11, 13)):
            onset = index / 7.0
            activation = np.clip((u - onset) * 10.0, 0.0, 1.0)
            signal += (0.34 / harmonic) * activation * np.sin(
                two_pi * 110.0 * harmonic * tau
            )
        pan = 0.0
    elif scene_id == "S03":
        # Two complex poles become an audible beat pair; phase controls stereo width.
        phase_a = two_pi * (220.0 * tau)
        phase_b = two_pi * (247.0 * tau) + 0.6
        signal = 0.19 * np.sin(phase_a) + 0.15 * np.sin(phase_b)
        pan = 0.52 * np.sin(0.5 * (phase_a - phase_b))
    elif scene_id == "S04":
        # Electric and magnetic resonances approach, cross, then separate.
        f_e = 170.0 + 150.0 * u
        f_m = 310.0 - 70.0 * u
        phase_e = two_pi * (170.0 * tau + 75.0 * tau * u)
        phase_m = two_pi * (310.0 * tau - 35.0 * tau * u)
        signal = 0.16 * np.sin(phase_e) + 0.15 * np.sin(phase_m)
        pan = np.clip((f_e - f_m) / 220.0, -0.55, 0.55)
    elif scene_id == "S05":
        # Narrow-band concentration: adjacent modes are suppressed away from the centre.
        window = np.exp(-0.5 * ((u - 0.5) / 0.22) ** 2)
        signal = window * (
            0.22 * np.sin(two_pi * 220.0 * tau)
            + 0.055 * np.sin(two_pi * 236.0 * tau + 0.3)
        )
        pan = 0.22 * np.sin(two_pi * 0.12 * tau)
    elif scene_id == "S06":
        # DFT bins form a stable chord; the STFT cut becomes an exponential pitch sweep.
        chord = (
            0.18 * np.sin(two_pi * 110.0 * tau)
            + 0.14 * np.sin(two_pi * 220.0 * tau + np.pi / 4.0)
            + 0.10 * np.sin(two_pi * 330.0 * tau + np.pi / 2.0)
            + 0.07 * np.sin(two_pi * 440.0 * tau + 3.0 * np.pi / 4.0)
        )
        sweep_start = 0.687 * safe_duration
        sweep_duration = 0.073 * safe_duration
        sweep_elapsed = np.maximum(tau - sweep_start, 0.0)
        sweep_progress = np.clip(sweep_elapsed / sweep_duration, 0.0, 1.0)
        log_sweep_cycles = (
            220.0
            * sweep_duration
            / np.log(2.0)
            * (np.power(2.0, sweep_progress) - 1.0)
        )
        cycles_at_octave = 220.0 * sweep_duration / np.log(2.0)
        steady_cycles = cycles_at_octave + 440.0 * np.maximum(
            sweep_elapsed - sweep_duration, 0.0
        )
        chirp_cycles = np.where(
            sweep_elapsed <= sweep_duration,
            log_sweep_cycles,
            steady_cycles,
        )
        chirp = 0.19 * np.sin(two_pi * chirp_cycles)
        chirp += 0.045 * np.sin(2.0 * two_pi * chirp_cycles + 0.3)
        transition = np.clip(
            (u - 0.65) / 0.04,
            0.0,
            1.0,
        )
        transition = transition * transition * (3.0 - 2.0 * transition)
        signal = (1.0 - transition) * chord + transition * chirp
        pan = 0.28 * np.sin(two_pi * 0.035 * tau)
    elif scene_id == "S07":
        # MAF response is sonified as a swept carrier weighted by |H(e^jw)|.
        phase_cycles = 80.0 * safe_duration * (
            np.power(2.0, 3.4 * u) - 1.0
        ) / (3.4 * np.log(2.0))
        phase = two_pi * phase_cycles
        omega = np.pi * u
        length = 10.0
        denominator = np.maximum(np.abs(np.sin(omega / 2.0)), 1e-9)
        response = np.abs(np.sin(length * omega / 2.0) / (length * denominator))
        response = np.where(omega <= 1e-6, 1.0, response)
        response = np.clip(response, 0.0, 1.0)
        signal = 0.29 * response * np.sin(phase)
        pan = 0.0
    elif scene_id == "S08":
        # A quadrature pair: left/right channels carry a phase-offset Stokes pair.
        left = 0.19 * np.cos(two_pi * 220.0 * tau)
        right = 0.19 * np.sin(two_pi * 220.0 * tau)
        modulation = 0.55 + 0.45 * np.sin(two_pi * 0.07 * tau) ** 2
        left *= modulation
        right *= modulation
        return left, right
    elif scene_id == "S09":
        # Discrete graph modes: nonuniform eigenphases become a measured chord.
        signal = sum(
            amplitude * np.sin(two_pi * frequency * tau + phase)
            for frequency, amplitude, phase in (
                (146.8, 0.18, 0.0),
                (196.0, 0.13, 0.9),
                (293.7, 0.09, 1.8),
                (392.0, 0.055, 2.4),
            )
        )
        pan = 0.35 * np.sin(two_pi * 0.05 * tau)
    elif scene_id == "S10":
        # Dispersive wave: a linear frequency sweep corresponds to evolving wavenumber.
        phase = two_pi * (110.0 * tau + 165.0 * tau * u)
        signal = 0.22 * np.sin(phase) + 0.06 * np.sin(2.0 * phase)
        pan = 0.25 * np.sin(two_pi * 0.09 * tau)
    elif scene_id == "S11":
        # K-space: broad radial content narrows as the central mask expands.
        attenuation = 0.25 + 0.75 * np.exp(-((u - 0.5) / 0.33) ** 2)
        signal = attenuation * sum(
            amplitude * np.sin(two_pi * frequency * tau + phase)
            for frequency, amplitude, phase in (
                (110.0, 0.14, 0.0),
                (165.0, 0.12, 0.6),
                (275.0, 0.095, 1.1),
                (440.0, 0.065, 1.9),
                (660.0, 0.035, 2.5),
            )
        )
        pan = 0.18 * np.sin(two_pi * 0.06 * tau)
    else:
        # Time-frequency uncertainty: a Gaussian-windowed chirp contracts and expands.
        phase = two_pi * (660.0 * tau - 220.0 * tau * u)
        envelope = np.exp(-0.5 * ((u - 0.5) / 0.31) ** 2)
        signal = 0.25 * envelope * np.sin(phase)
        pan = 0.0

    # Equal-power panning preserves perceived energy during stereo movement.
    pan = np.asarray(pan)
    left = signal * np.sqrt(np.clip(0.5 * (1.0 - pan), 0.0, 1.0))
    right = signal * np.sqrt(np.clip(0.5 * (1.0 + pan), 0.0, 1.0))
    return left, right


def write_score(manifest_path: Path, output_path: Path, preview: bool) -> dict[str, object]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    scale = (
        float(manifest["render_profiles"]["preview"]["duration_scale"])
        if preview
        else float(manifest["render_profiles"]["production"]["duration_scale"])
    )
    durations = [
        float(scene["duration_seconds"]) * scale for scene in manifest["scenes"]
    ]
    if len(durations) != len(SCENE_NAMES):
        raise ValueError("The sonification score expects the twelve-scene manifest.")
    scene_ids = [str(scene["id"]) for scene in manifest["scenes"]]
    if scene_ids != list(SCENE_NAMES):
        raise ValueError(
            f"Unexpected scene order for sonification: {scene_ids!r}."
        )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    total_frames = 0
    scene_summaries = []
    with wave.open(str(output_path), "wb") as handle:
        handle.setnchannels(2)
        handle.setsampwidth(2)
        handle.setframerate(SAMPLE_RATE)
        for scene, duration in zip(manifest["scenes"], durations, strict=True):
            scene_id = str(scene["id"])
            scene_frames = int(round(duration * SAMPLE_RATE))
            scene_summaries.append(
                {"scene_id": scene_id, "duration_seconds": duration}
            )
            for start in range(0, scene_frames, int(CHUNK_SECONDS * SAMPLE_RATE)):
                count = min(int(CHUNK_SECONDS * SAMPLE_RATE), scene_frames - start)
                frame_index = np.arange(start, start + count, dtype=np.float64)
                times = frame_index / SAMPLE_RATE
                left, right = scene_signal(scene_id, times, duration)
                fade_frames = max(1, int(FADE_SECONDS * SAMPLE_RATE))
                fade_in = np.clip(frame_index / fade_frames, 0.0, 1.0)
                fade_out = np.clip((scene_frames - 1 - frame_index) / fade_frames, 0.0, 1.0)
                envelope = np.minimum(fade_in, fade_out)
                stereo = np.column_stack((left * envelope, right * envelope))
                stereo = np.tanh(stereo * 1.45) * 0.24
                pcm = np.asarray(np.clip(stereo, -1.0, 1.0) * 32767.0, dtype="<i2")
                handle.writeframesraw(pcm.tobytes())
                total_frames += count
    return {
        "sample_rate_hz": SAMPLE_RATE,
        "channels": 2,
        "duration_seconds": total_frames / SAMPLE_RATE,
        "scene_motifs": scene_summaries,
        "mapping": "audible sonification of normalized Fourier/complex-domain structures",
        "voiceover": "not included; narration and dialogue remain separate",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    report = write_score(args.manifest, args.output, args.preview)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
