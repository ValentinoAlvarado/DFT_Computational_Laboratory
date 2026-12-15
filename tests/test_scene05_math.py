"""Mathematical regression tests for the Scene 5 S1 numerical core."""

from __future__ import annotations

import numpy as np
import pytest

from dft_studio.experiments.scene_05_mse_diii_d_leakage_fit import (
    FS_DIIID_HZ,
    LOCK_IN_CUTOFF_HZ,
    analytic_tophat_fft,
    build_analytic_fft_design_matrix,
    build_five_peak_resolution_matrix,
    five_peak_frequencies,
    five_peak_phases,
    generate_mse_synthetic_signal,
    sweep_window_length_mse,
)


def test_analytic_tophat_fft_matches_numpy_for_all_bins() -> None:
    sample_rate = FS_DIIID_HZ
    cases = ((115, 20_350.0, 0.42), (512, 43_070.0, -0.72), (800, 49_210.0, 1.11))
    for sample_count, frequency, phase in cases: 
        time = np.arange(sample_count, dtype=np.float64) / sample_rate
        signal = 0.73 * np.cos(2.0 * np.pi * frequency * time + phase)
        expected = np.fft.fft(signal)
        actual = analytic_tophat_fft(
            0.73, frequency, phase, sample_count, sample_rate
        )
        assert np.allclose(actual, expected, rtol=2e-11, atol=2e-9)


def test_analytic_tophat_fft_handles_on_bin_integer_limit() -> None:
    sample_count = 128
    sample_rate = 12_800.0
    frequency = 10.0 * sample_rate / sample_count
    time = np.arange(sample_count, dtype=np.float64) / sample_rate
    signal = np.cos(2.0 * np.pi * frequency * time + 0.2)
    actual = analytic_tophat_fft(1.0, frequency, 0.2, sample_count, sample_rate)
    assert np.all(np.isfinite(actual))
    assert np.allclose(actual, np.fft.fft(signal), rtol=1e-12, atol=1e-10)


def test_five_peak_fit_beats_two_peak_fit_below_m800() -> None:
    sweep = sweep_window_length_mse(window_lengths=(640,), gamma_deg=3.2)
    result = sweep["results"][0]
    assert result["sample_count"] < 800
    assert result["gamma_error_5peak_deg"] < result["gamma_error_2peak_deg"]
    assert result["gamma_error_5peak_deg"] < 0.01


def test_five_peak_fit_recovers_gamma_at_m115() -> None:
    sweep = sweep_window_length_mse(window_lengths=(115,), gamma_deg=3.2)
    result = sweep["results"][0]
    assert np.isclose(result["delta_k"], 1.4122, atol=2e-3)
    assert result["gamma_error_5peak_deg"] < 0.01
    # This also records a real limitation of the chosen S1 calibration:
    # the 2-peak estimate happens to pass 0.01 degrees at M=115 as well.
    assert result["gamma_error_2peak_deg"] < 0.01
    assert np.isclose(result["response_bandwidth_hz"], FS_DIIID_HZ / 115)


def test_five_peak_resolution_dictionary_condition_rises_below_m115() -> None:
    fs, f1, f2 = FS_DIIID_HZ, 20_000.0, 23_470.0
    freqs = five_peak_frequencies(f1, f2)
    phases = five_peak_phases(0.17, -0.31)
    conditions = []
    for sample_count in (115, 90, 80):
        center = int(np.rint((f1 + f2) * sample_count / fs))
        bins = np.arange(center - 4, center + 5)
        matrix = build_five_peak_resolution_matrix(
            bins, sample_count, fs, freqs, phases
        )
        assert matrix.shape == (18, 5)
        conditions.append(np.linalg.cond(matrix))
    assert conditions[2] > 1.5 * conditions[0]


def test_constrained_18_by_2_condition_does_not_spike_at_m115_in_this_s1() -> None:
    sweep = sweep_window_length_mse(window_lengths=(115, 80), gamma_deg=3.2)
    at_115, at_80 = sweep["results"]
    assert at_80["condition_number_constrained_18x2"] < at_115["condition_number_constrained_18x2"]


def test_constrained_fit_matrix_is_18_by_2_and_finite() -> None:
    fs, f1, f2, sample_count = FS_DIIID_HZ, 20_000.0, 23_070.0, 115
    freqs = five_peak_frequencies(f1, f2)
    phases = five_peak_phases(0.17, -0.31)
    center = int(np.rint((f1 + f2) * sample_count / fs))
    bins = np.arange(center - 4, center + 5)
    matrix = build_analytic_fft_design_matrix(
        bins, sample_count, fs, freqs, phases, use_five_peaks=True
    )
    assert matrix.shape == (18, 2)
    assert np.all(np.isfinite(matrix))
    assert np.linalg.matrix_rank(matrix) == 2


def test_phase_is_propagated_from_block_start_sample() -> None:
    fs, f1, f2, m0, length = FS_DIIID_HZ, 20_000.0, 23_470.0, 257, 115
    full, _ = generate_mse_synthetic_signal(
        m0 + length, fs, f1, f2, 3.2, 0, snr_db=None
    )
    block, metadata = generate_mse_synthetic_signal(
        length, fs, f1, f2, 3.2, m0, snr_db=None
    )
    assert np.allclose(block, full[m0 : m0 + length], atol=2e-13)
    assert metadata["evidence_class"] == "S1_synthetic_calibration"
    assert metadata["is_real_diiid_measurement"] is False


def test_published_lockin_context_is_not_synthetic_output() -> None:
    signal, metadata = generate_mse_synthetic_signal(115, snr_db=None)
    assert signal.shape == (115,)
    assert metadata["source_context"]["published_sample_rate_hz"] == 500_000.0
    assert metadata["source_context"]["published_analog_lockin_cutoff_hz"] == 500.0
    assert metadata["is_real_diiid_measurement"] is False



def test_reject_invalid_mse_parameters() -> None:
    with pytest.raises(ValueError):
        generate_mse_synthetic_signal(1)
    with pytest.raises(ValueError):
        analytic_tophat_fft(1.0, FS_DIIID_HZ, 0.0, 115, FS_DIIID_HZ)
    with pytest.raises(ValueError):
        build_analytic_fft_design_matrix(
            np.arange(8), 115, FS_DIIID_HZ,
            five_peak_frequencies(20_000.0, 23_470.0),
            five_peak_phases(0.17, -0.31), True,
        )

