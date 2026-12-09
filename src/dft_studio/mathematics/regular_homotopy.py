"""Differential-geometric primitives for the Outside In sphere-eversion study.

This module implements verifiable ingredients: planar turning number,
guide corrugations, sphere/ribbon parameterizations, rank-two immersion
diagnostics, and the degree of a discretized Gauss map.

It deliberately does NOT claim to implement a complete sphere eversion.
A valid eversion needs an explicit smooth family f_t : S^2 -> R^3 whose
differential has rank two at every domain point and every time.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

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


def turning_number(
    points: FloatArray,
    *,
    integer_tolerance: float = 5e-2,
    tangent_tolerance: float = 1e-10,
) -> int:
    """Compute the rotation number from the winding of the unit tangent map.

    Samples must follow one regular closed planar curve. The closing endpoint
    may be omitted or repeated once as the final row. Central periodic
    differences approximate the tangent, and signed tangent increments are
    accumulated around the full circuit.
    """
    curve = np.asarray(points, dtype=np.float64)
    if curve.ndim != 2 or curve.shape[1] != 2 or curve.shape[0] < 8:
        raise ValueError("points must have shape (N, 2) with N >= 8.")
    if not np.isfinite(curve).all():
        raise ValueError("curve samples must be finite.")
    if not 0.0 < integer_tolerance < 0.5:
        raise ValueError("integer_tolerance must lie in (0, 0.5).")
    if tangent_tolerance <= 0.0:
        raise ValueError("tangent_tolerance must be positive.")
    if np.linalg.norm(curve[0] - curve[-1]) <= tangent_tolerance:
        curve = curve[:-1]
    if curve.shape[0] < 8:
        raise ValueError("at least eight unique periodic samples are required.")

    tangent = np.roll(curve, -1, axis=0) - np.roll(curve, 1, axis=0)
    tangent_norm = np.linalg.norm(tangent, axis=1)
    if np.any(tangent_norm <= tangent_tolerance):
        raise ValueError("the sampled curve has a zero or unresolved tangent.")
    unit_tangent = tangent / tangent_norm[:, None]
    following = np.roll(unit_tangent, -1, axis=0)
    cross = (
        unit_tangent[:, 0] * following[:, 1]
        - unit_tangent[:, 1] * following[:, 0]
    )
    dot = np.einsum("ij,ij->i", unit_tangent, following)
    rotation = float(np.sum(np.arctan2(cross, dot)) / (2.0 * np.pi))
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
    """Return the complex eight-shaped corrugation used between guide segments.

    In complex notation:
        h exp(i alpha(s)) [-sin(4 pi n s) + 2 i sin(2 pi n s)].

    It vanishes at integer endpoints. This primitive alone does not prove
    regularity of a complete curve or global surface homotopy.
    """
    s = np.asarray(parameter, dtype=np.float64)
    angle = np.asarray(direction_angle, dtype=np.float64)
    if not np.isfinite(s).all() or not np.isfinite(angle).all():
        raise ValueError("parameter and direction_angle must be finite.")
    if np.any((s < 0.0) | (s > 1.0)):
        raise ValueError("parameter must lie in [0, 1].")
    if not np.isfinite(amplitude) or amplitude < 0.0:
        raise ValueError("amplitude must be finite and non-negative.")
    if isinstance(waves, bool) or int(waves) != waves or waves < 1:
        raise ValueError("waves must be a positive integer.")
    phase = 2.0 * np.pi * int(waves) * s
    profile = -np.sin(2.0 * phase) + 2.0j * np.sin(phase)
    displacement = float(amplitude) * np.exp(1j * angle) * profile
    return np.stack((displacement.real, displacement.imag), axis=-1)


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
    """Parametrize S^2 by colatitude theta and azimuth phi."""
    if not np.isfinite(radius) or radius <= 0.0:
        raise ValueError("radius must be finite and positive.")
    theta, phi = np.broadcast_arrays(
        np.asarray(polar_angle, dtype=np.float64),
        np.asarray(azimuth, dtype=np.float64),
    )
    if not np.isfinite(theta).all() or not np.isfinite(phi).all():
        raise ValueError("sphere parameters must be finite.")
    if np.any((theta < 0.0) | (theta > np.pi)):
        raise ValueError("polar_angle must lie in [0, pi].")
    sine = np.sin(theta)
    return float(radius) * np.stack(
        (sine * np.cos(phi), sine * np.sin(phi), np.cos(theta)),
        axis=-1,
    )


def sphere_parameter_partials(
    polar_angle: FloatArray,
    azimuth: FloatArray,
    *,
    radius: float = 1.0,
) -> tuple[FloatArray, FloatArray]:
    """Analytic partial derivatives of the standard sphere parameterization."""
    if not np.isfinite(radius) or radius <= 0.0:
        raise ValueError("radius must be finite and positive.")
    theta, phi = np.broadcast_arrays(
        np.asarray(polar_angle, dtype=np.float64),
        np.asarray(azimuth, dtype=np.float64),
    )
    if not np.isfinite(theta).all() or not np.isfinite(phi).all():
        raise ValueError("sphere parameters must be finite.")
    if np.any((theta < 0.0) | (theta > np.pi)):
        raise ValueError("polar_angle must lie in [0, pi].")
    sine_theta, cosine_theta = np.sin(theta), np.cos(theta)
    sine_phi, cosine_phi = np.sin(phi), np.cos(phi)
    partial_theta = float(radius) * np.stack(
        (
            cosine_theta * cosine_phi,
            cosine_theta * sine_phi,
            -sine_theta,
        ),
        axis=-1,
    )
    partial_phi = float(radius) * np.stack(
        (
            -sine_theta * sine_phi,
            sine_theta * cosine_phi,
            np.zeros_like(theta),
        ),
        axis=-1,
    )
    return partial_theta, partial_phi


def latitude_ribbon(
    latitude: float,
    azimuth: FloatArray,
    *,
    radius: float = 1.0,
) -> FloatArray:
    """Return a latitude-circle centerline; latitude is measured from equator."""
    if not np.isfinite(latitude) or not -np.pi / 2.0 <= latitude <= np.pi / 2.0:
        raise ValueError("latitude must lie in [-pi/2, pi/2].")
    if not np.isfinite(radius) or radius <= 0.0:
        raise ValueError("radius must be finite and positive.")
    psi = np.asarray(azimuth, dtype=np.float64)
    if not np.isfinite(psi).all():
        raise ValueError("azimuth must be finite.")
    radial = float(radius) * np.cos(latitude)
    height = float(radius) * np.sin(latitude)
    return np.stack(
        (radial * np.cos(psi), radial * np.sin(psi), np.full_like(psi, height)),
        axis=-1,
    )


def immersion_diagnostics(
    partial_u: FloatArray,
    partial_v: FloatArray,
    *,
    tolerance: float = 1e-8,
) -> ImmersionDiagnostics:
    """Check the rank-two condition from the normalized cross product."""
    du = np.asarray(partial_u, dtype=np.float64)
    dv = np.asarray(partial_v, dtype=np.float64)
    if du.shape != dv.shape or du.ndim < 1 or du.shape[-1] != 3:
        raise ValueError("partial derivatives must have equal shapes ending in 3.")
    if not np.isfinite(du).all() or not np.isfinite(dv).all():
        raise ValueError("partial derivatives must be finite.")
    if not np.isfinite(tolerance) or tolerance <= 0.0:
        raise ValueError("tolerance must be finite and positive.")
    norm_u = np.linalg.norm(du, axis=-1)
    norm_v = np.linalg.norm(dv, axis=-1)
    cross_norm = np.linalg.norm(np.cross(du, dv), axis=-1)
    denominator = norm_u * norm_v
    sine_angle = np.divide(
        cross_norm,
        denominator,
        out=np.zeros_like(cross_norm),
        where=denominator > 0.0,
    )
    valid = (norm_u > tolerance) & (norm_v > tolerance) & (sine_angle > tolerance)
    return ImmersionDiagnostics(
        is_immersion_on_sample=bool(np.all(valid)),
        minimum_sine_angle=float(np.min(sine_angle)),
        minimum_area_jacobian=float(np.min(cross_norm)),
        maximum_area_jacobian=float(np.max(cross_norm)),
        violating_fraction=float(1.0 - np.mean(valid)),
    )


def gauss_map_degree(
    normals: FloatArray,
    faces: NDArray[np.int64],
    *,
    integer_tolerance: float = 5e-2,
) -> GaussMapDiagnostics:
    """Estimate degree of a triangulated Gauss map by signed spherical areas.

    normals are oriented, nonzero normal samples at domain vertices. faces
    must be consistently oriented triangles of a closed oriented domain mesh.
    """
    normal_values = np.asarray(normals, dtype=np.float64)
    triangles = np.asarray(faces, dtype=np.int64)
    if normal_values.ndim != 2 or normal_values.shape[1] != 3 or normal_values.shape[0] < 4:
        raise ValueError("normals must have shape (N, 3), N >= 4.")
    if triangles.ndim != 2 or triangles.shape[1] != 3 or triangles.shape[0] < 4:
        raise ValueError("faces must have shape (M, 3), M >= 4.")
    if not np.isfinite(normal_values).all():
        raise ValueError("normal samples must be finite.")
    if np.any(triangles < 0) or np.any(triangles >= normal_values.shape[0]):
        raise ValueError("face indices are outside the normals array.")
    lengths = np.linalg.norm(normal_values, axis=1)
    if np.any(lengths <= np.finfo(np.float64).eps):
        raise ValueError("Gauss map contains a zero normal.")
    if not 0.0 < integer_tolerance < 0.5:
        raise ValueError("integer_tolerance must lie in (0, 0.5).")
    unit = normal_values / lengths[:, None]
    a = unit[triangles[:, 0]]
    b = unit[triangles[:, 1]]
    c = unit[triangles[:, 2]]
    determinant = np.einsum("ij,ij->i", a, np.cross(b, c))
    denominator = (
        1.0
        + np.einsum("ij,ij->i", a, b)
        + np.einsum("ij,ij->i", b, c)
        + np.einsum("ij,ij->i", c, a)
    )
    solid_angles = 2.0 * np.arctan2(determinant, denominator)
    degree = float(np.sum(solid_angles) / (4.0 * np.pi))
    nearest_integer = int(np.rint(degree))
    residual = abs(degree - nearest_integer)
    return GaussMapDiagnostics(
        degree=degree,
        nearest_integer=nearest_integer,
        integer_residual=float(residual),
        is_integer_degree=residual <= integer_tolerance,
    )
