from __future__ import annotations

import json
import wave
from pathlib import Path

import numpy as np
import pytest

from dft_studio.production.sonification_v4_4 import (
    AUDIBLE_MAX_HZ,
    AUDIBLE_MIN_HZ,
    fold_alias_frequency,
    folded_log_sweep_phase,
    log_sweep_phase,
    logarithmic_frequency,
    render_sonification,
    synthesize_scene_chunk,
)

ROOT = Path(__file__).resolve().parents[1]
PROFILE_PATH = ROOT / "production" / "audio" / "sonification_profiles_v4_4.json"
TIMELINE_PATH = ROOT / "production" / "manifests" / "timeline_v4_4_draft.json"


def test_logarithmic_mapping_spans_nominal_human_audible_band() -> None:
    mapped = logarithmic_frequency(np.array([0.0, 0.5, 1.0]))
    assert mapped[0] == pytest.approx(AUDIBLE_MIN_HZ)
    assert mapped[-1] == pytest.approx(AUDIBLE_MAX_HZ)
    assert np.all(np.diff(mapped) > 0.0)


def test_global_complex_exponential_uses_hz_and_integrated_phase() -> None:
    times = np.array([0.0, 1.0, 2.0])
    frequency, phase = log_sweep_phase(times, total_duration_seconds=2.0)
    assert frequency[0] == pytest.approx(20.0)
    assert frequency[-1] == pytest.approx(20_000.0)
    assert phase[0] == pytest.approx(0.0)
    assert np.all(np.diff(phase) > 0.0)
    assert phase[-1] > 0.0


def test_7khz_input_aliases_to_3khz_at_10khz_sampling() -> None:
    alias = fold_alias_frequency(7000.0, sampling_frequency_hz=10_000.0)
    assert float(alias) == pytest.approx(3000.0)


def test_profiles_cover_twelve_scenes_and_explain_parameters() -> None:
    profile = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
    scenes = profile["scene_profiles"]
    assert [scene["scene_id"] for scene in scenes] == [f"S{i:02d}" for i in range(1, 13)]
    assert all(scene["visual_sources"] for scene in scenes)
    assert all(scene["mathematical_drivers"] for scene in scenes)
    assert all(scene["mapped_variables"] for scene in scenes)


@pytest.mark.parametrize("scene_number", range(1, 13))
def test_each_scene_produces_finite_stereo_audio(scene_number: int) -> None:
    scene_id = f"S{scene_number:02d}"
    audio = synthesize_scene_chunk(
        scene_id,
        global_start_seconds=(scene_number - 1) * 0.1,
        chunk_start_seconds=0.0,
        chunk_frames=4096,
        scene_duration_seconds=0.1,
        total_duration_seconds=1.2,
        sample_rate_hz=48_000,
    )
    assert audio.shape == (4096, 2)
    assert np.all(np.isfinite(audio))
    assert float(np.max(np.abs(audio))) <= 1.0


def test_preview_builds_twelve_scene_stems_and_one_continuous_master(
    tmp_path: Path,
) -> None:
    timeline = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    source_manifest_path = tmp_path / "source_shots.json"
    source_manifest_path.write_text(
        json.dumps(
            {
                "shots": [
                    {
                        "shot_id": shot["shot_id"],
                        "scene_id": shot["scene_id"].replace("SC", "S"),
                        "source_page": 1,
                        "visual_direction": f"Visual direction for {shot['shot_id']}",
                        "equations_and_verified_data": (f"Equation and data for {shot['shot_id']}"),
                    }
                    for shot in timeline["shots"]
                ]
            }
        ),
        encoding="utf-8",
    )
    manifest = render_sonification(
        tmp_path,
        mode="preview",
        timeline_path=TIMELINE_PATH,
        profiles_path=PROFILE_PATH,
        source_shot_manifest_path=source_manifest_path,
        preview_seconds_per_scene=0.10,
        chunk_seconds=0.05,
    )
    assert len(manifest["scene_durations"]) == 12
    assert manifest["shot_mapping"]
    assert len(manifest["shot_mapping"]) == 52
    assert all(item["source_pdf_page"] == 1 for item in manifest["shot_mapping"])
    assert all(item["source_visual_direction"] for item in manifest["shot_mapping"])
    assert all(item["source_equations_and_verified_data"] for item in manifest["shot_mapping"])
    master = tmp_path / "V4_4_PARAMETRIC_SONIFICATION_MASTER.wav"
    assert master.is_file()
    with wave.open(str(master), "rb") as wav:
        assert wav.getnchannels() == 2
        assert wav.getsampwidth() == 3
        assert wav.getframerate() == 48_000
        assert wav.getnframes() == 12 * 4800


