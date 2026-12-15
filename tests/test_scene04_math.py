from __future__ import annotations

import numpy as np
import pytest

from dft_studio.experiments.scene_04_periodogram_welch import (
    binary_sign_dither_psd,
    compute_welch_event_manual,
    compute_welch_manual,
    estimate_conditional_mean,
    event_based_windowed_dft,
    run_scene04_experiment,
    simulate_ar2_process,
)
from dft_studio.signals.fourier.spectral import periodogram


def _relative_variance(estimates: np.ndarray, band: np.ndarray) -> float:
    selected = estimates[:, band]
    means = np.mean(selected, axis=0)
    variances = np.var(selected, axis=0, ddof=1)
    return float(np.mean(variances / np.maximum(means**2, np.finfo(float).tiny)))


def test_welch_matches_scipy_and_preserves_parseval() -> None:
    scipy_signal = pytest.importorskip("scipy.signal")
    rng = np.random.default_rng(2026)
    x = rng.normal(size=8192)
    fs = 1000.0
    window = np.hanning(256)
    frequencies, actual, individual = compute_welch_manual(x, fs, 256, 128, window)
    scipy_f, expected = scipy_signal.welch(
        x,
        fs=fs,
        window=window,
        nperseg=256,
        noverlap=128,
        nfft=256,
        detrend=False,
        return_onesided=True,
        scaling="density",
        average="mean",
    )
    np.testing.assert_allclose(frequencies, scipy_f, rtol=0.0, atol=0.0)
    np.testing.assert_allclose(actual, expected, rtol=1e-12, atol=1e-12)
    assert individual.shape == (63, 129)
    df = fs / 256
    segment_powers = np.sum(individual, axis=1) * df
    starts = np.arange(63) * 128
    expected_powers = np.array(
        [
            np.sum((x[s : s + 256] * window) ** 2) / np.sum(window**2)
            for s in starts
        ]
    )
    np.testing.assert_allclose(segment_powers, expected_powers, rtol=1e-12, atol=1e-12)


def test_periodogram_relative_variance_does_not_decay_and_welch_reduces_it() -> None:
    rng = np.random.default_rng(314159)
    realizations = 100
    relative_by_length: list[float] = []
    for length in (512, 2048, 8192):
        ordinary = []
        for _ in range(realizations):
            x = rng.normal(size=length)
            _, estimate = periodogram(
                x, 1000.0, window="boxcar", detrend=False, scaling="density", one_sided=True
            )
            ordinary.append(estimate)
        ordinary_array = np.stack(ordinary)
        band = (np.fft.rfftfreq(length, d=1 / 1000.0) >= 220.0) & (
            np.fft.rfftfreq(length, d=1 / 1000.0) <= 420.0
        )
        relative_by_length.append(_relative_variance(ordinary_array, band))
    assert all(0.65 <= value <= 1.35 for value in relative_by_length)
    assert max(relative_by_length) / min(relative_by_length) < 1.8

    welch_estimates = []
    ordinary_estimates = []
    welch_freq = np.fft.rfftfreq(256, d=1 / 1000.0)
    for _ in range(realizations):
        x = rng.normal(size=8192)
        _, pxx = periodogram(
            x, 1000.0, window="boxcar", detrend=False, scaling="density", one_sided=True
        )
        _, pwelch, _ = compute_welch_manual(x, 1000.0, 256, 128, "hann")
        ordinary_estimates.append(pxx)
        welch_estimates.append(pwelch)
    freq = np.fft.rfftfreq(8192, d=1 / 1000.0)
    band = (freq >= 220.0) & (freq <= 420.0)
    ordinary_rel = _relative_variance(np.stack(ordinary_estimates), band)
    welch_band = (welch_freq >= 220.0) & (welch_freq <= 420.0)
    welch_rel = _relative_variance(np.stack(welch_estimates), welch_band)
    assert ordinary_rel / welch_rel > 15.0


def test_ar2_bank_has_two_documented_synthetic_resonances() -> None:
    x, frequencies, theoretical = simulate_ar2_process(8192, 1000.0, 42)
    assert np.max(np.abs(x)) <= 0.9000000001
    assert np.isclose(np.mean(x), 0.0, atol=1e-12)
    for target in (120.0, 165.0):
        band = (frequencies >= target - 3.0) & (frequencies <= target + 3.0)
        assert abs(frequencies[band][np.argmax(theoretical[band])] - target) <= 1.0
    assert theoretical.shape == frequencies.shape
    theoretical_power = float(np.sum(theoretical) * (1000.0 / 8192))
    assert np.isclose(theoretical_power, np.var(x), rtol=0.15)


