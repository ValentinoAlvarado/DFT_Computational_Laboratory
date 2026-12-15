"""Mathematical acceptance tests for the scene-11 S1 experiments."""

from __future__ import annotations

import numpy as np

from dft_studio.experiments.scene_11_frontier_biosignals import (
    bayesian_kspace_interpolation_demo,
    bayesian_ridge_posterior,
    binary_dft_from_switch_events,
    binary_stochastic_welch_psd,
    complex_to_real_block_matrix,
    fresnel_thz_ifd_demo,
    kspace_subsampling_aliasing_demo,
    mimo_sar_kw_synthetic_demo,
    oam_fresnel_modes,
    run_one_bit_welch_experiment,
    ssvep_zero_padding_psd,
    source_metric_register,
    voronoi_uv_partition,
)


def test_zero_padding_preserves_mainlobe_width() -> None:
    native = ssvep_zero_padding_psd(250.0, 0.5, 125, [11.6, 11.8, 12.0])
    padded = ssvep_zero_padding_psd(250.0, 0.5, 1000, [11.6, 11.8, 12.0])

    assert native["sample_count"] == 125
    assert native["native_grid_spacing_hz"] == 2.0
    assert padded["padded_grid_spacing_hz"] == 0.25
    assert np.allclose(
        native["mainlobe_3db_width_hz"],
        padded["mainlobe_3db_width_hz"],
        rtol=0.0,
        atol=1e-12,
    )
    assert np.all(np.abs(padded["mean_peak_padded_hz"] - [11.6, 11.8, 12.0]) <= 0.125)
    assert np.all(padded["mean_peak_native_hz"] == 12.0)
    assert padded["physical_resolution_changed"] is False


def test_one_bit_dither_conditional_expectation() -> None:
    amplitudes = np.asarray([-0.9, -0.5, 0.0, 0.35, 0.8])
    rng = np.random.default_rng(2026)
    trials = 10_000
    dither = rng.uniform(-1.0, 1.0, size=(trials, amplitudes.size))
    observed_mean = np.mean(np.where(amplitudes[None, :] + dither >= 0.0, 1.0, -1.0), axis=0)
    assert np.allclose(observed_mean, amplitudes, atol=0.02, rtol=0.0)


def test_one_bit_welch_has_32_segments_and_spectral_agreement() -> None:
    result = run_one_bit_welch_experiment(nperseg=256, segment_count=32, seed=11)
    assert result.binary_sequence.dtype == np.int8
    assert set(np.unique(result.binary_sequence)) == {-1, 1}
    assert result.spectral_correlation > 0.95
    assert result.switch_indices.size > 0


def test_event_sum_dft_matches_direct_fft() -> None:
    rng = np.random.default_rng(17)
    values = np.where(rng.uniform(size=257) >= 0.5, 1, -1).astype(np.int8)
    assert np.allclose(binary_dft_from_switch_events(values), np.fft.fft(values), atol=1e-10)


def test_kspace_subsampling_foldover() -> None:
    result = kspace_subsampling_aliasing_demo((128, 128), accel=2)
    assert result["max_foldover_error"] < 1e-12
    assert np.allclose(result["folded_image"], result["expected_folded_image"], atol=1e-12)


def test_kspace_foldover_general_acceleration() -> None:
    for acceleration in (2, 4, 8):
        result = kspace_subsampling_aliasing_demo((128, 128), accel=acceleration)
        assert result["max_foldover_error"] < 1e-12


def test_complex_matrix_real_block_isomorphism() -> None:
    rng = np.random.default_rng(5)
    matrix = rng.normal(size=(4, 3)) + 1j * rng.normal(size=(4, 3))
    vector = rng.normal(size=3) + 1j * rng.normal(size=3)
    block = complex_to_real_block_matrix(matrix)
    stacked = np.concatenate((vector.real, vector.imag))
    actual = block @ stacked
    expected = matrix @ vector
    assert np.allclose(actual[:4], expected.real)
    assert np.allclose(actual[4:], expected.imag)


def test_bayesian_ridge_posterior_is_finite_and_symmetric() -> None:
    rng = np.random.default_rng(19)
    design = rng.normal(size=(24, 6))
    observations = rng.normal(size=24)
    mean, covariance = bayesian_ridge_posterior(design, observations)
    assert mean.shape == (6,)
    assert covariance.shape == (6, 6)
    assert np.all(np.isfinite(mean))
    assert np.allclose(covariance, covariance.T, atol=1e-12)
    assert np.min(np.linalg.eigvalsh(covariance)) > 0


def test_voronoi_partition_covers_grid() -> None:
    for layout in ("y", "random"):
        result = voronoi_uv_partition(layout=layout, grid_size=64)
        assert result["voronoi_labels"].shape == (64, 64)
        assert np.isclose(np.sum(result["cell_area_fractions"]), 1.0)
        assert np.all(result["cell_area_fractions"] > 0)


def test_inverse_fresnel_reduces_error() -> None:
    result = fresnel_thz_ifd_demo()
    assert result.nmse_before > 0
    assert result.nmse_after < 1e-20


def test_synthetic_mimo_sar_phase_decoupling_reconstructs_volume() -> None:
    result = mimo_sar_kw_synthetic_demo()
    assert result["relative_reconstruction_error"] < 1e-12


def test_oam_modes_cover_requested_planes() -> None:
    result = oam_fresnel_modes(size=32)
    assert result["modes"] == (0, 2, -4)
    assert result["distances_m"] == (0.1, 0.11, 0.12)
    for mode in result["modes"]:
        assert set(result["fields"][mode]) == {0.1, 0.11, 0.12}



def test_scene_manifest_and_transition_have_exact_time_budget() -> None:
    import json
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    scene = json.loads(
        (root / "production/manifests/pelicula_41m36/scenes/SC11.json").read_text(
            encoding="utf-8"
        )
    )
    transition = json.loads(
        (root / "production/manifests/pelicula_41m36/transitions/SC11.json").read_text(
            encoding="utf-8"
        )
    )
    assert scene["timecode"]["duration_seconds"] == 210.0
    assert scene["render"]["frame_count"] == 12_600
    assert sum(shot["duration_seconds"] for shot in scene["shots"]) == 210
    assert transition["timing"]["scene_frame_count_at_60fps"] == 12_600
    assert scene["output_contract"]["scene_id"] == "SC12"


def test_one_bit_psd_respects_requested_sample_rate() -> None:
    signal = 0.5 * np.sin(2.0 * np.pi * 17.0 * np.arange(1024) / 512.0)
    frequency, corrected, reference = binary_stochastic_welch_psd(
        signal, 1.0, 256, 23, sample_rate_hz=512.0
    )
    assert frequency[-1] == 256.0
    assert corrected.shape == reference.shape == frequency.shape


def test_publication_metrics_are_separate_from_s1_outputs() -> None:
    metrics = source_metric_register()
    assert metrics["ssvep_beta_1s"]["source_status"].startswith("verified")
    assert metrics["mimo_sar_0_1_thz"]["source_status"].endswith("not_yet_located")
    assert metrics["nasr_uv"]["source_status"] == "primary_source_locator_pending"
    assert "not computed or validated" in metrics["policy"]


def test_bayesian_kspace_interpolation_improves_synthetic_foldover() -> None:
    result = bayesian_kspace_interpolation_demo((32, 32), accel=4)
    assert result["observed_rows_preserved"] is True
    assert result["posterior_image"].shape == (32, 32)
    assert result["posterior_nmse"] < result["zero_filled_nmse"]