def test_scene_boundaries_return_to_continuous_carrier_without_silence() -> None:
    boundary_time = 0.10
    total_duration = 1.20
    frequency, phase = log_sweep_phase(
        np.array([boundary_time]),
        total_duration_seconds=total_duration,
    )
    del frequency
    expected = np.array(
        [
            np.cos(phase[0]) + 0.15 * np.sin(phase[0]),
            np.cos(phase[0]) - 0.15 * np.sin(phase[0]),
        ]
    )
    expected = 0.34 * np.tanh(1.35 * expected) / np.tanh(1.35)
    first_sample = synthesize_scene_chunk(
        "S02",
        global_start_seconds=boundary_time,
        chunk_start_seconds=0.0,
        chunk_frames=64,
        scene_duration_seconds=0.10,
        total_duration_seconds=total_duration,
        sample_rate_hz=48_000,
    )[0]
    np.testing.assert_allclose(first_sample, expected, atol=1e-10)


@pytest.mark.parametrize("scene_number", range(1, 13))
def test_sonification_is_independent_of_render_chunk_size(scene_number: int) -> None:
    scene_id = f"S{scene_number:02d}"
    whole = synthesize_scene_chunk(
        scene_id,
        global_start_seconds=17.0,
        chunk_start_seconds=1.0,
        chunk_frames=8192,
        scene_duration_seconds=10.0,
        total_duration_seconds=120.0,
        sample_rate_hz=48_000,
    )
    chunks = np.concatenate(
        [
            synthesize_scene_chunk(
                scene_id,
                global_start_seconds=17.0,
                chunk_start_seconds=1.0 + offset / 48_000.0,
                chunk_frames=2048,
                scene_duration_seconds=10.0,
                total_duration_seconds=120.0,
                sample_rate_hz=48_000,
            )
            for offset in (0, 2048, 4096, 6144)
        ],
        axis=0,
    )
    np.testing.assert_allclose(chunks, whole, rtol=1e-11, atol=1e-11)


def test_folded_sweep_phase_integrates_alias_frequency_and_stays_continuous() -> None:
    total_duration = 100.0
    sampling_hz = 10_000.0
    times = np.linspace(0.0, total_duration, 100_001)
    phase = folded_log_sweep_phase(
        times,
        total_duration_seconds=total_duration,
        sampling_frequency_hz=sampling_hz,
    )
    derivative_hz = np.diff(phase) / (2.0 * np.pi * np.diff(times))
    original_hz = logarithmic_frequency(0.5 * (times[1:] + times[:-1]) / total_duration)
    expected_alias_hz = fold_alias_frequency(original_hz, sampling_hz)
    # Ignore short neighborhoods of the Nyquist folding cusps.
    away_from_cusps = (
        np.abs(np.mod(original_hz + sampling_hz / 4.0, sampling_hz / 2.0) - sampling_hz / 4.0) > 2.0
    )
    np.testing.assert_allclose(
        derivative_hz[away_from_cusps],
        expected_alias_hz[away_from_cusps],
        rtol=5e-4,
        atol=0.5,
    )
    assert np.all(np.diff(phase) >= -1e-10)


def test_scene_profiles_retain_numeric_values_from_the_v44_pdf() -> None:
    profile = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
    scenes = {scene["scene_id"]: scene for scene in profile["scene_profiles"]}

    assert scenes["S04"]["source_values"]["sem_pole_count"] == 18
    assert scenes["S04"]["source_values"]["sem_pole_index_range"] == [-9, 8]

    assert scenes["S05"]["source_values"]["sampling_frequency_hz"] == 10_000
    assert scenes["S05"]["source_values"]["input_tone_hz"] == 7_000
    assert scenes["S05"]["source_values"]["alias_tone_hz"] == 3_000

    assert scenes["S06"]["source_values"]["window_sidelobe_db"] == {
        "rectangular": -13.3,
        "hann": -31.5,
        "hamming": -42.7,
        "blackman": -58.1,
    }

    assert scenes["S07"]["source_values"]["uniform_samples_N"] == 4096
    assert scenes["S07"]["source_values"]["reconstruction_rms_px"]["K=256"] == 0.78

    assert scenes["S09"]["source_values"]["M9_1_grid_drift_hz"] == [60, 64]
    assert scenes["S09"]["source_values"]["M9_3_sideband_offset_hz"] == 3.45
    assert scenes["S09"]["source_values"]["M9_5_pmsm_chirp_hz"] == [50, 500]
    assert scenes["S09"]["source_values"]["M9_6_quality_factor"] == 500

    assert scenes["S10"]["source_values"]["M10_1_ssvep_hz"] == 12
    assert scenes["S10"]["source_values"]["M10_3_body_resonance_hz"] == 1.64

    assert scenes["S11"]["source_values"]["M11_4_graph_edges_before"] == 1970
    assert scenes["S11"]["source_values"]["M11_4_graph_edges_added"] == 252

    assert scenes["S12"]["source_values"]["uncertainty_time_angular_frequency"] == (
        "sigma_t*sigma_omega >= 1/2"
    )


