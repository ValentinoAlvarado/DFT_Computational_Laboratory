from __future__ import annotations

import json
import math
import wave
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]
ComplexArray = NDArray[np.complex128]

SAMPLE_RATE_HZ = 48_000
BIT_DEPTH = 24
CHANNELS = 2
AUDIBLE_MIN_HZ = 20.0
AUDIBLE_MAX_HZ = 20_000.0
OUTPUT_GAIN = 0.34
QUADRATURE_SIDE_GAIN = 0.15
DEFAULT_CHUNK_SECONDS = 2.0


def logarithmic_frequency(
    progress: NDArray[np.floating] | float,
    *,
    f_min_hz: float = AUDIBLE_MIN_HZ,
    f_max_hz: float = AUDIBLE_MAX_HZ,
) -> FloatArray:
    """Map normalized progress monotonically onto an audible logarithmic Hz axis."""
    u = np.asarray(progress, dtype=np.float64)
    if not np.all(np.isfinite(u)):
        raise ValueError("progress must be finite.")
    if f_min_hz <= 0 or f_max_hz <= f_min_hz:
        raise ValueError("Frequency limits must satisfy 0 < f_min_hz < f_max_hz.")
    return f_min_hz * np.exp(np.clip(u, 0.0, 1.0) * math.log(f_max_hz / f_min_hz))


def exponential_phase(
    time_seconds: NDArray[np.floating],
    instantaneous_frequency_hz: NDArray[np.floating],
    *,
    phase0_rad: float = 0.0,
) -> FloatArray:
    """Integrate instantaneous frequency: phi(t)=phi0+2*pi*integral(f(t)dt)."""
    t = np.asarray(time_seconds, dtype=np.float64)
    f = np.asarray(instantaneous_frequency_hz, dtype=np.float64)
    if t.ndim != 1 or f.shape != t.shape or t.size == 0:
        raise ValueError("time and frequency must be non-empty equal-length vectors.")
    if not np.all(np.isfinite(t)) or not np.all(np.isfinite(f)) or np.any(f < 0):
        raise ValueError("time/frequency values must be finite and frequency non-negative.")
    if t.size == 1:
        return np.array([phase0_rad], dtype=np.float64)
    increments = 0.5 * (f[1:] + f[:-1]) * np.diff(t)
    return np.concatenate(
        (np.array([phase0_rad]), phase0_rad + 2.0 * np.pi * np.cumsum(increments))
    )


def log_sweep_phase(
    absolute_time_seconds: NDArray[np.floating],
    total_duration_seconds: float,
    *,
    f_min_hz: float = AUDIBLE_MIN_HZ,
    f_max_hz: float = AUDIBLE_MAX_HZ,
) -> tuple[FloatArray, FloatArray]:
    """Return f(t), phi(t) for one continuous exponential sweep over S01-S12."""
    t = np.asarray(absolute_time_seconds, dtype=np.float64)
    if total_duration_seconds <= 0:
        raise ValueError("total_duration_seconds must be positive.")
    if np.any(t < 0) or np.any(t > total_duration_seconds + 1e-9):
        raise ValueError("Absolute times must lie inside the global film timeline.")
    log_ratio = math.log(f_max_hz / f_min_hz)
    rate = log_ratio / total_duration_seconds
    frequency = f_min_hz * np.exp(rate * t)
    if abs(rate) < 1e-15:
        phase = 2.0 * np.pi * f_min_hz * t
    else:
        phase = 2.0 * np.pi * f_min_hz * np.expm1(rate * t) / rate
    return frequency, phase


def fold_alias_frequency(
    input_frequency_hz: NDArray[np.floating] | float,
    sampling_frequency_hz: float,
) -> FloatArray:
    """Fold input frequency into [0, fs/2], retaining physical Hz."""
    if not np.isfinite(sampling_frequency_hz) or sampling_frequency_hz <= 0:
        raise ValueError("sampling_frequency_hz must be positive and finite.")
    f = np.asarray(input_frequency_hz, dtype=np.float64)
    return np.abs((f + sampling_frequency_hz / 2.0) % sampling_frequency_hz
                  - sampling_frequency_hz / 2.0)


def _safe_normalize(values: FloatArray) -> FloatArray:
    low = float(np.min(values))
    high = float(np.max(values))
    if high - low < 1e-12:
        return np.full_like(values, 0.5)
    return np.clip((values - low) / (high - low), 0.0, 1.0)


