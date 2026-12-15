"""Mathematical and numerical acceptance tests for film Scene 09."""

from __future__ import annotations

import numpy as np
import pytest

from dft_studio.experiments.scene_09_z_plane_filters import (
    MAF_WINDOWS_ALTERNATIVE_S,
    MAF_WINDOWS_SELECTED_S,
    _second_order_iir_notch,
    _symmetric_fir_lowpass,
    _zpk_from_zinv_coefficients,
    bilinear_transform_coefficients,
    exponential_s_to_z,
    first_order_causal_impulses,
    make_microgrid_transition_signal,
    mobius_s_to_z,
    moving_average_transfer_z,
    pole_zero_freq_response,
    roc_regions_for_two_poles,
    run_scene09_experiment,
    second_order_state_space,
    state_space_freq_response,
)
from dft_studio.signals.z_transform.lti import (
    frequency_response,
    moving_average_cascade_coefficients,
)


def test_mobius_maps_left_half_plane_to_disk_and_axis_to_circle() -> None:
    ts = 1.0 / 1_000.0
    left_half_plane = np.array([-20 + 30j, -100 + 450j, -700 - 200j])
    mapped_lhp = mobius_s_to_z(left_half_plane, ts)
    assert np.all(np.abs(mapped_lhp) < 1.0)
    imaginary_axis = 1j * np.linspace(-2_000.0, 2_000.0, 101)
    np.testing.assert_allclose(np.abs(mobius_s_to_z(imaginary_axis, ts)), 1.0, atol=8e-16, rtol=0.0)


def test_exponential_map_preserves_radial_stability_relation() -> None:
    mapped = exponential_s_to_z(np.array([-1 + 4j, -50 + 9j, 0 + 3j]), 0.01)
    assert np.all(np.abs(mapped[:2]) < 1.0)
    assert np.isclose(abs(mapped[2]), 1.0)


def test_bilinear_coefficients_match_scipy_reference() -> None:
    scipy_signal = pytest.importorskip("scipy.signal")
    cutoff = 2.0 * np.pi * 100.0
    numerator_s = np.array([cutoff**2])
    denominator_s = np.array([1.0, np.sqrt(2.0) * cutoff, cutoff**2])
    actual_b, actual_a = bilinear_transform_coefficients(numerator_s, denominator_s, 1_000.0)
    expected_b, expected_a = scipy_signal.bilinear(numerator_s, denominator_s, fs=1_000.0)
    np.testing.assert_allclose(actual_b, expected_b, atol=2e-15, rtol=2e-15)
    np.testing.assert_allclose(actual_a, expected_a, atol=2e-15, rtol=2e-15)


def test_pole_zero_response_matches_polynomial_and_state_space() -> None:
    result = run_scene09_experiment(1_001)
    direct = frequency_response(result.iir_b, result.iir_a, result.omega_rad_per_sample)
    geom_mag, geom_phase = pole_zero_freq_response(
        result.omega_rad_per_sample, result.iir_zeros, result.iir_poles, result.iir_gain
    )
    np.testing.assert_allclose(geom_mag, np.abs(direct), atol=1e-8, rtol=1e-8)
    np.testing.assert_allclose(
        np.exp(1j * geom_phase), direct / np.maximum(np.abs(direct), 1e-15), atol=1e-8
    )
    A, B, C, D = second_order_state_space(result.iir_b, result.iir_a)
    state_response = state_space_freq_response(A, B, C, D, result.omega_rad_per_sample)
    np.testing.assert_allclose(state_response, direct, atol=1e-8, rtol=1e-8)


def test_roc_encodes_causality_and_bibo_stability() -> None:
    causal, anticausal, bilateral = roc_regions_for_two_poles([0.65, 1.15])
    assert causal.causal and not causal.bibo_stable
    assert anticausal.bibo_stable and not anticausal.causal
    assert bilateral.bibo_stable and not bilateral.causal
    assert bilateral.unit_circle_in_roc


def test_first_order_impulses_distinguish_stable_marginal_and_unstable() -> None:
    _, responses = first_order_causal_impulses((0.85, 1.0, 1.12), n_samples=64)
    assert np.all(np.diff(responses[0]) < 0)
    np.testing.assert_allclose(responses[1], 1.0)
    assert responses[2, -1] > 1.12**60


def test_maf_has_removable_dc_singularity_and_unit_dc_gain() -> None:
    z = np.exp(1j * np.linspace(-np.pi, np.pi, 101))
    response = moving_average_transfer_z(25, z)
    assert np.max(np.abs(response)) <= 1.0 + 1e-12
    assert np.isclose(moving_average_transfer_z(25, 1.0), 1.0)


def test_three_maf_cascade_suppresses_60_120_180_hz() -> None:
    result = run_scene09_experiment(1_001)
    assert np.all(result.maf_harmonic_db < -1.0)
    assert np.isclose(np.sum(moving_average_cascade_coefficients(result.maf_stage_lengths)), 1.0)
    assert result.maf_stage_lengths == (25, 50, 25)


def test_microgrid_transition_drifts_60_to_64_hz() -> None:
    result = run_scene09_experiment(1_001).microgrid
    assert np.isclose(result.instantaneous_frequency_hz[0], 60.0)
    assert np.isclose(result.instantaneous_frequency_hz[-1], 64.0)
    assert result.spectrum_magnitude.max() <= 1.0 + 1e-12


def test_fir_symmetric_coefficients_have_linear_phase() -> None:
    coefficients = _symmetric_fir_lowpass(31, 0.22 * np.pi)
    np.testing.assert_allclose(coefficients, coefficients[::-1], atol=1e-14)
    assert np.isclose(coefficients.sum(), 1.0)


def test_second_order_notch_has_unit_circle_zeros_and_stable_poles() -> None:
    b, a = _second_order_iir_notch(2 * np.pi * 60 / 1_000)
    zeros, poles, _ = _zpk_from_zinv_coefficients(b, a)
    np.testing.assert_allclose(np.abs(zeros), 1.0, atol=1e-12)
    assert np.all(np.abs(poles) < 1.0)


def test_frequency_response_phase_and_magnitude_are_finite() -> None:
    result = run_scene09_experiment(1_001)
    assert np.all(np.isfinite(result.iir_magnitude))
    assert np.all(np.isfinite(result.fir_magnitude))
    assert np.all(np.isfinite(result.iir_phase_rad))
    assert np.all(np.isfinite(result.fir_phase_rad))