def test_profile_separates_source_values_from_audio_mapping_controls() -> None:
    profile = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
    scenes = {scene["scene_id"]: scene for scene in profile["scene_profiles"]}

    assert scenes["S02"]["sonification_normalization"]["status"] == (
        "AUDIO_MAPPING_ONLY_NOT_SOURCE_DATA"
    )
    assert (
        "degenerate segment"
        in scenes["S02"]["sonification_normalization"]["items"]["ellipse_imbalance_progress"]
    )

    quantization = scenes["S05"]["source_values"]["quantization"]
    assert quantization["quantization_error_power"] == "P_e=Delta^2/12"
    assert quantization["numeric_B_and_V_FSR"] == ("not specified in the scene source")
    assert (
        "NOT_SYNTHESIZED"
        in scenes["S05"]["sonification_normalization"]["items"]["quantization_audio_noise"]
    )

    assert "amplitude modulation/sidebands" in scenes["S10"]["audible_mapping"]


def test_complex_7khz_alias_is_negative_3khz_at_10khz_sample_instants() -> None:
    sample_rate_hz = 10_000.0
    sample_index = np.arange(0, 128, dtype=np.float64)
    input_tone = np.exp(1j * 2.0 * np.pi * 7000.0 * sample_index / sample_rate_hz)
    complex_alias = np.exp(-1j * 2.0 * np.pi * 3000.0 * sample_index / sample_rate_hz)
    np.testing.assert_allclose(input_tone, complex_alias, atol=1e-12)
    np.testing.assert_allclose(input_tone.real, complex_alias.real, atol=1e-12)


def test_full_runtime_target_and_voiceover_manifest_are_explicit() -> None:
    timeline = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    architecture = timeline["production_audio_architecture"]
    assert architecture["programme_target_seconds"] == 3096
    assert architecture["programme_target_timecode"] == "51:36"
    assert architecture["voiceover"]["tracks"] == 52
    assert len(timeline["shots"]) == 52
    assert all(shot["voiceover_status"] == "NOT_RECORDED" for shot in timeline["shots"])
    assert timeline["totals"]["actual_audio_duration_s"] is None


def test_audio_architecture_requires_stems_and_boundary_quality_control() -> None:
    timeline = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    architecture = timeline["production_audio_architecture"]
    assert {"voiceover", "sound_design", "deliverables", "validation_gates"} <= set(architecture)
    assert "abrupt discontinuities" in architecture["validation_gates"][1]
    assert architecture["sound_design"]["master_bus"].startswith("voiceover + sonification")
    assert "crossfades and bridges" in architecture["sound_design"]["music"]


def _approved_feature_edl(timeline: dict) -> dict:
    segments = []
    cursor_frames = 0
    demo_scenes = {"SC01", "SC03", "SC06", "SC08", "SC11"}
    demo_index = 0
    shot_index = 0
    for scene_number in range(1, 13):
        scene_id = f"SC{scene_number:02d}"
        for shot in timeline["shots"]:
            if shot["scene_id"] != scene_id:
                continue
            frame_count = 3157 if shot_index < 48 else 3156
            segments.append(
                {
                    "segment_id": f"SHOT-{shot['shot_id']}",
                    "kind": "shot",
                    "shot_id": shot["shot_id"],
                    "scene_id": scene_id,
                    "start_seconds": cursor_frames / 60.0,
                    "duration_seconds": frame_count / 60.0,
                    "timing_source": "APPROVED_EDL",
                }
            )
            cursor_frames += frame_count
            shot_index += 1
        if scene_id in demo_scenes:
            demo_index += 1
            segments.append(
                {
                    "segment_id": f"DEMO-{demo_index:02d}",
                    "kind": "demonstration",
                    "scene_id": scene_id,
                    "start_seconds": cursor_frames / 60.0,
                    "duration_seconds": 48.0,
                    "timing_source": "APPROVED_EDL",
                }
            )
            cursor_frames += 48 * 60
        segments.append(
            {
                "segment_id": f"TRANSITION-{scene_number:02d}",
                "kind": "transition",
                "scene_id": scene_id,
                "start_seconds": cursor_frames / 60.0,
                "duration_seconds": 10.0,
                "timing_source": "APPROVED_EDL",
            }
        )
        cursor_frames += 600
    assert shot_index == 52
    assert cursor_frames == 3096 * 60
    return {
        "approved": True,
        "programme_target_seconds": 3096,
        "programme_segments": segments,
    }


