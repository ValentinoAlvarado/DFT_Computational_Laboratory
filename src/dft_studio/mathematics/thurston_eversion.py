"""CUDA re-expression of Thurston's guide-strip sphere eversion.

The staged geometry follows the construction in the Geometry Center's
evert program and Michael McGuffin's public C++ port. This is an independent
PyTorch tensor implementation, not a verbatim code translation. Surface
deformation, finite-difference derivatives, normals and endpoint errors run
on the configured accelerator; triangular connectivity remains CPU metadata.

The default phase schedule is:
    corrugate -> push through -> twist -> unpush -> uncorrugate.

Numerical QA samples the immersion rank and Gauss-map degree on a finite
mesh. Passing that test is not a formal proof between sample points.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np
from numpy.typing import NDArray

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy

from dft_studio.mathematics.regular_homotopy import (
    GaussMapDiagnostics,
    ImmersionDiagnostics,
    gauss_map_degree,
    immersion_diagnostics,
)
from dft_studio.mathematics.temporal_functions import temporal_coordinate

FloatArray = NDArray[np.float64]
IntArray = NDArray[np.int64]
PhaseName = Literal["corrugate", "push_through", "twist", "unpush", "uncorrugate"]


@dataclass(frozen=True, slots=True)
class ThurstonEversionParameters:
    """Geometry, temporal windows and sampling parameters."""

    radius: float = 1.0
    num_strips: int = 8
    corr_start: float = 0.0
    push_start: float = 0.10
    twist_start: float = 0.23
    unpush_start: float = 0.60
    uncorr_start: float = 0.93
    derivative_step: float = 2.0e-5
    clock_law: str = "linear"

    def __post_init__(self) -> None:
        if not np.isfinite(self.radius) or self.radius <= 0.0:
            raise ValueError("radius must be finite and positive.")
        if isinstance(self.num_strips, bool) or int(self.num_strips) != self.num_strips:
            raise ValueError("num_strips must be an integer.")
        if self.num_strips < 2:
            raise ValueError("num_strips must be at least two.")
        boundaries = (
            self.corr_start,
            self.push_start,
            self.twist_start,
            self.unpush_start,
            self.uncorr_start,
            1.0,
        )
        if not np.isfinite(boundaries).all():
            raise ValueError("phase boundaries must be finite.")
        if boundaries[0] != 0.0 or not all(
            b > a for a, b in zip(boundaries[:-1], boundaries[1:], strict=True)
        ):
            raise ValueError("phase boundaries must increase strictly from 0 to 1.")
        if not np.isfinite(self.derivative_step) or self.derivative_step <= 0.0:
            raise ValueError("derivative_step must be finite and positive.")
        if self.clock_law != "linear":
            temporal_coordinate(0.5, self.clock_law)


@dataclass(frozen=True, slots=True)
class EversionPhaseState:
    name: PhaseName
    local_time: float
    effective_time: float


@dataclass(frozen=True, slots=True)
class EversionMesh:
    time: float
    phase: EversionPhaseState
    vertices: FloatArray
    normals: FloatArray
    faces: IntArray
    u_grid: FloatArray
    azimuth_grid: FloatArray
    immersion: ImmersionDiagnostics
    gauss_map: GaussMapDiagnostics


@dataclass(frozen=True, slots=True)
class EversionSweepReport:
    status: Literal["PASS", "FAIL"]
    times: tuple[float, ...]
    phases: tuple[str, ...]
    minimum_sine_angle: float
    minimum_area_jacobian: float
    gauss_degrees: tuple[float, ...]
    endpoint_error_start: float
    endpoint_error_end: float
    failed_checks: tuple[str, ...]


def _tensor(values):
    torch = get_torch()
    return torch.as_tensor(values, dtype=torch.float64, device=get_device())


def torch_full_like(reference, value: float):
    torch = get_torch()
    return torch.full_like(reference, float(value))


def _smoothstep(x):
    return x.square() * (3.0 - 2.0 * x)


def _lerp(a, b, w):
    return a * (1.0 - w[..., None]) + b * w[..., None]


def _arc(u, v, xs: float, ys: float, zs: float):
    torch = get_torch()
    polar = torch.pi * u / 2.0
    azimuth = 2.0 * torch.pi * v
    return torch.stack(
        (
            torch.sin(polar) * torch.sin(azimuth) * xs,
            torch.sin(polar) * torch.cos(azimuth) * ys,
            torch.cos(polar) * zs,
        ),
        dim=-1,
    )


def _straight(u, v, xs: float, ys: float, zs: float):
    torch = get_torch()
    polar = torch.pi * u / 2.0
    azimuth = 2.0 * torch.pi * v
    return torch.stack(
        (
            torch.sin(azimuth) * xs,
            torch.cos(azimuth) * ys,
            torch.cos(polar) * zs,
        ),
        dim=-1,
    )


def _param1(u):
    return 2.0 * u - u.square()


def _param2(u):
    return u.square()


def _u_interp(u):
    torch = get_torch()
    folded = torch.clamp(torch.minimum(u, 2.0 - u), 0.0, 1.0)
    return _smoothstep(folded)


def _ff_interp(u):
    torch = get_torch()
    value = torch.minimum(u, 2.0 - u) * 1.06 - 0.05
    return _smoothstep(torch.clamp(value, 0.0, 1.0))


def _fs_interp(u):
    torch = get_torch()
    folded = torch.clamp(torch.minimum(u, 2.0 - u), 0.0, 1.0)
    return -0.2 * _smoothstep(folded)


def _rotate_z_source(points, cycles):
    """Clockwise Z rotation used by the source guide-strip construction."""
    torch = get_torch()
    angle = 2.0 * torch.pi * cycles
    c, sine = torch.cos(angle), torch.sin(angle)
    return torch.stack(
        (
            points[..., 0] * c + points[..., 1] * sine,
            -points[..., 0] * sine + points[..., 1] * c,
            points[..., 2],
        ),
        dim=-1,
    )


def _rotate_y_source(points, cycles):
    torch = get_torch()
    angle = 2.0 * torch.pi * cycles
    c, sine = torch.cos(angle), torch.sin(angle)
    return torch.stack(
        (
            points[..., 0] * c - points[..., 2] * sine,
            points[..., 1],
            points[..., 0] * sine + points[..., 2] * c,
        ),
        dim=-1,
    )


def phase_state(
    time: float,
    parameters: ThurstonEversionParameters = ThurstonEversionParameters(),
) -> EversionPhaseState:
    """Resolve wall-clock time into one of the five ordered geometric phases."""
    value = float(time)
    if not np.isfinite(value) or not 0.0 <= value <= 1.0:
        raise ValueError("time must be finite and in [0, 1].")
    effective = (
        value
        if parameters.clock_law == "linear"
        else temporal_coordinate(value, parameters.clock_law)
    )
    p = parameters
    if effective < p.push_start:
        return EversionPhaseState(
            "corrugate",
            (effective - p.corr_start) / (p.push_start - p.corr_start),
            effective,
        )
    if effective < p.twist_start:
        return EversionPhaseState(
            "push_through",
            (effective - p.push_start) / (p.twist_start - p.push_start),
            effective,
        )
    if effective < p.unpush_start:
        return EversionPhaseState(
            "twist",
            (effective - p.twist_start) / (p.unpush_start - p.twist_start),
            effective,
        )
    if effective < p.uncorr_start:
        return EversionPhaseState(
            "unpush",
            (effective - p.unpush_start) / (p.uncorr_start - p.unpush_start),
            effective,
        )
    return EversionPhaseState(
        "uncorrugate",
        (effective - p.uncorr_start) / (1.0 - p.uncorr_start),
        effective,
    )


def _base_stage(u, v, phase: EversionPhaseState):
    t = phase.local_time
    if phase.name == "corrugate":
        return _arc(u, v, 1.0, 1.0, 1.0), _ff_interp(u) * t
    if phase.name == "push_through":
        stage2 = _lerp(
            _arc(_param1(u), v, 0.9, 0.9, -1.0),
            _arc(_param2(u), v, 1.0, 1.0, 0.5),
            _u_interp(u),
        )
        return _lerp(
            _arc(u, v, 1.0, 1.0, 1.0),
            stage2,
            torch_full_like(u, t),
        ), _ff_interp(u)
    if phase.name == "twist":
        first = _rotate_z_source(
            _arc(_param1(u), v, 0.9, 0.9, -1.0),
            torch_full_like(u, t / 2.0),
        )
        second = _rotate_y_source(
            _arc(_param2(u), v, 1.0, 1.0, 0.5),
            torch_full_like(u, t / 2.0),
        )
        return _lerp(first, second, _u_interp(u)), _ff_interp(u)
    if phase.name == "unpush":
        stage3 = _lerp(
            _arc(_param1(u), v, -0.9, -0.9, -1.0),
            _arc(_param2(u), v, -1.0, 1.0, -0.5),
            _u_interp(u),
        )
        stage4 = _arc(u, v, -1.0, -1.0, -1.0)
        return _lerp(stage3, stage4, torch_full_like(u, t)), _ff_interp(u)
    return _arc(u, v, -1.0, -1.0, -1.0), _ff_interp(u) * (1.0 - t)


def _base_at_guide(u, phase: EversionPhaseState):
    torch = get_torch()
    return _base_stage(u, torch.zeros_like(u), phase)


def _evaluate_patch_tensor(u, v, time: float, parameters: ThurstonEversionParameters):
    """Evaluate one guide-strip patch without transferring intermediate arrays to host."""
    torch = get_torch()
    uu, vv = torch.broadcast_tensors(u, v)
    phase = phase_state(time, parameters)
    eps = parameters.derivative_step

    base, form = _base_at_guide(uu, phase)
    u_plus = torch.clamp(uu + eps, max=1.0)
    u_minus = torch.clamp(uu - eps, min=0.0)
    p_plus, f_plus = _base_at_guide(u_plus, phase)
    p_minus, f_minus = _base_at_guide(u_minus, phase)
    du = (p_plus - p_minus) / torch.clamp(
        (u_plus - u_minus)[..., None],
        min=1e-14,
    )

    p_v_plus, _ = _base_stage(uu, torch_full_like(vv, eps), phase)
    p_v_minus, _ = _base_stage(uu, torch_full_like(vv, -eps), phase)
    dv = (p_v_plus - p_v_minus) / (2.0 * eps)

    tangent_norm = torch.linalg.vector_norm(du, dim=-1, keepdim=True)
    tangent = du / torch.clamp(tangent_norm, min=1e-12)
    scale = _fs_interp(uu)
    size = form * scale
    size_plus = f_plus * _fs_interp(u_plus)
    size_minus = f_minus * _fs_interp(u_minus)
    dsize = (size_plus - size_minus) / torch.clamp(u_plus - u_minus, min=1e-14)

    h_raw = torch.linalg.cross(tangent, dv, dim=-1)
    h_norm = torch.linalg.vector_norm(h_raw, dim=-1, keepdim=True)
    h = h_raw / torch.clamp(h_norm, min=1e-12) * size[..., None]
    w_raw = torch.linalg.cross(h, tangent, dim=-1)
    w_norm = torch.linalg.vector_norm(w_raw, dim=-1, keepdim=True)
    w = w_raw / torch.clamp(w_norm, min=1e-12) * (1.1 * size)[..., None]
    bend = tangent * dsize[..., None]

    phase_v = 2.0 * torch.pi * vv
    height = 1.0 - torch.cos(2.0 * phase_v)
    height = torch.where((vv > 0.25) & (vv < 0.75), 4.0 - height, height) * 0.6
    h_wavy = h + bend * (height.square() / 64.0)[..., None]
    straight_profile = 2.0 * (1.0 - torch.cos(phase_v))
    corrugation_profile = 2.0 * form - form.square()
    profile = (
        straight_profile * (1.0 - corrugation_profile)
        + height * corrugation_profile
    )
    displaced = (
        base
        + w * torch.sin(2.0 * phase_v)[..., None]
        + h_wavy * profile[..., None]
    )
    return _rotate_z_source(
        displaced,
        vv / float(parameters.num_strips),
    ) * float(parameters.radius)


def evaluate_patch(
    u: FloatArray,
    v: FloatArray,
    time: float,
    *,
    parameters: ThurstonEversionParameters = ThurstonEversionParameters(),
) -> FloatArray:
    """Evaluate a source patch, returning sampled vertices as a NumPy array."""
    uu, vv = np.broadcast_arrays(
        np.asarray(u, dtype=np.float64),
        np.asarray(v, dtype=np.float64),
    )
    if not np.isfinite(uu).all() or not np.isfinite(vv).all():
        raise ValueError("patch parameters must be finite.")
    if np.any((uu < 0.0) | (uu > 1.0)):
        raise ValueError("patch u must lie in [0, 1].")
    if np.any((vv < 0.0) | (vv > 1.0)):
        raise ValueError("patch v must lie in [0, 1].")
    points = _evaluate_patch_tensor(
        _tensor(uu),
        _tensor(vv),
        time,
        parameters,
    )
    return np.asarray(to_numpy(points), dtype=np.float64)


def _rotate_z_external(points, cycles):
    torch = get_torch()
    angle = 2.0 * torch.pi * cycles
    c, sine = torch.cos(angle), torch.sin(angle)
    return torch.stack(
        (
            points[..., 0] * c - points[..., 1] * sine,
            points[..., 0] * sine + points[..., 1] * c,
            points[..., 2],
        ),
        dim=-1,
    )


def _evaluate_surface_tensor(u_global, azimuth_fraction, time, parameters):
    torch = get_torch()
    uu, ss = torch.broadcast_tensors(u_global, azimuth_fraction)
    wrapped = torch.remainder(ss, 1.0)
    strip_count = parameters.num_strips
    strip_coordinate = wrapped * strip_count
    sector = torch.floor(strip_coordinate).to(torch.int64).clamp(0, strip_count - 1)
    local_v = strip_coordinate - sector.to(torch.float64)
    north = uu <= 1.0
    local_u = torch.where(north, uu, 2.0 - uu)
    patch_v = torch.where(north, local_v, 1.0 - local_v)
    patch = _evaluate_patch_tensor(local_u, patch_v, time, parameters)

    north_result = _rotate_z_external(
        patch,
        -sector.to(torch.float64) / float(strip_count),
    )
    south_result = _rotate_z_external(
        patch,
        (sector.to(torch.float64) + 1.0) / float(strip_count),
    )
    south_result = torch.stack(
        (-south_result[..., 0], south_result[..., 1], -south_result[..., 2]),
        dim=-1,
    )
    return torch.where(north[..., None], north_result, south_result)


def evaluate_surface(
    u_global: FloatArray,
    azimuth_fraction: FloatArray,
    time: float,
    *,
    parameters: ThurstonEversionParameters = ThurstonEversionParameters(),
) -> FloatArray:
    """Evaluate all rotated guide strips over the complete sphere on CUDA."""
    uu, ss = np.broadcast_arrays(
        np.asarray(u_global, dtype=np.float64),
        np.asarray(azimuth_fraction, dtype=np.float64),
    )
    if not np.isfinite(uu).all() or not np.isfinite(ss).all():
        raise ValueError("surface parameters must be finite.")
    if np.any((uu < 0.0) | (uu > 2.0)):
        raise ValueError("global u must lie in [0, 2].")
    points = _evaluate_surface_tensor(
        _tensor(uu),
        _tensor(ss),
        time,
        parameters,
    )
    return np.asarray(to_numpy(points), dtype=np.float64)


def _sphere_reference_tensor(u_global, azimuth_fraction, radius):
    torch = get_torch()
    theta = torch.pi * u_global / 2.0
    phi = 2.0 * torch.pi * azimuth_fraction
    return float(radius) * torch.stack(
        (
            torch.sin(theta) * torch.sin(phi),
            torch.sin(theta) * torch.cos(phi),
            torch.cos(theta),
        ),
        dim=-1,
    )


def _sphere_reference(
    u_global: FloatArray,
    azimuth_fraction: FloatArray,
    radius: float,
) -> FloatArray:
    uu, ss = np.broadcast_arrays(
        np.asarray(u_global, dtype=np.float64),
        np.asarray(azimuth_fraction, dtype=np.float64),
    )
    points = _sphere_reference_tensor(_tensor(uu), _tensor(ss), radius)
    return np.asarray(to_numpy(points), dtype=np.float64)


def evaluate_eversion_mesh(
    time: float,
    *,
    parameters: ThurstonEversionParameters = ThurstonEversionParameters(),
    u_samples: int = 41,
    azimuth_samples: int = 96,
) -> EversionMesh:
    """Construct a closed triangle mesh; geometric arrays and QA run on CUDA."""
    torch = get_torch()
    phase = phase_state(time, parameters)
    if isinstance(u_samples, bool) or int(u_samples) != u_samples or u_samples < 7:
        raise ValueError("u_samples must be an integer >= 7.")
    if u_samples % 2 == 0:
        raise ValueError("u_samples must be odd so the equator is sampled exactly.")
    if (
        isinstance(azimuth_samples, bool)
        or int(azimuth_samples) != azimuth_samples
        or azimuth_samples < 16
    ):
        raise ValueError("azimuth_samples must be an integer >= 16.")
    if azimuth_samples % parameters.num_strips != 0:
        raise ValueError("azimuth_samples must be divisible by num_strips.")

    device = get_device()
    u_grid = torch.linspace(
        0.0,
        2.0,
        int(u_samples),
        dtype=torch.float64,
        device=device,
    )
    s_grid = torch.arange(
        int(azimuth_samples),
        dtype=torch.float64,
        device=device,
    ) / azimuth_samples
    U, S = torch.meshgrid(u_grid[1:-1], s_grid, indexing="ij")

    middle = _evaluate_surface_tensor(U, S, time, parameters).reshape(-1, 3)
    north_pole = _evaluate_surface_tensor(
        torch.zeros(1, dtype=torch.float64, device=device),
        torch.zeros(1, dtype=torch.float64, device=device),
        time,
        parameters,
    )[0]
    south_pole = _evaluate_surface_tensor(
        torch.full((1,), 2.0, dtype=torch.float64, device=device),
        torch.zeros(1, dtype=torch.float64, device=device),
        time,
        parameters,
    )[0]
    vertices = torch.cat((north_pole[None, :], middle, south_pole[None, :]), dim=0)

    epsilon = parameters.derivative_step
    u_plus = torch.clamp(U + epsilon, max=2.0)
    u_minus = torch.clamp(U - epsilon, min=0.0)
    partial_u = (
        _evaluate_surface_tensor(u_plus, S, time, parameters)
        - _evaluate_surface_tensor(u_minus, S, time, parameters)
    ) / torch.clamp((u_plus - u_minus)[..., None], min=1e-14)
    partial_s = (
        _evaluate_surface_tensor(U, torch.remainder(S + epsilon, 1.0), time, parameters)
        - _evaluate_surface_tensor(U, torch.remainder(S - epsilon, 1.0), time, parameters)
    ) / (2.0 * epsilon)

    raw_normals = -torch.linalg.cross(partial_u, partial_s, dim=-1)
    lengths = torch.linalg.vector_norm(raw_normals, dim=-1, keepdim=True)
    middle_normals = raw_normals / torch.clamp(lengths, min=1e-14)
    normals = torch.zeros_like(vertices)
    normals[1:-1] = middle_normals.reshape(-1, 3)
    normals[0] = middle_normals[0].mean(dim=0)
    normals[-1] = middle_normals[-1].mean(dim=0)
    normals[0] = normals[0] / torch.clamp(torch.linalg.vector_norm(normals[0]), min=1e-14)
    normals[-1] = normals[-1] / torch.clamp(torch.linalg.vector_norm(normals[-1]), min=1e-14)

    # Face connectivity is discrete mesh topology, not a numeric tensor kernel.
    faces: list[tuple[int, int, int]] = []
    ring_count = int(u_samples) - 2
    ring_start = 1
    n_azimuth = int(azimuth_samples)
    for column in range(n_azimuth):
        following = (column + 1) % n_azimuth
        faces.append((0, ring_start + following, ring_start + column))
    for row in range(ring_count - 1):
        current_start = ring_start + row * n_azimuth
        next_start = current_start + n_azimuth
        for column in range(n_azimuth):
            following = (column + 1) % n_azimuth
            a = current_start + column
            b = next_start + column
            c = current_start + following
            d = next_start + following
            faces.extend(((a, c, b), (c, d, b)))
    south_index = vertices.shape[0] - 1
    last_start = ring_start + (ring_count - 1) * n_azimuth
    for column in range(n_azimuth):
        following = (column + 1) % n_azimuth
        faces.append((south_index, last_start + column, last_start + following))
    face_array = np.asarray(faces, dtype=np.int64)

    partial_u_host = np.asarray(to_numpy(partial_u), dtype=np.float64)
    partial_s_host = np.asarray(to_numpy(partial_s), dtype=np.float64)
    vertices_host = np.asarray(to_numpy(vertices), dtype=np.float64)
    normals_host = np.asarray(to_numpy(normals), dtype=np.float64)
    u_grid_host = np.asarray(to_numpy(u_grid), dtype=np.float64)
    s_grid_host = np.asarray(to_numpy(s_grid), dtype=np.float64)
    immersion = immersion_diagnostics(partial_u_host, partial_s_host)
    degree = gauss_map_degree(normals_host, face_array)
    return EversionMesh(
        time=float(time),
        phase=phase,
        vertices=vertices_host,
        normals=normals_host,
        faces=face_array,
        u_grid=u_grid_host,
        azimuth_grid=s_grid_host,
        immersion=immersion,
        gauss_map=degree,
    )


def validate_eversion_sweep(
    *,
    parameters: ThurstonEversionParameters = ThurstonEversionParameters(),
    times: tuple[float, ...] = (
        0.0,
        0.05,
        0.10,
        0.23,
        0.40,
        0.60,
        0.80,
        0.93,
        0.97,
        1.0,
    ),
    u_samples: int = 31,
    azimuth_samples: int = 64,
    endpoint_tolerance: float = 5e-2,
) -> EversionSweepReport:
    """Sample each phase and check rank, Gauss-map degree and endpoint maps.

    This is a finite numerical sample gate, not a formal proof between samples.
    The polar coordinate singularities are excluded from the rank test.
    """
    if not times:
        raise ValueError("times must not be empty.")
    if any(not np.isfinite(t) or not 0.0 <= t <= 1.0 for t in times):
        raise ValueError("all sample times must lie in [0, 1].")
    if tuple(sorted(set(times))) != tuple(times):
        raise ValueError("times must be unique and strictly increasing.")

    failed: list[str] = []
    minimum_sine = np.inf
    minimum_area = np.inf
    degrees: list[float] = []
    phases: list[str] = []
    start_error = 0.0
    end_error = 0.0

    for index, time in enumerate(times):
        mesh = evaluate_eversion_mesh(
            float(time),
            parameters=parameters,
            u_samples=u_samples,
            azimuth_samples=azimuth_samples,
        )
        phases.append(mesh.phase.name)
        minimum_sine = min(minimum_sine, mesh.immersion.minimum_sine_angle)
        minimum_area = min(minimum_area, mesh.immersion.minimum_area_jacobian)
        degrees.append(mesh.gauss_map.degree)
        if not mesh.immersion.is_immersion_on_sample:
            failed.append(f"rank-two condition failed at t={time:.8f}.")
        if (
            not mesh.gauss_map.is_integer_degree
            or mesh.gauss_map.nearest_integer != 1
        ):
            failed.append(
                f"Gauss-map degree at t={time:.8f} is "
                f"{mesh.gauss_map.degree:.8f}, expected +1."
            )

        if index in (0, len(times) - 1):
            torch = get_torch()
            device = get_device()
            u_grid = torch.as_tensor(mesh.u_grid[1:-1], dtype=torch.float64, device=device)
            azimuth_grid = torch.as_tensor(
                mesh.azimuth_grid,
                dtype=torch.float64,
                device=device,
            )
            U, S = torch.meshgrid(u_grid, azimuth_grid, indexing="ij")
            reference = _sphere_reference_tensor(U, S, parameters.radius)
            expected = reference if index == 0 else -reference
            mesh_vertices = torch.as_tensor(
                mesh.vertices[1:-1],
                dtype=torch.float64,
                device=device,
            )
            error = float(
                torch.linalg.vector_norm(
                    mesh_vertices - expected.reshape(-1, 3),
                    dim=1,
                ).max().item()
            )
            if index == 0:
                start_error = error
            else:
                end_error = error

    if start_error > endpoint_tolerance:
        failed.append(f"initial sphere endpoint error {start_error:.8g} exceeds tolerance.")
    if end_error > endpoint_tolerance:
        failed.append(f"final antipodal endpoint error {end_error:.8g} exceeds tolerance.")
    return EversionSweepReport(
        status="FAIL" if failed else "PASS",
        times=tuple(float(t) for t in times),
        phases=tuple(phases),
        minimum_sine_angle=float(minimum_sine),
        minimum_area_jacobian=float(minimum_area),
        gauss_degrees=tuple(degrees),
        endpoint_error_start=start_error,
        endpoint_error_end=end_error,
        failed_checks=tuple(failed),
    )
