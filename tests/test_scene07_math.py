from __future__ import annotations

import numpy as np
import pytest
from scipy.signal.windows import dpss

from dft_studio.experiments.scene_07_slepian_dpss_concentration import (
    SCENE_DURATION_SECONDS,
    SCENE_FRAME_COUNT,
    SCENE_FRAME_RATE,
    SHOT_DURATIONS_SECONDS,
    concentration_counts,
    dtft_energy_ratio,
    krd_bounds,
    multitaper_psd,
    nonconvex_2d_concentration,
    psd_to_db,
    prolate_matrix,
    slepian_eigensystem,
    synthetic_multitaper_signal,
)


def test_prolate_trace_and_counts() -> None:
    result = slepian_eigensystem(1000, 1.0 / 8.0)
    counts = concentration_counts(result.eigenvalues, 1e-3)

    assert result.trace == pytest.approx(250.0, abs=1e-12)
    assert result.trace_error < 1e-12
    assert counts.concentrated == 244
    assert counts.transition == 12
    assert counts.unconcentrated == 744
    assert counts.total == 1000
    assert result.orthogonality_error < 1e-12
    assert result.eigen_residual < 1e-10


def test_prolate_matrix_matches_sinc_definition() -> None:
    matrix = prolate_matrix(9, 0.125)
    indices = np.arange(9, dtype=np.float64)
    delta = indices[:, None] - indices[None, :]
    expected = np.empty_like(delta)
    off_diagonal = delta != 0
    expected[off_diagonal] = np.sin(2.0 * np.pi * 0.125 * delta[off_diagonal]) / (
        np.pi * delta[off_diagonal]
    )
    expected[~off_diagonal] = 0.25
    np.testing.assert_allclose(matrix, expected, atol=1e-15, rtol=1e-15)
    np.testing.assert_allclose(matrix, matrix.T, atol=0.0, rtol=0.0)


def test_krd_bounds_validity() -> None:
    reference = krd_bounds(1000, 1.0 / 8.0, 1e-3)
    assert reference["zhu_wakin"] == 1806
    assert reference["boulsane_et_al"] == 1000
    assert reference["fast_slepian"] == 185
    assert reference["krd_theorem_1"] == 14
    assert reference["krd_theorem_2"] == 23
    assert reference["raw"]["krd_theorem_2"] == pytest.approx(23.287028203765, abs=1e-10)

    for n_points, half_bw in (
        (256, 0.05),
        (512, 0.125),
        (1000, 0.125),
        (2048, 0.25),
    ):
        _tapers, ratios = dpss(
            n_points,
            n_points * half_bw,
            Kmax=n_points,
            sym=True,
            norm=2,
            return_ratios=True,
        )
        count = concentration_counts(np.asarray(ratios), 1e-3).transition
        bounds = krd_bounds(n_points, half_bw, 1e-3)
        assert count <= bounds["krd_theorem_1"]
        assert count <= bounds["krd_theorem_2"]


def test_dpss_energy_concentration_matches_independent_dtft_quadrature() -> None:
    result = slepian_eigensystem(1000, 1.0 / 8.0)
    for mode in (0, 244, 250, 300):
        measured = dtft_energy_ratio(result.eigenvectors[:, mode], 1.0 / 8.0)
        assert measured == pytest.approx(result.eigenvalues[mode], abs=1e-8)


def test_multitaper_psd_uses_orthogonal_tapers_and_mean() -> None:
    signal = synthetic_multitaper_signal(512)
    result = multitaper_psd(signal, nw=4.0, k_tapers=7, nfft=2048)

    assert result.frequencies.shape == (1025,)
    assert result.individual_psd.shape == (7, 1025)
    assert result.mean_psd.shape == (1025,)
    assert result.tapers.shape == (7, 512)
    np.testing.assert_allclose(
        result.tapers @ result.tapers.T,
        np.eye(7),
        atol=1e-11,
        rtol=1e-11,
    )
    np.testing.assert_allclose(
        result.mean_psd,
        np.mean(result.individual_psd, axis=0),
        atol=0.0,
        rtol=1e-14,
    )
    assert np.all(result.individual_psd >= 0.0)
    assert np.all(np.isfinite(result.mean_psd))


def test_nonconvex_2d_operator_has_orthonormal_modes_and_bounded_spectrum() -> None:
    result = nonconvex_2d_concentration(grid_size=18)
    mode_count = result.eigenvalues.size
    assert result.spatial_mask.sum() == mode_count
    assert result.eigenvectors.shape == (mode_count, mode_count)
    assert np.all(result.eigenvalues >= -1e-12)
    assert np.all(result.eigenvalues <= 1.0 + 1e-12)
    assert 0 <= result.transition_mode_index < mode_count
    np.testing.assert_allclose(
        result.eigenvectors.T @ result.eigenvectors,
        np.eye(mode_count),
        atol=1e-10,
        rtol=1e-10,
    )


def test_invalid_parameters_fail_early() -> None:
    with pytest.raises(ValueError):
        prolate_matrix(1, 0.125)
    with pytest.raises(ValueError):
        prolate_matrix(16, 0.5)
    with pytest.raises(ValueError):
        concentration_counts(np.array([0.2, 0.8]), 0.5)
    with pytest.raises(ValueError):
        dtft_energy_ratio(np.zeros(16), 0.125, nfft=1024)


def test_source_contour_loader_resamples_only_explicitly_closed_svg(tmp_path) -> None:
    from dft_studio.experiments.scene_07_slepian_dpss_concentration import load_source_contour

    svg = tmp_path / "closed-contour.svg"
    svg.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1500 1024">'
        '<path d="M 100 100 L 1400 100 L 1400 900 L 100 900 Z" />'
        "</svg>",
        encoding="utf-8",
    )
    geometry = load_source_contour(svg, sample_count=64)
    assert geometry.points.shape == (64, 2)
    assert geometry.perimeter_px == pytest.approx(4200.0)
    assert abs(geometry.signed_area_px2) == pytest.approx(1_040_000.0)
    assert np.linalg.norm(geometry.first_tangent) == pytest.approx(1.0)
    assert np.linalg.norm(geometry.first_normal) == pytest.approx(1.0)

    open_svg = tmp_path / "open-contour.svg"
    open_svg.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1500 1024">'
        '<path d="M 100 100 L 1400 100 L 1400 900" />'
        "</svg>",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="explicitly closed"):
        load_source_contour(open_svg, sample_count=64)


def test_psd_db_accepts_shared_reference_for_comparisons() -> None:
    first = np.array([0.0, 1.0, 0.1])
    second = np.array([0.0, 0.5, 0.2])
    reference = 1.0
    np.testing.assert_allclose(
        psd_to_db(first, reference_peak=reference),
        [-90.0, 0.0, -10.0],
    )
    np.testing.assert_allclose(
        psd_to_db(second, reference_peak=reference),
        [-90.0, -3.0102999566, -6.9897000434],
    )

  
def test_scene_07_master_timeline_is_exact() -> None:
    assert SHOT_DURATIONS_SECONDS == (34.0, 40.0, 45.0, 42.0, 44.0)
    assert sum(SHOT_DURATIONS_SECONDS) == SCENE_DURATION_SECONDS == 205.0
    assert SCENE_FRAME_RATE == 60
    assert SCENE_FRAME_COUNT == 12_300