def test_full_programme_requires_approved_edl(tmp_path: Path) -> None:
    from dft_studio.production.sonification_v4_4 import load_approved_scene_durations

    timeline = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    edl = _approved_feature_edl(timeline)
    edl["approved"] = False
    path = tmp_path / "unapproved.json"
    path.write_text(json.dumps(edl), encoding="utf-8")
    with pytest.raises(ValueError, match="must be approved"):
        load_approved_scene_durations(path, timeline_path=TIMELINE_PATH)


def test_full_programme_edl_requires_canonical_52_shots(tmp_path: Path) -> None:
    from dft_studio.production.sonification_v4_4 import load_approved_scene_durations

    timeline = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    edl = _approved_feature_edl(timeline)
    edl["programme_segments"] = [
        segment
        for segment in edl["programme_segments"]
        if segment["kind"] != "shot" or segment["shot_id"] != "M12.3"
    ]
    path = tmp_path / "short_edl.json"
    path.write_text(json.dumps(edl), encoding="utf-8")
    with pytest.raises(ValueError, match="canonical 52"):
        load_approved_scene_durations(path, timeline_path=TIMELINE_PATH)


def test_approved_edl_uses_all_segments_and_sums_to_51m36(tmp_path: Path) -> None:
    from dft_studio.production.sonification_v4_4 import load_approved_scene_durations

    timeline = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    edl = _approved_feature_edl(timeline)
    path = tmp_path / "approved_edl.json"
    path.write_text(json.dumps(edl), encoding="utf-8")

    durations = load_approved_scene_durations(path, timeline_path=TIMELINE_PATH)

    assert list(durations) == [f"SC{i:02d}" for i in range(1, 13)]
    assert sum(durations.values()) == pytest.approx(3096.0)
    assert all(value > 0 for value in durations.values())


def test_approved_edl_rejects_noncanonical_scene_mapping(tmp_path: Path) -> None:
    from dft_studio.production.sonification_v4_4 import load_approved_scene_durations

    timeline = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    edl = _approved_feature_edl(timeline)
    edl["programme_segments"][0]["scene_id"] = "SC12"
    path = tmp_path / "wrong_scene_edl.json"
    path.write_text(json.dumps(edl), encoding="utf-8")
    with pytest.raises(ValueError, match="canonical 52"):
        load_approved_scene_durations(path, timeline_path=TIMELINE_PATH)


def test_approved_edl_rejects_unallocated_or_incorrect_demo_budget(tmp_path: Path) -> None:
    from dft_studio.production.sonification_v4_4 import load_approved_scene_durations

    timeline = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    edl = _approved_feature_edl(timeline)
    demonstration = next(
        segment for segment in edl["programme_segments"] if segment["kind"] == "demonstration"
    )
    demonstration["duration_seconds"] += 1.0
    path = tmp_path / "wrong_demo_budget.json"
    path.write_text(json.dumps(edl), encoding="utf-8")
    with pytest.raises(ValueError, match="gap or overlap|demonstration segments"):
        load_approved_scene_durations(path, timeline_path=TIMELINE_PATH)


def test_full_programme_edl_rejects_demo_after_scene_transition(tmp_path: Path) -> None:
    from dft_studio.production.sonification_v4_4 import load_approved_scene_durations

    timeline = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    edl = _approved_feature_edl(timeline)
    segments = edl["programme_segments"]
    demo = next(item for item in segments if item["segment_id"] == "DEMO-01")
    segments.remove(demo)
    transition_index = next(
        index for index, item in enumerate(segments) if item["segment_id"] == "TRANSITION-01"
    )
    transition = segments[transition_index]
    original_demo_start = float(demo["start_seconds"])
    demo["start_seconds"] = original_demo_start + float(transition["duration_seconds"])
    transition["start_seconds"] = original_demo_start
    segments.insert(transition_index + 1, demo)
    path = tmp_path / "late_demo.json"
    path.write_text(json.dumps(edl), encoding="utf-8")
    with pytest.raises(ValueError, match="out of order"):
        load_approved_scene_durations(path, timeline_path=TIMELINE_PATH)
