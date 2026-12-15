from __future__ import annotations

import numpy as np
import pytest

from dft_studio.experiments.scene_02_leakage_windows_zeropadding import (
    SCENE_DURATION_SECONDS,
    SCENE_FRAME_COUNT,
    SCENE_FRAME_RATE,
    SHOT_DURATIONS_SECONDS,
    SOURCE_METRICS,
    compute_coherence_sweep,
    compute_scene1_handoff_spectrum,
    compute_ssvep_zero_padding_demo,
    compute_two_tone_zeropadding,
    compute_window_metrics,
    frame_budget_report,
)


def test_coherent_and_noncoherent_tones_obey_expected_dft_structure() -> None:
    result = compute_coherence_sweep(n_points=64, sample_rate_hz=64.0)

    coherent = np.abs(result["coherent_spectrum"])
    off_bin = np.abs(result["off_bin_spectrum"])

    assert int(np.argmax(coherent)) == 10
    assert np.max(np.delete(coherent, 10)) < 1e-11
    assert np.all(off_bin > 1e-8)
    assert result["parseval_error"] < 1e-11


def test_parseval_energy_is_preserved_under_spectral_leakage() -> None:
    result = compute_coherence_sweep(n_points=64, sample_rate_hz=64.0)
    time_energy = float(np.sum(np.abs(result["off_bin_signal"]) ** 2))
    frequency_energy = float(np.sum(np.abs(result["off_bin_spectrum"]) ** 2) / 64.0)
    assert frequency_energy == pytest.approx(time_energy, rel=1e-12, abs=1e-12)


def test_rectangular_and_symmetric_hann_window_metrics_are_finite_n_values() -> None:
    metrics = compute_window_metrics(n_points=64, oversampling=2048)
    rectangular = metrics["windows"]["Rectangular"]
    hann = metrics["windows"]["Hann"]

    assert rectangular["enbw_bins"] == pytest.approx(1.0, abs=1e-12)
    assert rectangular["first_sidelobe_db"] == pytest.approx(-13.26, abs=0.08)
    assert rectangular["null_to_null_width_bins"] == pytest.approx(2.0, abs=0.02)

    # np.hanning(N) is the symmetric Hann. Its finite-N ENBW is 1.5238 bins
    # at N=64; 1.50 is the periodic/asymptotic reference, not the exact
    # finite symmetric value.
    assert hann["enbw_bins"] == pytest.approx(1.5238095238095237, abs=1e-12)
    assert hann["first_sidelobe_db"] == pytest.approx(-31.47, abs=0.12)
    assert hann["null_to_null_width_bins"] == pytest.approx(4.06, abs=0.06)


def test_symmetric_hann_enbw_converges_to_one_point_five_bins() -> None:
    metrics = compute_window_metrics(n_points=1024, oversampling=256)
    hann_enbw = metrics["windows"]["Hann"]["enbw_bins"]
    assert hann_enbw == pytest.approx(1.5, abs=0.002)


@pytest.mark.parametrize("factor", [1, 2, 4, 16])
def test_zero_padding_dft_equals_direct_dtft_samples(factor: int) -> None:
    result = compute_two_tone_zeropadding(n_points=64, zp_factors=(factor,))
    assert result["max_abs_error_by_factor"][factor] < 1e-12


def test_two_tones_remain_one_local_maximum_under_zero_padding() -> None:
    result = compute_two_tone_zeropadding(n_points=64, zp_factors=(1, 4, 16))
    for factor in (1, 4, 16):
        assert len(result["local_maxima_hz_by_factor"][factor]) == 1
    assert result["tone_separation_hz"] == pytest.approx(0.6)
    assert result["tone_separation_hz"] < result["physical_bin_spacing_hz"]


def test_dense_dtft_is_independent_of_padding_factor() -> None:
    result = compute_two_tone_zeropadding(n_points=64, zp_factors=(1, 4, 16))
    frequency = result["dense_frequency_hz"]
    time_index = np.arange(result["sample_count"], dtype=np.float64)
    independent_dtft = (
        np.exp(
            -2j
            * np.pi
            * np.outer(frequency / result["sample_rate_hz"], time_index)
        )
        @ result["signal"]
    )
    assert result["dense_dtft"].shape == (16384,)
    np.testing.assert_allclose(
        result["dense_dtft"],
        independent_dtft,
        atol=1e-12,
        rtol=1e-12,
    )
    # The dense reference is one fixed finite-record DTFT, independent of M.
    for factor in (1, 4, 16):
        assert result["max_abs_error_by_factor"][factor] < 1e-12


def test_ssvep_grid_refinement_is_labelled_synthetic_and_not_resolution_gain() -> None:
    result = compute_ssvep_zero_padding_demo()
    assert result.channels.shape == (9, 125)
    assert result.original_grid_step_hz == pytest.approx(2.0)
    assert result.padded_grid_step_hz == pytest.approx(0.25)
    assert result.evidence_class.startswith("S1 synthetic")
    assert result.original_power.shape == (9, 63)
    assert result.padded_power.shape == (9, 501)


def test_published_metrics_are_kept_distinct_from_synthetic_experiment() -> None:
    assert SOURCE_METRICS["window_seconds"] == pytest.approx(0.7)
    assert SOURCE_METRICS["zpf_dcnn_accuracy_percent"] == pytest.approx(89.84)
    assert SOURCE_METRICS["zpf_dcnn_itr_bits_per_minute"] == pytest.approx(198.64)
    assert SOURCE_METRICS["mstrca_accuracy_percent"] == pytest.approx(84.50)
    assert SOURCE_METRICS["mstrca_itr_bits_per_minute"] == pytest.approx(178.49)
    assert "not regenerated" in SOURCE_METRICS["evidence_class"]


def test_scene_duration_and_frame_budget_are_exact() -> None:
    report = frame_budget_report()
    assert SHOT_DURATIONS_SECONDS == (30, 40, 40, 40, 36, 24)
    assert SCENE_DURATION_SECONDS == 210
    assert SCENE_FRAME_RATE == 60
    assert SCENE_FRAME_COUNT == 12_600
    assert sum(SHOT_DURATIONS_SECONDS) == SCENE_DURATION_SECONDS
    assert report["shots"][-1]["end_frame_exclusive"] == 12_600


@pytest.mark.parametrize("bad_n", [0, 1, -64, True, 6])
def test_window_metrics_reject_invalid_lengths(bad_n: int) -> None:
    with pytest.raises(ValueError):
        compute_window_metrics(n_points=bad_n)


def test_two_tone_experiment_rejects_padding_smaller_than_one() -> None:
    with pytest.raises(ValueError):
        compute_two_tone_zeropadding(n_points=64, zp_factors=(0,))


def test_scene2_timeline_is_exactly_210_seconds() -> None:
    assert sum(SHOT_DURATIONS_SECONDS) == 210


def test_scene1_handoff_is_the_actual_n32_half_bin_state() -> None:
    result = compute_scene1_handoff_spectrum()
    assert result["n_points"] == 32
    assert result["fractional_bin"] == pytest.approx(2.5)
    assert result["db_floor"] == -36.0
    np.testing.assert_allclose(
        result["spectrum"],
        np.fft.fft(np.exp(2j * np.pi * 2.5 * np.arange(32) / 32)),
        atol=1e-12,
        rtol=1e-12,
    )