def test_binary_sign_conditional_expectation_and_peak_locations() -> None:
    # Near-range-end values keep the finite Monte-Carlo maximum error within the
    # documentary 0.05 tolerance while still testing both signs and both polarities.
    x_probe = np.array([-0.95, -0.90, 0.90, 0.95])
    mean_estimate = estimate_conditional_mean(x_probe, 1.0, realizations=500, seed=1001)
    assert np.max(np.abs(mean_estimate - x_probe)) < 0.05

    experiment = run_scene04_experiment(seed=42)
    assert np.max(np.abs(experiment.binary_signal)) == 1.0
    assert experiment.binary_corrected_psd.shape == experiment.welch_psd.shape
    for target in (120.0, 165.0):
        low, high = target - 12.0, target + 12.0
        ref_band = (experiment.welch_frequencies_hz >= low) & (
            experiment.welch_frequencies_hz <= high
        )
        bin_band = (experiment.binary_frequencies_hz >= low) & (
            experiment.binary_frequencies_hz <= high
        )
        ref_peak = experiment.welch_frequencies_hz[ref_band][
            np.argmax(experiment.welch_psd[ref_band])
        ]
        binary_peak = experiment.binary_frequencies_hz[bin_band][
            np.argmax(experiment.binary_corrected_psd[bin_band])
        ]
        assert abs(binary_peak - ref_peak) <= 1000.0 / 256.0
    comparison_band = (experiment.welch_frequencies_hz >= 90.0) & (
        experiment.welch_frequencies_hz <= 195.0
    )
    correlation = np.corrcoef(
        experiment.welch_psd[comparison_band],
        experiment.binary_corrected_psd[comparison_band],
    )[0, 1]
    assert correlation > 0.90


def test_event_based_dft_matches_direct_windowed_dft() -> None:
    rng = np.random.default_rng(77)
    binary = np.where(rng.uniform(size=256) >= 0.5, 1.0, -1.0)
    window = np.hanning(256)
    event_spectrum = event_based_windowed_dft(binary, window)
    direct_spectrum = np.fft.fft(binary * window)
    np.testing.assert_allclose(event_spectrum, direct_spectrum, rtol=1e-12, atol=1e-12)

    frequencies, event_psd, _ = compute_welch_event_manual(binary, 1000.0, 256, 128, "hann")
    direct_frequencies, direct_psd, _ = compute_welch_manual(binary, 1000.0, 256, 128, "hann")
    np.testing.assert_allclose(frequencies, direct_frequencies, rtol=0.0, atol=0.0)
    np.testing.assert_allclose(event_psd, direct_psd, rtol=1e-12, atol=1e-12)


def test_one_bit_lag_zero_correction_is_not_just_a_scale() -> None:
    x, _, _ = simulate_ar2_process(8192, 1000.0, 42)
    frequencies, corrected, binary = binary_sign_dither_psd(x, 1.0, 1000.0, 256, 128, 142)
    assert frequencies.size == corrected.size
    raw_frequencies, raw, _ = compute_welch_manual(binary, 1000.0, 256, 128, "hann")
    window = np.hanning(256)
    window_energy = np.sum(window**2)
    corrected_segments = []
    for start in range(0, x.size - 256 + 1, 128):
        x_segment = x[start : start + 256]
        y_segment = binary[start : start + 256]
        segment_raw = np.abs(np.fft.rfft(y_segment * window)) ** 2 / (
            1000.0 * window_energy
        )
        segment_raw[1:-1] *= 2.0
        bias = np.sum(window**2 * (1.0 - x_segment**2)) / window_energy
        floor = np.full_like(segment_raw, 2.0 * bias / 1000.0)
        floor[0] = bias / 1000.0
        floor[-1] = bias / 1000.0
        corrected_segments.append(segment_raw - floor)
    expected = np.mean(corrected_segments, axis=0)
    np.testing.assert_allclose(corrected, expected, rtol=1e-12, atol=1e-12)
    assert not np.allclose(corrected, raw)
    np.testing.assert_allclose(frequencies, raw_frequencies, rtol=0.0, atol=0.0)


def test_invalid_parameters_fail_loudly() -> None:
    with pytest.raises(ValueError):
        simulate_ar2_process(100, 1000.0, 42)
    with pytest.raises(ValueError):
        compute_welch_manual(np.ones(512), 1000.0, 256, 0, "hann")
    with pytest.raises(ValueError):
        binary_sign_dither_psd(np.array([0.0, 1.1] * 128), 1.0, 1000.0, 64, 32)


def test_sc03_boundary_state_is_preserved_bit_for_bit() -> None:
    experiment = run_scene04_experiment(seed=42)
    # This is the exact generation contract in SC03's committed source module:
    # run_scene03_experiment(seed=2026), default_rng(2026), 256 N(0,1) samples.
    expected_signal = np.random.default_rng(2026).normal(0.0, 1.0, size=256)
    expected_spectrum = np.abs(np.fft.rfft(expected_signal))
    np.testing.assert_array_equal(experiment.incoming_sc03_signal, expected_signal)
    np.testing.assert_array_equal(experiment.incoming_sc03_spectrum, expected_spectrum)
    np.testing.assert_array_equal(experiment.incoming_sc03_bin_index, np.arange(129))