def _integrate_block_frequency(
    frequency_hz: FloatArray,
    sample_rate_hz: int,
    phase0_rad: float = 0.0,
) -> FloatArray:
    if frequency_hz.size == 0:
        return np.empty(0, dtype=np.float64)
    times = np.arange(frequency_hz.size, dtype=np.float64) / sample_rate_hz
    return exponential_phase(times, frequency_hz, phase0_rad=phase0_rad)


def _scene_complex_signal(
    scene_id: str,
    local_u: FloatArray,
    absolute_t: FloatArray,
    base_f_hz: FloatArray,
    base_phase_rad: FloatArray,
    sample_rate_hz: int,
) -> ComplexArray:
    """Scene-specific complex envelope driven by the PDF's mathematical variables."""
    u = np.clip(local_u, 0.0, 1.0)
    t = absolute_t
    omega_rad_s = 2.0 * np.pi * base_f_hz
    z = np.exp(1j * base_phase_rad).astype(np.complex128)

    if scene_id == "S01":
        # Heat equation: rectangular initial profile Fourier-sine coefficients,
        # with each mode decaying as exp(-alpha*n^2*tau).
        modal = np.zeros_like(u)
        for n in range(1, 10):
            coefficient = 2.0 / (n * np.pi) * (
                np.cos(n * np.pi / 3.0) - np.cos(2.0 * n * np.pi / 3.0)
            )
            modal += abs(coefficient) * np.exp(-0.22 * n * n * u)
        modal /= max(float(modal.max()), 1e-12)
        z *= 0.24 + 0.76 * modal
        for n in range(1, 7):
            coefficient = 2.0 / (n * np.pi) * (
                np.cos(n * np.pi / 3.0) - np.cos(2.0 * n * np.pi / 3.0)
            )
            f_n = float(logarithmic_frequency((n - 1) / 5.0))
            decay = np.exp(-0.22 * n * n * u)
            z += 0.055 * coefficient * decay * np.exp(1j * 2.0 * np.pi * f_n * t)

    elif scene_id == "S02":
        # Complex Fourier basis: coefficient magnitude 1/k; signed k changes phase.
        projection_residual = 0.12 + 0.16 * np.abs(np.sin(2.0 * np.pi * 3.0 * u))
        z *= 0.62 + 0.38 * np.cos(2.0 * np.pi * u) ** 2
        for k in range(1, 10):
            f_k = float(logarithmic_frequency((k - 1) / 8.0))
            theta_k = 2.0 * np.pi * f_k * t + k * 0.37
            coefficient = 0.07 / k
            z += coefficient * (np.cos(theta_k) + 1j * np.sin(theta_k))
            z += coefficient * (np.cos(-theta_k) + 1j * np.sin(-theta_k))
        z += projection_residual * np.exp(1j * (base_phase_rad + np.pi / 2.0))

    elif scene_id == "S03":
        # Gaussian time/frequency duality and first-order LTI eigenvalue response.
        sigma_u = 0.22 + 0.06 * np.sin(np.pi * u) ** 2
        gaussian = np.exp(-0.5 * ((u - 0.5) / sigma_u) ** 2)
        a_per_s = 3.0
        H = 1.0 / (a_per_s + 1j * omega_rad_s)
        z *= 0.12 + 0.88 * gaussian * np.abs(H) / max(float(np.abs(H).max()), 1e-12)
        z *= np.exp(1j * np.angle(H))
        z += 0.10 * np.exp(-0.5 * ((u - 0.5) / 0.12) ** 2) * np.exp(
            1j * (base_phase_rad + np.pi / 2.0)
        )

    elif scene_id == "S04":
        # Rational resonances: pole locations in Hz, Q factors and residue weights.
        pole_hz = np.array([220.0, 880.0, 2600.0, 7200.0, 14000.0])
        q_values = np.array([3.0, 5.0, 8.0, 12.0, 18.0])
        residues = np.array([1.0, 0.72, 0.56, 0.40, 0.28])
        response = np.zeros_like(base_f_hz, dtype=np.complex128)
        for fp, q, residue in zip(pole_hz, q_values, residues, strict=True):
            detuning = base_f_hz / fp - fp / np.maximum(base_f_hz, 1e-9)
            response += residue / (1.0 + 1j * q * detuning)
        response /= max(float(np.abs(response).max()), 1e-12)
        z *= 0.18 + 0.82 * response

    elif scene_id == "S05":
        # Sampling: exact 7 kHz -> 3 kHz alias under fs=10 kHz plus a folded sweep.
        sampling_hz = 10_000.0
        alias_hz = np.maximum(
            20.0, fold_alias_frequency(base_f_hz, sampling_hz)
        )
        alias_energy = np.clip(alias_hz / (sampling_hz / 2.0), 0.0, 1.0)
        z = (
            0.48 * np.exp(1j * base_phase_rad)
            + 0.28 * alias_energy * np.exp(1j * (base_phase_rad + np.pi / 2.0))
        )
        # The pair has equal phase at t=n/fs: exp(j*2*pi*7000*n/fs)
        # equals exp(j*2*pi*3000*n/fs) because their difference is exactly fs.
        phase_7k = 2.0 * np.pi * 7000.0 * t
        phase_3k = 2.0 * np.pi * 3000.0 * t
        z += 0.10 * np.exp(1j * phase_7k) + 0.10 * np.exp(1j * phase_3k)
        quantization_residual = 0.025 * np.sign(np.sin(2.0 * np.pi * 7000.0 * t))
        z += quantization_residual * np.exp(1j * (base_phase_rad + np.pi / 3.0))

    elif scene_id == "S06":
        # DFT bins, coefficient magnitude/phase and staged butterfly activity.
        z *= 0.30 + 0.70 * np.abs(np.sin(8.0 * np.pi * u))
        for k in range(1, 17):
            f_k = float(logarithmic_frequency((k - 1) / 15.0))
            coefficient = 0.035 / np.sqrt(k)
            butterfly_phase = -2.0 * np.pi * k * u
            z += coefficient * np.exp(
                1j * (2.0 * np.pi * f_k * t + butterfly_phase)
            )

    elif scene_id == "S07":
        # Polar contour r(theta); curvature controls mapped frequency and gain.
        theta = 2.0 * np.pi * u
        r = 1.0 + 0.22 * np.cos(3.0 * theta) + 0.07 * np.sin(5.0 * theta)
        dr = -0.66 * np.sin(3.0 * theta) + 0.35 * np.cos(5.0 * theta)
        d2r = -1.98 * np.cos(3.0 * theta) - 1.75 * np.sin(5.0 * theta)
        curvature = np.abs(
            (r * r + 2.0 * dr * dr - r * d2r)
            / np.maximum((r * r + dr * dr) ** 1.5, 1e-12)
        )
        curvature_u = _safe_normalize(np.log1p(curvature))
        tangent_angle = theta + np.arctan2(dr, r)
        z *= 0.42 + 0.58 * _safe_normalize(curvature)
        z += 0.23 * np.exp(
            1j * (base_phase_rad + tangent_angle + 0.20 * (curvature_u - 0.5))
        )

    elif scene_id == "S08":
        # Bode sonification: complex FIR and IIR responses at digital Omega (rad/sample).
        omega_digital = 2.0 * np.pi * base_f_hz / sample_rate_hz
        fir_taps = np.array([0.25, 0.50, 0.25])
        delays = np.arange(fir_taps.size, dtype=np.float64)
        H_fir = np.exp(-1j * np.outer(omega_digital, delays)) @ fir_taps
        pole = 0.94
        H_iir = (1.0 - pole) / (1.0 - pole * np.exp(-1j * omega_digital))
        z = (
            0.48 * np.abs(H_fir) * np.exp(1j * (base_phase_rad + np.angle(H_fir)))
            + 0.48 * np.abs(H_iir) * np.exp(1j * (base_phase_rad + np.angle(H_iir)))
        )

    elif scene_id == "S09":
        # Power-quality spectrum: literal 60 Hz reference plus declared harmonics.
        stokes_s0 = 1.0 + 0.18 * np.sin(2.0 * np.pi * u)
        stokes_s1 = 0.65 * np.cos(2.0 * np.pi * u)
        stokes_s2 = 0.45 * np.sin(4.0 * np.pi * u)
        stokes_s3 = 0.35 * np.cos(6.0 * np.pi * u)
        z *= stokes_s0 * (0.70 + 0.30 * np.abs(np.cos(2.0 * np.pi * u)))
        for harmonic, gain in ((1, 0.10), (3, 0.050), (5, 0.032), (7, 0.020), (11, 0.012)):
            f_hz = 60.0 * harmonic
            z += gain * np.exp(1j * (2.0 * np.pi * f_hz * t + harmonic * 0.12))
        z += 0.08 * (stokes_s1 + 1j * stokes_s2) * np.exp(
            1j * (base_phase_rad + stokes_s3)
        )

    elif scene_id == "S10":
        # EEG/SSVEP 8-40 Hz is transposed monotonically to 20 Hz-20 kHz.
        eeg_rate_hz = 8.0 + 32.0 * u
        eeg_phase = base_phase_rad
        alpha_peak = np.exp(-0.5 * ((eeg_rate_hz - 10.0) / 2.2) ** 2)
        beta_peak = np.exp(-0.5 * ((eeg_rate_hz - 22.0) / 5.0) ** 2)
        z = (
            0.36 * np.exp(1j * base_phase_rad)
            + (0.24 * alpha_peak + 0.18 * beta_peak) * np.exp(1j * eeg_phase)
        )
        z += 0.05 * np.exp(1j * 2.0 * np.pi * 50.0 * t)

    elif scene_id == "S11":
        # Dispersive packet: omega(k)=sqrt(c^2*k^2 + beta*k^4), psi envelope and phase.
        k = 0.08 + 18.0 * u
        c_wave = 1.0
        beta = 0.035
        dispersion_omega = np.sqrt((c_wave * k) ** 2 + beta * k**4)
        dispersion_deviation = _safe_normalize(dispersion_omega)
        dispersion_phase = base_phase_rad + 0.75 * k + 0.25 * np.pi * dispersion_deviation
        soliton_envelope = 1.0 / np.cosh(3.5 * (u - 0.5))
        z = (
            0.28 * np.exp(1j * base_phase_rad)
            + 0.62 * soliton_envelope * np.exp(1j * dispersion_phase)
        )
        z += 0.08 * np.exp(1j * (dispersion_phase + np.pi / 2.0))

    elif scene_id == "S12":
        # Gabor atom: reciprocal time/frequency concentration and moving center f0.
        sigma_t_s = 0.025 + 0.12 * (0.5 + 0.5 * np.sin(2.0 * np.pi * u))
        sigma_f_hz = 1.0 / (4.0 * np.pi * sigma_t_s)
        normalized_spread = _safe_normalize(sigma_f_hz)
        gabor_envelope = 0.40 + 0.60 * np.exp(
            -0.5 * ((u - 0.5) / (0.20 + 0.12 * normalized_spread)) ** 2
        )
        z *= gabor_envelope
        z += 0.18 * np.exp(
            1j * (base_phase_rad + np.pi * np.sin(2.0 * np.pi * u))
        )

    else:
        raise KeyError(f"Unknown V4.4 scene profile: {scene_id}")

    return z


