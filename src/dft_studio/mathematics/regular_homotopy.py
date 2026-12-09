"""GPU-backed differential-geometric primitives for sphere-eversion diagnostics.

The module implements verifiable ingredients: planar turning number, guide
corrugations, sphere/ribbon parameterizations, rank-two immersion diagnostics,
and the degree of a discretized Gauss map. This module does NOT claim to implement a complete sphere eversion.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy

FloatArray = NDArray[np.float64]


@dataclass(frozen=True, slots=True)
class ImmersionDiagnostics:
    is_immersion_on_sample: bool
    minimum_sine_angle: float
    minimum_area_jacobian: float
    maximum_area_jacobian: float
    violating_fraction: float


@dataclass(frozen=True, slots=True)
class GaussMapDiagnostics:
    degree: float
    nearest_integer: int
    integer_residual: float
    is_integer_degree: bool


def _tensor(values):
    torch = get_torch()
    return torch.as_tensor(values, dtype=torch.float64, device=get_device())


def turning_number(
    points: FloatArray,
    *,
    integer_tolerance: float = 5e-2,
    tangent_tolerance: float = 1e-10,
) -> int:
    """Compute the rotation number from the winding of the unit tangent map."""
    curve = np.asarray(points, dtype=np.float64)
    if curve.ndim != 2 or curve.shape[1] != 2 or curve.shape[0] < 8:
        raise ValueError("points must have shape (N, 2) with N >= 8.")
    if not np.isfinite(curve).all():
        raise ValueError("curve samples must be finite.")
    if not 0.0 < integer_tolerance < 0.5:
        raise ValueError("integer_tolerance must lie in (0, 0.5).")
    if tangent_tolerance <= 0.0:
        raise ValueError("tangent_tolerance must be positive.")
    torch = get_torch()
    values = _tensor(curve)
    if torch.linalg.vector_norm(values[0] - values[-1]) <= tangent_tolerance:
        values = values[:-1]
    if values.shape[0] < 8:
        raise ValueError("at least eight unique periodic samples are required.")
    tangent = torch.roll(values, -1, dims=0) - torch.roll(values, 1, dims=0)
    tangent_norm = torch.linalg.vector_norm(tangent, dim=1)
    if bool(torch.any(tangent_norm <= tangent_tolerance)):
        raise ValueError("the sampled curve has a zero or unresolved tangent.")
    unit = tangent / tangent_norm[:, None]
    following = torch.roll(unit, -1, dims=0)
    cross = unit[:, 0] * following[:, 1] - unit[:, 1] * following[:, 0]
    dot = torch.sum(unit * following, dim=1)
    rotation = float((torch.atan2(cross, dot).sum() / (2.0 * torch.pi)).item())
    nearest_integer = int(np.rint(rotation))
    if abs(rotation - nearest_integer) > integer_tolerance:
        raise ValueError(
            "sample resolution does not resolve an integer turning number: "
            f"estimated {rotation:.8f}."
        )
    return nearest_integer


def guide_corrugation_displacement(
    parameter: FloatArray,
    *,
    amplitude: float,
    waves: int,
    direction_angle: float | FloatArray = 0.0,
) -> FloatArray:
    """Return the complex eight-shaped corrugation using GPU elementwise kernels."""
    s = _tensor(np.asarray(parameter, dtype=np.float64))
    angle = _tensor(np.asarray(direction_angle, dtype=np.float64))
    torch = get_torch()
    if not bool(torch.isfinite(s).all()) or not bool(torch.isfinite(angle).all()):
        raise ValueError("parameter and direction_angle must be finite.")
    if bool(torch.any((s < 0.0) | (s > 1.0))):
        raise ValueError("parameter must lie in [0, 1].")
    if not np.isfinite(amplitude) or amplitude < 0.0:
        raise ValueError("amplitude must be finite and non-negative.")
    if isinstance(waves, bool) or int(waves) != waves or waves < 1:
        raise ValueError("waves must be a positive integer.")
    phase = 2.0 * torch.pi * int(waves) * s
    real_profile = -torch.sin(2.0 * phase)
    imaginary_profile = 2.0 * torch.sin(phase)
    cosine, sine = torch.cos(angle), torch.sin(angle)
    x = amplitude * (cosine * real_profile - sine * imaginary_profile)
    y = amplitude * (sine * real_profile + cosine * imaginary_profile)
    return np.asarray(to_numpy(torch.stack((x, y), dim=-1)), dtype=np.float64)


def corrugate_planar_curve(
    points: FloatArray,
    parameter: FloatArray,
    *,
    amplitude: float,
    waves: int,
    direction_angle: float | FloatArray = 0.0,
) -> FloatArray:
    """Add a sampled guide corrugation to a planar curve."""
    curve = np.asarray(points, dtype=np.float64)
    s = np.asarray(parameter, dtype=np.float64)
    if curve.shape != (s.size, 2):
        raise ValueError("points must have shape (len(parameter), 2).")
    if not np.isfinite(curve).all():
        raise ValueError("curve samples must be finite.")
    return curve + guide_corrugation_displacement(
        s,
        amplitude=amplitude,
        waves=waves,
        direction_angle=direction_angle,
    )


def sphere_parameterization(
    polar_angle: FloatArray,
    azimuth: FloatArray,
    *,
    radius: float = 1.0,
) -> FloatArray:
    """Parametrize S^2 by colatitude theta and azimuth phi on CUDA."""
    if not np.isfinite(radius) or radius <= 0.0:
        raise ValueError("radius must be finite and positive.")
    theta, phi = np.broadcast_arrays(
        np.asarray(polar_angle, dtype=np.float64),
        np.asarray(azimuth, dtype=np.float64),
    )
    torch = get_torch()
    t, p = _tensor(theta), _tensor(phi)
    if not bool(torch.isfinite(t).all()) or not bool(torch.isfinite(p).all()):
        raise ValueError("sphere parameters must be finite.")
    if bool(torch.any((t < 0.0) | (t > torch.pi))):
        raise ValueError("polar_angle must lie in [0, pi].")
    sine = torch.sin(t)
    result = float(radius) * torch.stack(
        (sine * torch.cos(p), sine * torch.sin(p), torch.cos(t)),
        dim=-1,
    )
    return np.asarray(to_numpy(result), dtype=np.float64)


def sphere_parameter_partials(
    polar_angle: FloatArray,
    azimuth: FloatArray,
    *,
    radius: float = 1.0,
) -> tuple[FloatArray, FloatArray]:
    """Analytic partial derivatives of the standard sphere parameterization on CUDA."""
    if not np.isfinite(radius) or radius <= 0.0:
        raise ValueError("radius must be finite and positive.")
    theta, phi = np.broadcast_arrays(
        np.asarray(polar_angle, dtype=np.float64),
        np.asarray(azimuth, dtype=np.float64),
    )
    torch = get_torch()
    t, p = _tensor(theta), _tensor(phi)
    if not bool(torch.isfinite(t).all()) or not bool(torch.isfinite(p).all()):
        raise ValueError("sphere parameters must be finite.")
    if bool(torch.any((t < 0.0) | (t > torch.pi))):
        raise ValueError("polar_angle must lie in [0, pi].")
    st, ct = torch.sin(t), torch.cos(t)
    sp, cp = torch.sin(p), torch.cos(p)
    partial_theta = float(radius) * torch.stack((ct * cp, ct * sp, -st), dim=-1)
    partial_phi = float(radius) * torch.stack(
        (-st * sp, st * cp, torch.zeros_like(t)),
        dim=-1,
    )
    return (
        np.asarray(to_numpy(partial_theta), dtype=np.float64),
        np.asarray(to_numpy(partial_phi), dtype=np.float64),
    )


def latitude_ribbon(
    latitude: float,
    azimuth: FloatArray,
    *,
    radius: float = 1.0,
) -> FloatArray:
    """Return a latitude-circle centerline computed on CUDA."""
    if not np.isfinite(latitude) or not -np.pi / 2.0 <= latitude <= np.pi / 2.0:
        raise ValueError("latitude must lie in [-pi/2, pi/2].")
    if not np.isfinite(radius) or radius <= 0.0:
        raise ValueError("radius must be finite and positive.")
    torch = get_torch()
    psi = _tensor(np.asarray(azimuth, dtype=np.float64))
    if not bool(torch.isfinite(psi).all()):
        raise ValueError("azimuth must be finite.")
    latitude_tensor = torch.tensor(latitude, dtype=torch.float64, device=psi.device)
    radial = float(radius) * torch.cos(latitude_tensor)
    height = float(radius) * torch.sin(latitude_tensor)
    result = torch.stack(
        (
            radial * torch.cos(psi),
            radial * torch.sin(psi),
            height.expand_as(psi),
        ),
        dim=-1,
    )
    return np.asarray(to_numpy(result), dtype=np.float64)


def immersion_diagnostics(
    partial_u: FloatArray,
    partial_v: FloatArray,
    *,
    tolerance: float = 1e-8,
) -> ImmersionDiagnostics:
    """Check the rank-two condition from normalized cross products on CUDA."""
    du_raw = np.asarray(partial_u, dtype=np.float64)
    dv_raw = np.asarray(partial_v, dtype=np.float64)
    if du_raw.shape != dv_raw.shape or du_raw.ndim < 1 or du_raw.shape[-1] != 3:
        raise ValueError("partial derivatives must have equal shapes ending in 3.")
    if not np.isfinite(du_raw).all() or not np.isfinite(dv_raw).all():
        raise ValueError("partial derivatives must be finite.")
    if not np.isfinite(tolerance) or tolerance <= 0.0:
        raise ValueError("tolerance must be finite and positive.")
    torch = get_torch()
    du, dv = _tensor(du_raw), _tensor(dv_raw)
    norm_u = torch.linalg.vector_norm(du, dim=-1)
    norm_v = torch.linalg.vector_norm(dv, dim=-1)
    cross_norm = torch.linalg.vector_norm(torch.linalg.cross(du, dv, dim=-1), dim=-1)
    denominator = norm_u * norm_v
    sine_angle = torch.where(
        denominator > 0.0,
        cross_norm / torch.clamp(denominator, min=1e-300),
        0.0,
    )
    valid = (norm_u > tolerance) & (norm_v > tolerance) & (sine_angle > tolerance)
    return ImmersionDiagnostics(
        is_immersion_on_sample=bool(torch.all(valid).item()),
        minimum_sine_angle=float(sine_angle.min().item()),
        minimum_area_jacobian=float(cross_norm.min().item()),
        maximum_area_jacobian=float(cross_norm.max().item()),
        violating_fraction=float((1.0 - valid.to(torch.float64).mean()).item()),
    )


def gauss_map_degree(
    normals: FloatArray,
    faces: NDArray[np.int64],
    *,
    integer_tolerance: float = 5e-2,
) -> GaussMapDiagnostics:
    """Estimate the degree of a triangulated Gauss map by GPU spherical areas."""
    normal_values = np.asarray(normals, dtype=np.float64)
    triangles = np.ascontiguousarray(faces, dtype=np.int64)
    if normal_values.ndim != 2 or normal_values.shape[1] != 3 or normal_values.shape[0] < 4:
        raise ValueError("normals must have shape (N, 3), N >= 4.")
    if triangles.ndim != 2 or triangles.shape[1] != 3 or triangles.shape[0] < 4:
        raise ValueError("faces must have shape (M, 3), M >= 4.")
    if not np.isfinite(normal_values).all():
        raise ValueError("normal samples must be finite.")
    if np.any(triangles < 0) or np.any(triangles >= normal_values.shape[0]):
        raise ValueError("face indices are outside the normals array.")
    if not 0.0 < integer_tolerance < 0.5:
        raise ValueError("integer_tolerance must lie in (0, 0.5).")
    torch = get_torch()
    device = get_device()
    vectors = torch.as_tensor(normal_values, dtype=torch.float64, device=device)
    faces_tensor = torch.as_tensor(triangles, dtype=torch.int64, device=device)
    lengths = torch.linalg.vector_norm(vectors, dim=1)
    if bool(torch.any(lengths <= torch.finfo(torch.float64).eps)):
        raise ValueError("Gauss map contains a zero normal.")
    unit = vectors / lengths[:, None]
    a, b, c = unit[faces_tensor[:, 0]], unit[faces_tensor[:, 1]], unit[faces_tensor[:, 2]]
    determinant = torch.sum(a * torch.linalg.cross(b, c, dim=1), dim=1)
    denominator = 1.0 + torch.sum(a * b, dim=1) + torch.sum(b * c, dim=1) + torch.sum(c * a, dim=1)
    solid_angles = 2.0 * torch.atan2(determinant, denominator)
    degree = float((solid_angles.sum() / (4.0 * torch.pi)).item())
    nearest_integer = int(np.rint(degree))
    residual = abs(degree - nearest_integer)
    return GaussMapDiagnostics(
        degree=degree,
        nearest_integer=nearest_integer,
        integer_residual=float(residual),
        is_integer_degree=residual <= integer_tolerance,
    )
