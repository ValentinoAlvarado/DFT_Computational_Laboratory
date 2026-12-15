# ruff: noqa: I001
from __future__ import annotations

from pathlib import Path

import numpy as np

from dft_studio.experiments.scene_08_nautilus import (
    SCENE_DURATION_SECONDS,
    SCENE_FPS,
    SCENE_FRAME_COUNT,
    SHOT_DURATIONS_SECONDS,
    SHOT_FRAME_COUNTS,
    analyze_nautilus_contour,
    epicycle_partial_sum,
    select_epicycle_terms,
)


ASSET = (
    Path(__file__).resolve().parents[1]
    / "assets/digital-twin/nautilus/nautilus_outer_silhouette_v3.svg"
)


def _analysis():
    return analyze_nautilus_contour(ASSET, n_samples=4096, ray_count=3600)


def test_available_asset_is_reported_as_simplified_svg_not_binary_mask() -> None:
    result = _analysis()
    assert result.source_kind == "simplified_source_derived_svg_boundary_not_binary_mask"
    assert result.source_dimensions == (1500, 1024)
    assert result.source_vertex_count > 400
    assert result.points_xy.shape == (result.source_vertex_count, 2)
    assert np.isfinite(result.points_xy).all()
    assert result.area > 0.0
    assert result.perimeter > 0.0


def test_centroids_and_inertia_tensors_are_independently_computed() -> None:
    result = _analysis()
    assert result.boundary_centroid_xy.shape == (2,)
    assert result.area_centroid_xy.shape == (2,)
    assert result.centroid_separation_px > 100.0
    assert result.covariance_boundary.shape == (2, 2)
    assert result.covariance_area.shape == (2, 2)
    np.testing.assert_allclose(result.covariance_boundary, result.covariance_boundary.T, atol=1e-10)
    np.testing.assert_allclose(result.covariance_area, result.covariance_area.T, atol=1e-8)
    assert result.inertia_axis_difference_deg >= 0.0


def test_uniform_arclength_parameterization_has_4096_samples() -> None:
    result = _analysis()
    assert result.parameter.shape == (4096,)
    assert result.samples_xy.shape == (4096, 2)
    np.testing.assert_allclose(np.diff(result.parameter), 1.0 / 4096, atol=1e-14)
    assert result.parameter[0] == 0.0
    assert result.parameter[-1] < 1.0
    assert abs(result.ds - result.perimeter / 4096) < 1e-12


def test_polar_ray_casting_uses_polygon_intersections_from_both_centroids() -> None:
    result = _analysis()
    assert result.polar_rays_area.shape == (3600,)
    assert result.polar_rays_boundary.shape == (3600,)
    assert np.count_nonzero(result.polar_rays_area > 1) > 0
    assert np.count_nonzero(result.polar_rays_boundary > 1) > 0
    assert result.polar_rays_area.max() >= 3
    assert result.polar_rays_boundary.max() >= 3


def test_signed_bilateral_fourier_is_asymmetric_and_parseval_exact() -> None:
    result = _analysis()
    by_k = dict(zip(result.fourier_indices.tolist(), result.coefficients.tolist(), strict=True))
    assert abs(by_k[1]) > abs(by_k[-1])
    assert abs(by_k[10]) < abs(by_k[-10])
    assert result.parseval_relative_error < 1e-12
    assert result.rms_error_k256 < 1.0
    assert result.max_error_k256 >= result.rms_error_k256


def test_fourier_truncation_error_is_measured_for_required_orders() -> None:
    result = _analysis()
    assert set(result.reconstruction_rms) == {1, 8, 32, 64, 128, 256}
    errors = [result.reconstruction_rms[k] for k in (1, 8, 32, 64, 128, 256)]
    assert all(np.isfinite(errors))
    assert all(b < a for a, b in zip(errors, errors[1:], strict=False))
    # This is the SVG's measured error, not a claim that the unavailable mask gives 0.78 px.
    assert np.isclose(result.rms_error_k256, result.reconstruction_rms[256])


def test_gaussian_regularization_is_finite_and_reduces_p95_for_svg() -> None:
    result = _analysis()
    assert np.allclose(np.abs(result.frenet_tangent), 1.0, atol=1e-8)
    assert np.allclose(np.abs(result.frenet_normal), 1.0, atol=1e-8)
    assert np.allclose(result.frenet_normal, 1j * result.frenet_tangent, atol=1e-10)
    assert np.isfinite(result.curvature_raw).all()
    assert all(np.isfinite(values).all() for values in result.curvature_by_sigma.values())
    p95 = [result.curvature_p95_by_sigma[sigma] for sigma in (1.0, 2.0, 4.0, 8.0)]
    assert all(b < a for a, b in zip(p95, p95[1:], strict=False))


def test_epicycle_chain_selects_exactly_256_signed_bilateral_terms() -> None:
    result = _analysis()
    indices, coefficients = select_epicycle_terms(result.fourier_indices, result.coefficients, 256)
    assert indices.shape == coefficients.shape == (256,)
    assert indices[:5].tolist() == [0, 1, -1, 2, -2]
    chain = epicycle_partial_sum(result.fourier_indices, result.coefficients, 0.37, count=513)
    assert chain.shape == (514,)
    assert abs(chain[-1] - result.reconstruct(np.array([0.37]), order=256)[0]) < 1e-10


def test_scene_timeline_is_exactly_205_seconds_and_12300_frames() -> None:
    assert SHOT_DURATIONS_SECONDS == (36, 44, 40, 50, 35)
    assert SHOT_FRAME_COUNTS == (2160, 2640, 2400, 3000, 2100)
    assert sum(SHOT_DURATIONS_SECONDS) == SCENE_DURATION_SECONDS == 205
    assert sum(SHOT_FRAME_COUNTS) == SCENE_FRAME_COUNT == 12300
    assert SCENE_FRAME_COUNT / SCENE_FPS == SCENE_DURATION_SECONDS
