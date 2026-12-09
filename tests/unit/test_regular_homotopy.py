from __future__ import annotations

import itertools

import numpy as np
import pytest

from dft_studio.mathematics.regular_homotopy import (
    corrugate_planar_curve,
    gauss_map_degree,
    guide_corrugation_displacement,
    immersion_diagnostics,
    latitude_ribbon,
    sphere_parameter_partials,
    sphere_parameterization,
    turning_number,
)


def _circle(samples: int = 2048, orientation: int = 1) -> np.ndarray:
    parameter = np.linspace(0.0, 2.0 * np.pi, samples, endpoint=False)
    return np.column_stack((np.cos(parameter), orientation * np.sin(parameter)))


def _oriented_tetrahedron() -> tuple[np.ndarray, np.ndarray]:
    vertices = np.asarray(
        [
            [1.0, 1.0, 1.0],
            [-1.0, -1.0, 1.0],
            [-1.0, 1.0, -1.0],
            [1.0, -1.0, -1.0],
        ],
        dtype=np.float64,
    )
    vertices /= np.linalg.norm(vertices, axis=1, keepdims=True)
    faces = []
    for indices in itertools.combinations(range(4), 3):
        a, b, c = vertices[list(indices)]
        if np.dot(np.cross(b - a, c - a), (a + b + c) / 3.0) < 0.0:
            indices = (indices[0], indices[2], indices[1])
        faces.append(indices)
    return vertices, np.asarray(faces, dtype=np.int64)


def test_turning_number_matches_circle_orientation() -> None:
    assert turning_number(_circle(orientation=1)) == 1
    assert turning_number(_circle(orientation=-1)) == -1


def test_turning_number_of_figure_eight_is_zero() -> None:
    parameter = np.linspace(0.0, 2.0 * np.pi, 4096, endpoint=False)
    figure_eight = np.column_stack((np.sin(parameter), np.sin(2.0 * parameter)))
    assert turning_number(figure_eight) == 0


def test_turning_number_rejects_a_curve_with_unresolved_tangent() -> None:
    degenerate = np.zeros((64, 2), dtype=np.float64)
    with pytest.raises(ValueError, match="zero or unresolved tangent"):
        turning_number(degenerate)


def test_guide_corrugation_is_endpoint_anchored_and_amplitude_scaled() -> None:
    parameter = np.linspace(0.0, 1.0, 1001)
    small = guide_corrugation_displacement(parameter, amplitude=0.1, waves=4)
    large = guide_corrugation_displacement(parameter, amplitude=0.2, waves=4)
    np.testing.assert_allclose(small[[0, -1]], 0.0, atol=1e-12)
    np.testing.assert_allclose(large, 2.0 * small, atol=1e-12)
    assert np.max(np.linalg.norm(small, axis=1)) > 0.1


def test_corrugation_direction_is_a_rigid_planar_rotation() -> None:
    parameter = np.linspace(0.0, 1.0, 257)
    horizontal = guide_corrugation_displacement(
        parameter, amplitude=0.12, waves=3, direction_angle=0.0
    )
    rotated = guide_corrugation_displacement(
        parameter, amplitude=0.12, waves=3, direction_angle=np.pi / 2.0
    )
    rotation = np.asarray([[0.0, -1.0], [1.0, 0.0]])
    np.testing.assert_allclose(rotated, horizontal @ rotation.T, atol=2e-12)


def test_corrugate_planar_curve_preserves_sample_shape() -> None:
    parameter = np.linspace(0.0, 1.0, 257)
    curve = np.column_stack((parameter, 0.15 * np.sin(2.0 * np.pi * parameter)))
    result = corrugate_planar_curve(curve, parameter, amplitude=0.08, waves=5)
    assert result.shape == curve.shape
    np.testing.assert_allclose(result[[0, -1]], curve[[0, -1]], atol=1e-12)


def test_sphere_parameterization_has_constant_radius() -> None:
    theta, phi = np.meshgrid(
        np.linspace(0.0, np.pi, 41),
        np.linspace(0.0, 2.0 * np.pi, 53, endpoint=False),
        indexing="ij",
    )
    points = sphere_parameterization(theta, phi, radius=2.75)
    np.testing.assert_allclose(np.linalg.norm(points, axis=-1), 2.75, atol=2e-12)


