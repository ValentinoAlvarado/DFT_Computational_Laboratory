"""Mathematical and simulation acceptance tests for scene 10."""

import numpy as np
import pytest

from dft_studio.experiments.scene_10_frontier_energy_machines_control import (
    scene10_evidence_register,
    simulate_2dof_suspension_fdc,
    simulate_microgrid_drift_stfft,
    simulate_wind_farm_mallat,
)


def test_microgrid_frequency_drift_matches_contract() -> None:
    result = simulate_microgrid_drift_stfft()
    assert result.acquisition_sample_rate_hz == 100_000.0
    assert result.drift_time_s == pytest.approx(0.18)
    assert np.min(result.instantaneous_frequency_hz) >= 60.0
    assert np.max(result.instantaneous_frequency_hz) <= 64.0 + 1e-12
    assert np.isclose(result.instantaneous_frequency_hz[-1], 64.0, atol=1e-5)
    assert set(result.spectrogram_db) == {
        "mpm_schematic",
        "fixed_stfft",
        "standard_dft_12_cycles",
        "adaptive_stfft_oracle_s1",
    }
    assert all(values.shape[0] == 16 for values in result.spectrogram_db.values())


def test_adaptive_window_reduces_drift_leakage() -> None:
    result = simulate_microgrid_drift_stfft()
    fixed = result.leakage_db["fixed_25ms"]
    adaptive = result.leakage_db["adaptive_one_cycle_oracle_s1"]
    assert adaptive < -40.0
    assert adaptive < fixed - 20.0


def test_wind_transfer_magnitude_decay() -> None:
    result = simulate_wind_farm_mallat()
    assert result.omega_rad_s[-1] > result.omega_rad_s[0]
    assert result.transfer_magnitude[-1] < result.transfer_magnitude[0]
    # |G| ~ omega^(-5/6); double the high-frequency argument.
    omega = np.array([1.0e4, 2.0e4])
    tf = result.transfer_parameters["T_F_s"]
    vf = result.transfer_parameters["V_F"]
    magnitude = vf / np.power(1.0 + (omega * tf) ** 2, 5.0 / 12.0)
    assert magnitude[1] / magnitude[0] == pytest.approx(2.0 ** (-5.0 / 6.0), rel=2e-3)
    assert set(result.detail_scales).issuperset({"D1", "D2", "D3", "D4"})


def test_fbg_and_direct_drive_are_synthetic_and_bounded() -> None:
    from dft_studio.experiments.scene_10_frontier_energy_machines_control import (
        simulate_fbg_and_pmsm,
    )

    result = simulate_fbg_and_pmsm()
    assert result.evidence_class == "S1"
    assert result.fbg_features.shape == (12, 4)
    assert result.fbg_cluster_labels_synthetic.shape == (12,)
    assert result.fbg_silhouette_synthetic > 0.8
    assert np.array_equal(
        result.fbg_cluster_labels_synthetic, result.fbg_labels_synthetic
    )
    assert result.fbg_psd_by_regime.shape == (2, 512)
    assert np.all(np.isfinite(result.fbg_psd_by_regime))
    assert result.resonance_frequencies_hz.size == 3
    assert np.all(result.resonance_frequencies_hz <= 500.0)
    assert np.allclose(
        result.fitted_resonance_frequencies_hz, result.resonance_frequencies_hz, atol=1e-6
    )
    assert result.chirp_nls_rmse < 1e-8


def test_2dof_fdc_1hz_stability_and_acceleration_improvement() -> None:
    result = simulate_2dof_suspension_fdc(duration_s=25.0)
    fdc = result.sprung_acceleration_m_s2["fdc_stft_1hz"]
    passive = result.sprung_acceleration_m_s2["passive_c_max"]
    assert result.controller_update_hz == pytest.approx(1.0)
    assert np.all(np.isfinite(fdc))
    assert np.max(np.abs(fdc)) < 100.0
    assert (
        result.rms_sprung_acceleration_m_s2["fdc_stft_1hz"]
        < result.rms_sprung_acceleration_m_s2["passive_c_max"]
    )
    assert np.max(np.abs(result.sprung_displacement_m["fdc_stft_1hz"])) < 0.5
    assert np.isfinite(result.rms_suspension_travel_m["fdc_stft_1hz"])


def test_published_values_are_not_generated_as_local_measurements() -> None:
    register = scene10_evidence_register()
    assert register["classification"].startswith("Published values are source claims")
    assert register["fbg_generator"]["source_status"].startswith("Unresolved")
    assert register["suspension"]["reported_experiment_improvement_percent"]["SMA"] == 18.3