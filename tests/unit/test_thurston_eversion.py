from __future__ import annotations

import numpy as np
import pytest

from dft_studio.mathematics.thurston_eversion import (
    ThurstonEversionParameters,
    evaluate_eversion_mesh,
    evaluate_patch,
    evaluate_surface,
    phase_state,
    validate_eversion_sweep,
)


@pytest.mark.parametrize(
    ("time", "expected_phase"),
    [
        (0.0, "corrugate"),
        (0.0999, "corrugate"),
        (0.10, "push_through"),
        (0.2299, "push_through"),
        (0.23, "twist"),
        (0.5999, "twist"),
        (0.60, "unpush"),
        (0.9299, "unpush"),
        (0.93, "uncorrugate"),
        (1.0, "uncorrugate"),
    ],
)
def test_phase_schedule_matches_the_thurston_stage_boundaries(
    time: float,
    expected_phase: str,
) -> None:
    assert phase_state(time).name == expected_phase


def test_patch_is_finite_and_has_expected_shape_for_broadcast_grids() -> None:
    u = np.linspace(0.0, 1.0, 31)[:, None]
    v = np.linspace(0.0, 1.0, 17)[None, :]
    points = evaluate_patch(u, v, 0.47)
    assert points.shape == (31, 17, 3)
    assert np.isfinite(points).all()


def test_initial_surface_is_the_standard_sphere() -> None:
    u = np.linspace(0.0, 2.0, 17)
    s = np.arange(48, dtype=np.float64) / 48
    U, S = np.meshgrid(u, s, indexing="ij")
    points = evaluate_surface(U, S, 0.0)

    theta = np.pi * U / 2.0
    phi = 2.0 * np.pi * S
    expected = np.stack(
        (
            np.sin(theta) * np.sin(phi),
            np.sin(theta) * np.cos(phi),
            np.cos(theta),
        ),
        axis=-1,
    )
    np.testing.assert_allclose(points, expected, atol=2e-10, rtol=2e-10)


def test_final_surface_is_the_antipodal_sphere_with_reversed_orientation() -> None:
    u = np.linspace(0.0, 2.0, 17)
    s = np.arange(48, dtype=np.float64) / 48
    U, S = np.meshgrid(u, s, indexing="ij")
    initial = evaluate_surface(U, S, 0.0)
    final = evaluate_surface(U, S, 1.0)
    np.testing.assert_allclose(final, -initial, atol=2e-10, rtol=2e-10)


@pytest.mark.parametrize("time", [0.0, 0.1, 0.23, 0.6, 0.93, 1.0])
def test_surface_is_continuous_at_strip_and_hemisphere_seams(time: float) -> None:
    eps = 1e-6
    azimuth = np.linspace(0.0, 1.0, 31, endpoint=False)
    for strip in range(8):
        seam = strip / 8.0
        left = evaluate_surface(
            np.full_like(azimuth, 0.55),
            np.full_like(azimuth, seam - eps),
            time,
        )
        right = evaluate_surface(
            np.full_like(azimuth, 0.55),
            np.full_like(azimuth, seam + eps),
            time,
        )
        assert np.max(np.linalg.norm(left - right, axis=1)) < 1e-3

    equator_left = evaluate_surface(
        np.full_like(azimuth, 1.0 - eps),
        azimuth,
        time,
    )
    equator_right = evaluate_surface(
        np.full_like(azimuth, 1.0 + eps),
        azimuth,
        time,
    )
    assert np.max(np.linalg.norm(equator_left - equator_right, axis=1)) < 1e-3


def test_mesh_is_closed_oriented_and_has_spherical_euler_characteristic() -> None:
    mesh = evaluate_eversion_mesh(0.42, u_samples=25, azimuth_samples=64)
    vertex_count = mesh.vertices.shape[0]
    edge_count = 3 * mesh.faces.shape[0] // 2
    euler_characteristic = vertex_count - edge_count + mesh.faces.shape[0]
    assert euler_characteristic == 2
    assert mesh.faces.shape[1] == 3
    assert np.isfinite(mesh.vertices).all()
    assert np.isfinite(mesh.normals).all()
    np.testing.assert_allclose(
        np.linalg.norm(mesh.normals, axis=1),
        1.0,
        atol=2e-10,
    )


@pytest.mark.parametrize("time", [0.0, 0.05, 0.1, 0.23, 0.4, 0.6, 0.8, 0.93, 0.97, 1.0])
def test_each_thurston_stage_sample_retains_rank_two_and_gauss_degree(time: float) -> None:
    mesh = evaluate_eversion_mesh(time, u_samples=31, azimuth_samples=64)
    assert mesh.immersion.is_immersion_on_sample
    assert mesh.immersion.minimum_sine_angle > 0.45
    assert mesh.immersion.minimum_area_jacobian > 0.0
    assert mesh.gauss_map.is_integer_degree
    assert mesh.gauss_map.nearest_integer == 1
    assert mesh.gauss_map.degree == pytest.approx(1.0, abs=5e-2)


def test_complete_default_sweep_passes_sampled_geometric_gate() -> None:
    report = validate_eversion_sweep(u_samples=31, azimuth_samples=64)
    assert report.status == "PASS", report
    assert len(report.times) == 10
    assert set(report.phases) == {
        "corrugate",
        "push_through",
        "twist",
        "unpush",
        "uncorrugate",
    }
    assert min(report.gauss_degrees) == pytest.approx(1.0, abs=5e-2)
    assert report.endpoint_error_start < 5e-2
    assert report.endpoint_error_end < 5e-2
    assert report.minimum_sine_angle > 0.45


def test_nonlinear_clock_changes_phase_timing_without_reordering_stages() -> None:
    parameters = ThurstonEversionParameters(clock_law="weierstrass")
    samples = np.linspace(0.0, 1.0, 101)
    states = [phase_state(float(t), parameters) for t in samples]
    effective = np.asarray([state.effective_time for state in states])
    assert np.all(np.diff(effective) > 0.0)
    assert effective[0] == pytest.approx(0.0)
    assert effective[-1] == pytest.approx(1.0)
    phase_order = [state.name for state in states]
    expected = [
        "corrugate",
        "push_through",
        "twist",
        "unpush",
        "uncorrugate",
    ]
    assert phase_order == sorted(phase_order, key=expected.index)


def test_invalid_mesh_resolution_and_time_are_rejected() -> None:
    with pytest.raises(ValueError, match="odd"):
        evaluate_eversion_mesh(0.5, u_samples=24, azimuth_samples=64)
    with pytest.raises(ValueError, match="divisible"):
        evaluate_eversion_mesh(0.5, u_samples=25, azimuth_samples=65)
    with pytest.raises(ValueError, match="in \\[0, 1\\]"):
        evaluate_eversion_mesh(1.1)