def synthesize_scene_chunk(
    scene_id: str,
    *,
    global_start_seconds: float,
    chunk_start_seconds: float,
    chunk_frames: int,
    scene_duration_seconds: float,
    total_duration_seconds: float,
    sample_rate_hz: int = SAMPLE_RATE_HZ,
) -> FloatArray:
    """Render one stereo chunk; global progress controls the continuous 20 Hz-20 kHz sweep."""
    if chunk_frames <= 0 or scene_duration_seconds <= 0 or total_duration_seconds <= 0:
        raise ValueError("Frame count and durations must be positive.")
    local_time = (
        chunk_start_seconds
        + np.arange(chunk_frames, dtype=np.float64) / sample_rate_hz
    )
    absolute_time = global_start_seconds + local_time
    u_local = np.clip(local_time / scene_duration_seconds, 0.0, 1.0)
    u_global = np.clip(absolute_time / total_duration_seconds, 0.0, 1.0)
    base_frequency = logarithmic_frequency(u_global)
    _, base_phase = log_sweep_phase(absolute_time, total_duration_seconds)
    scene_signal = _scene_complex_signal(
        scene_id,
        u_local,
        absolute_time,
        base_frequency,
        base_phase,
        sample_rate_hz,
    )
    # Return to the same continuous complex-exponential carrier at each scene
    # boundary. This prevents 12 independent fade-outs/fade-ins and keeps the
    # S01-S12 sweep audible without a repeated silence notch.
    base_carrier = np.exp(1j * base_phase)
    boundary_window_seconds = 0.050
    start_blend = np.clip(local_time / boundary_window_seconds, 0.0, 1.0)
    end_blend = np.clip(
        (scene_duration_seconds - local_time) / boundary_window_seconds,
        0.0,
        1.0,
    )
    blend = np.minimum(start_blend, end_blend)
    blend = blend * blend * (3.0 - 2.0 * blend)
    z = base_carrier + blend * (scene_signal - base_carrier)
    # Apply only a programme-level fade at the actual film endpoints. The
    # complex carrier remains present at every S01-S12 scene boundary.
    programme_fade_seconds = 0.050
    programme_in = np.clip(absolute_time / programme_fade_seconds, 0.0, 1.0)
    programme_out = np.clip(
        (total_duration_seconds - absolute_time) / programme_fade_seconds,
        0.0,
        1.0,
    )
    programme_fade = np.minimum(programme_in, programme_out)
    z *= programme_fade
    # Real component is the mono-compatible mid signal; imaginary component
    # contributes a quieter side signal so phase is audible spatially.
    mid = z.real
    side = QUADRATURE_SIDE_GAIN * z.imag
    stereo = np.column_stack((mid + side, mid - side))
    # Fixed gain across all scenes; soft limiting controls peaks without
    # normalizing each track independently and destroying cross-scene dynamics.
    return OUTPUT_GAIN * np.tanh(1.35 * stereo) / math.tanh(1.35)