def test_sphere_partials_satisfy_analytic_immersion_condition_away_from_poles() -> None:
    theta, phi = np.meshgrid(
        np.linspace(0.08, np.pi - 0.08, 31),
        np.linspace(0.0, 2.0 * np.pi, 47, endpoint=False),
        indexing="ij",
    )
    partial_theta, partial_phi = sphere_parameter_partials(theta, phi, radius=1.7)
    report = immersion_diagnostics(partial_theta, partial_phi)
    assert report.is_immersion_on_sample
    assert report.minimum_area_jacobian > 0.0
    expected_minimum = 1.7**2 * np.sin(0.08)
    assert report.minimum_area_jacobian == pytest.approx(expected_minimum, rel=2e-2)


def test_latitude_ribbon_has_constant_height_and_expected_radius() -> None:
    latitude = np.pi / 6.0
    azimuth = np.linspace(0.0, 2.0 * np.pi, 512, endpoint=False)
    ribbon = latitude_ribbon(latitude, azimuth, radius=3.0)
    np.testing.assert_allclose(ribbon[:, 2], 3.0 * np.sin(latitude), atol=1e-12)
    np.testing.assert_allclose(
        np.linalg.norm(ribbon[:, :2], axis=1),
        3.0 * np.cos(latitude),
        atol=1e-12,
    )


def test_gauss_map_degree_of_oriented_sphere_mesh_is_one() -> None:
    normals, faces = _oriented_tetrahedron()
    report = gauss_map_degree(normals, faces)
    assert report.is_integer_degree
    assert report.nearest_integer == 1
    assert report.degree == pytest.approx(1.0, abs=1e-12)


def test_reversing_domain_orientation_reverses_gauss_degree() -> None:
    normals, faces = _oriented_tetrahedron()
    report = gauss_map_degree(normals, faces[:, ::-1])
    assert report.is_integer_degree
    assert report.nearest_integer == -1
    assert report.degree == pytest.approx(-1.0, abs=1e-12)


def test_antipodal_endpoint_keeps_the_oriented_gauss_normal_map() -> None:
    parameter = np.linspace(0.15, np.pi - 0.15, 19)
    azimuth = np.linspace(0.0, 2.0 * np.pi, 23, endpoint=False)
    theta, phi = np.meshgrid(parameter, azimuth, indexing="ij")
    du, dv = sphere_parameter_partials(theta, phi)
    anti_du, anti_dv = -du, -dv
    initial_normals = np.cross(du, dv)
    final_normals = np.cross(anti_du, anti_dv)
    initial_unit = initial_normals / np.linalg.norm(initial_normals, axis=-1, keepdims=True)
    final_unit = final_normals / np.linalg.norm(final_normals, axis=-1, keepdims=True)
    np.testing.assert_allclose(final_unit, initial_unit, atol=2e-12)


def test_immersion_diagnostics_detect_rank_loss() -> None:
    du = np.asarray([[1.0, 0.0, 0.0], [1.0, 0.0, 0.0]])
    dv = np.asarray([[0.0, 1.0, 0.0], [2.0, 0.0, 0.0]])
    report = immersion_diagnostics(du, dv)
    assert not report.is_immersion_on_sample
    assert report.violating_fraction == pytest.approx(0.5)


def test_sphere_parameterization_rejects_invalid_domain_and_radius() -> None:
    with pytest.raises(ValueError, match="positive"):
        sphere_parameterization(0.5, 0.5, radius=0.0)
    with pytest.raises(ValueError, match="polar_angle"):
        sphere_parameterization(np.pi + 0.1, 0.0)



def test_monorail_curve_has_positive_turning_number() -> None:
    parameter = np.linspace(0.0, 2.0 * np.pi, 2048, endpoint=False)
    coefficient = 0.25
    curve = np.column_stack(
        (
            np.cos(parameter) + coefficient * np.cos(3.0 * parameter),
            np.sin(parameter) - coefficient * np.sin(3.0 * parameter),
        )
    )
    assert turning_number(curve) == 1