def _pcm24_bytes(stereo: FloatArray) -> bytes:
    clipped = np.clip(stereo, -0.999999, 0.999999)
    integers = np.rint(clipped * 8_388_607.0).astype("<i4")
    byte_view = integers.view(np.uint8).reshape(-1, 4)
    return byte_view[:, :3].copy().tobytes()


def _write_scene(
    path: Path,
    scene_id: str,
    *,
    offset_seconds: float,
    scene_duration_seconds: float,
    total_duration_seconds: float,
    sample_rate_hz: int,
    chunk_seconds: float,
) -> dict[str, Any]:
    chunk_frames = max(1024, int(chunk_seconds * sample_rate_hz))
    total_frames = int(round(scene_duration_seconds * sample_rate_hz))
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(CHANNELS)
        wav.setsampwidth(BIT_DEPTH // 8)
        wav.setframerate(sample_rate_hz)
        for start_frame in range(0, total_frames, chunk_frames):
            frames = min(chunk_frames, total_frames - start_frame)
            chunk_start = start_frame / sample_rate_hz
            audio = synthesize_scene_chunk(
                scene_id,
                global_start_seconds=offset_seconds,
                chunk_start_seconds=chunk_start,
                chunk_frames=frames,
                scene_duration_seconds=scene_duration_seconds,
                total_duration_seconds=total_duration_seconds,
                sample_rate_hz=sample_rate_hz,
            )
            wav.writeframes(_pcm24_bytes(audio))
    return {
        "scene_id": scene_id,
        "file": path.name,
        "duration_seconds": round(total_frames / sample_rate_hz, 6),
        "sample_rate_hz": sample_rate_hz,
        "bit_depth": BIT_DEPTH,
        "channels": CHANNELS,
        "global_start_seconds": round(offset_seconds, 6),
        "global_end_seconds": round(offset_seconds + total_frames / sample_rate_hz, 6),
        "frequency_start_hz": round(
            float(logarithmic_frequency(offset_seconds / total_duration_seconds)), 6
        ),
        "frequency_end_hz": round(
            float(
                logarithmic_frequency(
                    (offset_seconds + total_frames / sample_rate_hz)
                    / total_duration_seconds
                )
            ),
            6,
        ),
    }


def load_scene_durations(
    timeline_path: Path,
    *,
    demo_seconds_per_scene: float = 20.0,
    transition_seconds_per_scene: float = 10.0,
) -> dict[str, float]:
    """Build provisional scene durations from shot speech estimates plus global budgets."""
    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))
    shots = timeline["shots"]
    narration: dict[str, float] = {}
    for shot in shots:
        scene_id = shot["scene_id"]
        duration = float(shot["narration_duration_estimate_s"])
        narration[scene_id] = narration.get(scene_id, 0.0) + duration
    result = {}
    for index in range(1, 13):
        scene_id = f"SC{index:02d}"
        result[scene_id] = (
            narration.get(scene_id, 0.0)
            + demo_seconds_per_scene
            + transition_seconds_per_scene
        )
    return result


def render_sonification(
    output_dir: Path,
    *,
    mode: str = "preview",
    timeline_path: Path = Path("production/manifests/timeline_v4_4_draft.json"),
    profiles_path: Path = Path("production/audio/sonification_profiles_v4_4.json"),
    source_shot_manifest_path: Path = Path(
        "outputs/v4_4_audio_assets/v4_4_narration_manifest.json"
    ),
    preview_seconds_per_scene: float = 10.0,
    demo_seconds_per_scene: float = 20.0,
    transition_seconds_per_scene: float = 10.0,
    sample_rate_hz: int = SAMPLE_RATE_HZ,
    chunk_seconds: float = DEFAULT_CHUNK_SECONDS,
) -> dict[str, Any]:
    if sample_rate_hz < 44_100:
        raise ValueError("Use at least 44.1 kHz to preserve the upper audible sweep.")
    profiles = json.loads(profiles_path.read_text(encoding="utf-8"))
    profile_ids = [item["scene_id"] for item in profiles["scene_profiles"]]
    if profile_ids != [f"S{i:02d}" for i in range(1, 13)]:
        raise ValueError("The sound profile manifest must contain S01-S12 in order.")

    timeline_data = json.loads(timeline_path.read_text(encoding="utf-8"))
    shots = timeline_data["shots"]
    source_data = json.loads(source_shot_manifest_path.read_text(encoding="utf-8"))
    source_shots = source_data["shots"]
    if [shot["shot_id"] for shot in shots] != [
        shot["shot_id"] for shot in source_shots
    ]:
        raise ValueError(
            "The V4.4 timeline and source-PDF extraction must contain the same 52 shots in order."
        )
    source_by_id = {shot["shot_id"]: shot for shot in source_shots}
    shot_mapping = []
    for shot in shots:
        source_shot = source_by_id[shot["shot_id"]]
        scene_id = shot["scene_id"].replace("SC", "S")
        if scene_id not in profile_ids:
            raise ValueError(
                f"No mathematical sonification profile exists for {shot['shot_id']}."
            )
        shot_mapping.append(
            {
                "shot_id": shot["shot_id"],
                "scene_id": shot["scene_id"],
                "manim_class": shot["manim_class"],
                "visual_title": shot["title"],
                "source_pdf_page": source_shot["source_page"],
                "source_visual_direction": source_shot["visual_direction"],
                "source_equations_and_verified_data": (
                    source_shot["equations_and_verified_data"]
                ),
                "sonification_profile": scene_id,
                "audio_mapping_status": "SOURCE_LINKED__SCENE_PROFILE_PARAMETERIZED",
            }
        )

    if mode == "preview":
        durations = {f"SC{i:02d}": preview_seconds_per_scene for i in range(1, 13)}
        allocation_status = "12 x preview duration; not film runtime"
    elif mode == "full":
        durations = load_scene_durations(
            timeline_path,
            demo_seconds_per_scene=demo_seconds_per_scene,
            transition_seconds_per_scene=transition_seconds_per_scene,
        )
        allocation_status = "provisional equal split of global demo/transition budgets"
    else:
        raise ValueError("mode must be 'preview' or 'full'.")

    total_duration = sum(durations.values())
    output_dir.mkdir(parents=True, exist_ok=True)
    scene_files = []
    offset = 0.0
    for index, duration in enumerate(durations.values(), start=1):
        scene_id = f"S{index:02d}"
        row = _write_scene(
            output_dir / f"{scene_id}_parametric.wav",
            scene_id,
            offset_seconds=offset,
            scene_duration_seconds=duration,
            total_duration_seconds=total_duration,
            sample_rate_hz=sample_rate_hz,
            chunk_seconds=chunk_seconds,
        )
        scene_files.append(row)
        offset += duration

    # Concatenate PCM frames without re-encoding; the global exponential carrier
    # has continuous integrated phase at each scene boundary.
    master_path = output_dir / "V4_4_PARAMETRIC_SONIFICATION_MASTER.wav"
    with wave.open(str(master_path), "wb") as master:
        master.setnchannels(CHANNELS)
        master.setsampwidth(BIT_DEPTH // 8)
        master.setframerate(sample_rate_hz)
        for row in scene_files:
            with wave.open(str(output_dir / row["file"]), "rb") as source:
                while True:
                    frames = source.readframes(65_536)
                    if not frames:
                        break
                    master.writeframes(frames)

    manifest = {
        "schema_version": "1.0.0",
        "project": "DFT-STUDIO V4.4",
        "mode": mode,
        "master_file": master_path.name,
        "total_duration_seconds": round(total_duration, 6),
        "total_duration_timecode": (
            f"{int(total_duration // 3600):02d}:"
            f"{int((total_duration % 3600) // 60):02d}:"
            f"{total_duration % 60:06.3f}"
        ),
        "sample_rate_hz": sample_rate_hz,
        "bit_depth": BIT_DEPTH,
        "channels": CHANNELS,
        "audible_sweep_hz": [AUDIBLE_MIN_HZ, AUDIBLE_MAX_HZ],
        "angular_frequency_definition": "omega_rad_s = 2*pi*f_hz",
        "complex_exponential_definition": "z(t)=A(t)*exp(j*phi(t)); dphi/dt=omega_rad_s(t)",
        "global_sweep_definition": (
            "f_hz(t)=20*(20000/20)^(t/total_duration); "
            "phi(t)=2*pi*integral_0^t f_hz(tau) d tau"
        ),
        "stereo_definition": (
            "mid=Re(z); side=0.15*Im(z); L=mid+side; R=mid-side"
        ),
        "allocation_status": allocation_status,
        "scene_durations": scene_files,
        "scene_parameter_profiles": profiles["scene_profiles"],
        "shot_mapping": shot_mapping,
        "voiceover_included": False,
        "music_included": False,
        "final_mix": False,
        "notes": [
            "This is a mathematical sonification bed, not decorative generic SFX.",
            "The main complex exponential sweeps continuously from 20 Hz to 20 kHz over S01-S12.",
            (
                "Each scene modulates amplitude, instantaneous frequency, phase, harmonics "
                "or transfer response from its mathematical subject."
            ),
            (
                "For non-acoustic source variables, the audible frequency is an explicitly "
                "declared monotone transposition, not a claim that the physical variable "
                "is already in Hz."
            ),
            (
                "Full mode uses provisional 20-second demonstration and 10-second "
                "transition allocations per scene; revise these against the approved EDL."
            ),
            (
                "The master is a sound-design stem without recorded narration and is not "
                "the final film mix."
            ),
        ],
    }
    (output_dir / "sonification_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return manifest


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description="Generate data-driven complex-exponential sonification for V4.4 S01-S12."
    )
    parser.add_argument("--mode", choices=("preview", "full"), default="preview")
    parser.add_argument("--out-dir", type=Path, default=Path("outputs/v4_4_sonification"))
    parser.add_argument(
        "--timeline",
        type=Path,
        default=Path("production/manifests/timeline_v4_4_draft.json"),
    )
    parser.add_argument(
        "--profiles",
        type=Path,
        default=Path("production/audio/sonification_profiles_v4_4.json"),
    )
    parser.add_argument(
        "--source-shot-manifest",
        type=Path,
        default=Path("outputs/v4_4_audio_assets/v4_4_narration_manifest.json"),
    )
    parser.add_argument("--preview-seconds-per-scene", type=float, default=10.0)
    parser.add_argument("--demo-seconds-per-scene", type=float, default=20.0)
    parser.add_argument("--transition-seconds-per-scene", type=float, default=10.0)
    parser.add_argument("--sample-rate-hz", type=int, default=SAMPLE_RATE_HZ)
    parser.add_argument("--chunk-seconds", type=float, default=DEFAULT_CHUNK_SECONDS)
    args = parser.parse_args()

    if args.preview_seconds_per_scene <= 0 or args.chunk_seconds <= 0:
        parser.error("Scene and chunk durations must be positive.")
    manifest = render_sonification(
        args.out_dir,
        mode=args.mode,
        timeline_path=args.timeline,
        profiles_path=args.profiles,
        source_shot_manifest_path=args.source_shot_manifest,
        preview_seconds_per_scene=args.preview_seconds_per_scene,
        demo_seconds_per_scene=args.demo_seconds_per_scene,
        transition_seconds_per_scene=args.transition_seconds_per_scene,
        sample_rate_hz=args.sample_rate_hz,
        chunk_seconds=args.chunk_seconds,
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
