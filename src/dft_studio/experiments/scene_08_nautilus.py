"""Numerical geometry and bilateral Fourier model for film Scene 08.

The preferred production input is the original single-component binary mask.
When that mask is absent, the analysis accepts the repository's explicitly
source-derived SVG boundary and tags every derived result accordingly. It does
not silently substitute the SVG's measurements for the mask measurements in
the film specification.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]
ComplexArray = NDArray[np.complex128]
IntArray = NDArray[np.int64]

SCENE_DURATION_SECONDS = 205
SCENE_FPS = 60
SHOT_DURATIONS_SECONDS = (36, 44, 40, 50, 35)
SHOT_FRAME_COUNTS = tuple(seconds * SCENE_FPS for seconds in SHOT_DURATIONS_SECONDS)
SCENE_FRAME_COUNT = SCENE_DURATION_SECONDS * SCENE_FPS


@dataclass(frozen=True, slots=True)
class NautilusAnalysis:
    """Measured two-dimensional outline and its differential/spectral models."""

    source_path: str
    source_kind: str
    source_dimensions: tuple[int, int]
    source_vertex_count: int
    points_xy: FloatArray
    area: float
    perimeter: float
    boundary_centroid_xy: FloatArray
    area_centroid_xy: FloatArray
    centroid_separation_px: float
    covariance_boundary: FloatArray
    covariance_area: FloatArray
    boundary_axis_angle_deg: float
    area_axis_angle_deg: float
    inertia_axis_difference_deg: float
    parameter: FloatArray
    samples_xy: FloatArray
    contour: ComplexArray
    ds: float
    frenet_tangent: ComplexArray
    frenet_normal: ComplexArray
    curvature_raw: FloatArray
    curvature_by_sigma: dict[float, FloatArray]
    curvature_p95_by_sigma: dict[float, float]
    polar_rays_boundary: IntArray
    polar_rays_area: IntArray
    fourier_indices: IntArray
    coefficients: ComplexArray
    reconstruction_rms: dict[int, float]
    rms_error_k256: float
    max_error_k256: float
    parseval_relative_error: float

    @property
    def centroid_xy(self) -> FloatArray:
        """Area centroid in source-image coordinates (x right, y down)."""
        return self.area_centroid_xy

    @property
    def covariance(self) -> FloatArray:
        """Area covariance tensor, retained for compact scene plotting."""
        return self.covariance_area

    @property
    def curvature_regularized(self) -> FloatArray:
        """Curvature after the 4 px periodic Gaussian coordinate smoothing."""
        return self.curvature_by_sigma[4.0]

    def reconstruct(self, parameter: FloatArray, *, order: int | None = None) -> ComplexArray:
        """Evaluate the bilateral series in coordinates relative to the area centroid."""
        t = np.asarray(parameter, dtype=np.float64)
        if t.ndim != 1 or not np.isfinite(t).all():
            raise ValueError("parameter must be a finite one-dimensional array")
        use = np.ones(self.fourier_indices.size, dtype=bool)
        if order is not None:
            if isinstance(order, bool) or not isinstance(order, (int, np.integer)) or order < 0:
                raise ValueError("order must be a non-negative integer or None")
            use = np.abs(self.fourier_indices) <= int(order)
        return np.exp(2j * np.pi * np.outer(t, self.fourier_indices[use])) @ self.coefficients[use]


def _validate_points(points: NDArray[np.floating]) -> FloatArray:
    values = np.asarray(points, dtype=np.float64)
    if values.ndim != 2 or values.shape[1] != 2 or values.shape[0] < 3:
        raise ValueError("points must be a finite Nx2 polygon with N >= 3")
    if not np.isfinite(values).all():
        raise ValueError("points must contain only finite coordinates")
    keep = np.ones(values.shape[0], dtype=bool)
    keep[1:] = np.linalg.norm(np.diff(values, axis=0), axis=1) > 1e-10
    values = values[keep]
    if values.shape[0] > 1 and np.linalg.norm(values[0] - values[-1]) <= 1e-10:
        values = values[:-1]
    if values.shape[0] < 3:
        raise ValueError("closed contour has fewer than three distinct vertices")
    return values


def _load_svg_points(path: Path) -> tuple[FloatArray, tuple[int, int]]:
    root = ET.parse(path).getroot()
    path_element = next(
        (node for node in root.iter() if node.tag.rsplit("}", 1)[-1] == "path"),
        None,
    )
    if path_element is None or "d" not in path_element.attrib:
        raise ValueError("SVG must contain a path element with a d attribute")
    tokens = re.findall(
        r"[MLZmlz]|[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?",
        path_element.attrib["d"],
    )
    points: list[tuple[float, float]] = []
    command: str | None = None
    index = 0
    closed = False
    while index < len(tokens):
        token = tokens[index]
        if token.upper() in {"M", "L", "Z"}:
            command = token.upper()
            closed = closed or command == "Z"
            index += 1
            if command == "Z":
                continue
        if command not in {"M", "L"} or index + 1 >= len(tokens):
            raise ValueError("SVG path must use only absolute M, L and Z commands")
        points.append((float(tokens[index]), float(tokens[index + 1])))
        index += 2
        if command == "M":
            command = "L"
    if not closed:
        raise ValueError("SVG outline must be explicitly closed with Z")
    view_box = [float(value) for value in root.attrib.get("viewBox", "").split()]
    if len(view_box) != 4:
        raise ValueError("SVG must declare a four-value viewBox")
    dimensions = (int(round(view_box[2])), int(round(view_box[3])))
    return _validate_points(np.asarray(points, dtype=np.float64)), dimensions


def _load_binary_mask(path: Path) -> tuple[FloatArray, float, tuple[int, int], FloatArray]:
    """Extract the single largest external component from a binary raster mask."""
    try:
        import cv2
    except ImportError as exc:  # pragma: no cover - only triggered in a reduced env
        raise RuntimeError("OpenCV is required to extract a raster component mask") from exc
    mask_image = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if mask_image is None:
        raise FileNotFoundError(path)
    mask = (mask_image > 0).astype(np.uint8)
    area_pixels = float(np.count_nonzero(mask))
    if area_pixels <= 0.0:
        raise ValueError("binary Nautilus mask is empty")
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not contours:
        raise ValueError("no external contour found in binary Nautilus mask")
    contour = max(contours, key=cv2.contourArea).reshape(-1, 2).astype(np.float64)
    moments = cv2.moments(mask, binaryImage=True)
    centroid = np.array(
        [moments["m10"] / moments["m00"], moments["m01"] / moments["m00"]],
        dtype=np.float64,
    )
    return (
        _validate_points(contour),
        area_pixels,
        (int(mask.shape[1]), int(mask.shape[0])),
        centroid,
    )


def _polygon_area_centroid(points: FloatArray) -> tuple[float, FloatArray, float]:
    p = _validate_points(points)
    q = np.roll(p, -1, axis=0)
    cross = p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]
    signed = 0.5 * float(np.sum(cross))
    if abs(signed) <= 1e-12:
        raise ValueError("polygon has zero signed area")
    centroid = np.array(
        [
            np.sum((p[:, 0] + q[:, 0]) * cross) / (6.0 * signed),
            np.sum((p[:, 1] + q[:, 1]) * cross) / (6.0 * signed),
        ],
        dtype=np.float64,
    )
    return abs(signed), centroid, signed


def _principal_axis_angle(covariance: FloatArray) -> float:
    eigenvalues, eigenvectors = np.linalg.eigh(covariance)
    axis = eigenvectors[:, int(np.argmax(eigenvalues))]
    return float(np.degrees(np.arctan2(axis[1], axis[0])))


def _geometry_moments(points: FloatArray) -> dict[str, object]:
    p = _validate_points(points)
    q = np.roll(p, -1, axis=0)
    edge = q - p
    lengths = np.linalg.norm(edge, axis=1)
    perimeter = float(lengths.sum())
    if perimeter <= 0:
        raise ValueError("perimeter must be positive")
    midpoint = 0.5 * (p + q)
    boundary_centroid = np.sum(midpoint * lengths[:, None], axis=0) / perimeter
    centered_midpoint = midpoint - boundary_centroid
    covariance_boundary = (centered_midpoint.T * lengths) @ centered_midpoint / perimeter

    area, area_centroid, signed_area = _polygon_area_centroid(p)
    cross = p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]
    sign = 1.0 if signed_area > 0.0 else -1.0
    raw_x2 = (
        sign * np.sum((p[:, 0] ** 2 + p[:, 0] * q[:, 0] + q[:, 0] ** 2) * cross) / (12.0 * area)
    )
    raw_y2 = (
        sign * np.sum((p[:, 1] ** 2 + p[:, 1] * q[:, 1] + q[:, 1] ** 2) * cross) / (12.0 * area)
    )
    raw_xy = (
        sign
        * np.sum(
            (
                2.0 * p[:, 0] * p[:, 1]
                + p[:, 0] * q[:, 1]
                + q[:, 0] * p[:, 1]
                + 2.0 * q[:, 0] * q[:, 1]
            )
            * cross
        )
        / (24.0 * area)
    )
    covariance_area = np.array(
        [
            [raw_x2 - area_centroid[0] ** 2, raw_xy - area_centroid[0] * area_centroid[1]],
            [raw_xy - area_centroid[0] * area_centroid[1], raw_y2 - area_centroid[1] ** 2],
        ],
        dtype=np.float64,
    )
    angle_boundary = _principal_axis_angle(covariance_boundary)
    angle_area = _principal_axis_angle(covariance_area)
    angle_difference = abs((angle_area - angle_boundary + 90.0) % 180.0 - 90.0)
    return {
        "area": area,
        "signed_area": signed_area,
        "perimeter": perimeter,
        "boundary_centroid_xy": boundary_centroid,
        "area_centroid_xy": area_centroid,
        "covariance_boundary": covariance_boundary,
        "covariance_area": covariance_area,
        "boundary_axis_angle_deg": angle_boundary,
        "area_axis_angle_deg": angle_area,
        "inertia_axis_difference_deg": angle_difference,
        "centroid_separation_px": float(np.linalg.norm(boundary_centroid - area_centroid)),
    }


def _uniform_arclength(points: FloatArray, count: int) -> tuple[FloatArray, FloatArray, float]:
    if isinstance(count, bool) or not isinstance(count, int) or count < 16:
        raise ValueError("sample count must be an integer >= 16")
    p = _validate_points(points)
    closed = np.vstack((p, p[0]))
    segment_lengths = np.linalg.norm(np.diff(closed, axis=0), axis=1)
    cumulative = np.concatenate(([0.0], np.cumsum(segment_lengths)))
    perimeter = float(cumulative[-1])
    if perimeter <= 0.0:
        raise ValueError("contour has zero perimeter")
    targets = np.arange(count, dtype=np.float64) * perimeter / count
    x = np.interp(targets, cumulative, closed[:, 0])
    y = np.interp(targets, cumulative, closed[:, 1])
    parameter = np.arange(count, dtype=np.float64) / count
    return parameter, np.column_stack((x, y)).astype(np.float64), perimeter / count


def _ray_intersection_counts(points: FloatArray, origin: FloatArray, count: int = 3600) -> IntArray:
    """Count positive intersections of equally spaced rays with a closed polygon."""
    if count < 1:
        raise ValueError("ray count must be positive")
    p = _validate_points(points)
    o = np.asarray(origin, dtype=np.float64)
    if o.shape != (2,) or not np.isfinite(o).all():
        raise ValueError("ray origin must be a finite 2-vector")
    starts = p - o
    vectors = np.roll(starts, -1, axis=0) - starts
    theta = 2.0 * np.pi * np.arange(count, dtype=np.float64) / count
    directions = np.column_stack((np.cos(theta), np.sin(theta)))
    counts = np.zeros(count, dtype=np.int64)
    for offset in range(0, count, 96):
        d = directions[offset : offset + 96]
        den = d[:, 0, None] * vectors[None, :, 1] - d[:, 1, None] * vectors[None, :, 0]
        valid = np.abs(den) > 1e-11
        t = np.divide(
            starts[None, :, 0] * vectors[None, :, 1] - starts[None, :, 1] * vectors[None, :, 0],
            den,
            out=np.zeros_like(den),
            where=valid,
        )
        u = np.divide(
            starts[None, :, 0] * d[:, 1, None] - starts[None, :, 1] * d[:, 0, None],
            den,
            out=np.zeros_like(den),
            where=valid,
        )
        hit = valid & (t > 1e-9) & (u >= -1e-10) & (u < 1.0 - 1e-10)
        counts[offset : offset + len(d)] = np.sum(hit, axis=1)
    return counts


def _frenet(z: ComplexArray, ds: float) -> tuple[ComplexArray, ComplexArray, FloatArray]:
    if not np.isfinite(ds) or ds <= 0.0:
        raise ValueError("arc-length step must be positive")
    first = (np.roll(z, -1) - np.roll(z, 1)) / (2.0 * ds)
    second = (np.roll(z, -1) - 2.0 * z + np.roll(z, 1)) / (ds**2)
    speed = np.abs(first)
    if np.any(speed < 1e-10):
        raise ValueError("degenerate tangent detected on contour")
    tangent = first / speed
    normal = 1j * tangent
    curvature = np.imag(np.conjugate(first) * second) / speed**3
    return tangent, normal, curvature.astype(np.float64)


def _gaussian_smooth_complex(z: ComplexArray, ds: float, sigma_px: float) -> ComplexArray:
    """Periodic Gaussian convolution of x(s),y(s) using its exact FFT transfer."""
    if not np.isfinite(sigma_px) or sigma_px < 0.0:
        raise ValueError("sigma must be finite and non-negative")
    if sigma_px == 0.0:
        return z.copy()
    frequency_cycles_per_px = np.fft.fftfreq(z.size, d=ds)
    transfer = np.exp(-2.0 * np.pi**2 * sigma_px**2 * frequency_cycles_per_px**2)
    return np.fft.ifft(np.fft.fft(z) * transfer).astype(np.complex128)


def _bilateral_coefficients(z: ComplexArray) -> tuple[IntArray, ComplexArray]:
    n = z.size
    indices = np.rint(np.fft.fftfreq(n) * n).astype(np.int64)
    coeff = np.fft.fft(z) / n
    order = np.argsort(indices)
    return indices[order], coeff[order].astype(np.complex128)


def _reconstruct(
    indices: IntArray, coefficients: ComplexArray, parameter: FloatArray, order: int | None = None
) -> ComplexArray:
    use = np.ones(indices.size, dtype=bool) if order is None else np.abs(indices) <= int(order)
    return np.exp(2j * np.pi * np.outer(parameter, indices[use])) @ coefficients[use]


def _angle_difference(a: float, b: float) -> float:
    return abs((a - b + 90.0) % 180.0 - 90.0)


def analyze_nautilus_contour(
    source_path: str | Path,
    *,
    n_samples: int = 4096,
    ray_count: int = 3600,
    smoothing_sigmas_px: Iterable[float] = (1.0, 2.0, 4.0, 8.0),
) -> NautilusAnalysis:
    """Analyze a binary mask (when supplied) or the available source-derived SVG."""
    source = Path(source_path)
    if source.suffix.lower() == ".svg":
        points, dimensions = _load_svg_points(source)
        mask_area = None
        source_kind = "simplified_source_derived_svg_boundary_not_binary_mask"
        metrics = _geometry_moments(points)
        area = float(metrics["area"])
        area_centroid = np.asarray(metrics["area_centroid_xy"], dtype=np.float64)
    else:
        points, mask_area, dimensions, pixel_centroid = _load_binary_mask(source)
        source_kind = "binary_single_component_mask"
        metrics = _geometry_moments(points)
        area = mask_area
        area_centroid = pixel_centroid
    parameter, samples, ds = _uniform_arclength(points, n_samples)
    # In the mathematical complex plane, image rows point down; use y-up.
    area_origin = complex(area_centroid[0], -area_centroid[1])
    z = (samples[:, 0] - 1j * samples[:, 1] - area_origin).astype(np.complex128)
    tangent, normal, curvature_raw = _frenet(z, ds)
    curvature_by_sigma: dict[float, FloatArray] = {}
    curvature_p95: dict[float, float] = {}
    for sigma in smoothing_sigmas_px:
        smooth_z = _gaussian_smooth_complex(z, ds, float(sigma))
        _, _, kappa = _frenet(smooth_z, ds)
        curvature_by_sigma[float(sigma)] = kappa
        curvature_p95[float(sigma)] = float(np.percentile(np.abs(kappa), 95.0))
    indices, coefficients = _bilateral_coefficients(z)
    target_orders = (1, 8, 32, 64, 128, 256)
    rms_by_order = {
        order: float(
            np.sqrt(np.mean(np.abs(z - _reconstruct(indices, coefficients, parameter, order)) ** 2))
        )
        for order in target_orders
    }
    full = _reconstruct(indices, coefficients, parameter)
    parseval_left = float(np.mean(np.abs(z) ** 2))
    parseval_right = float(np.sum(np.abs(coefficients) ** 2))
    parseval_relative_error = abs(parseval_left - parseval_right) / max(parseval_left, 1e-15)
    recon256 = _reconstruct(indices, coefficients, parameter, 256)
    residual256 = np.abs(z - recon256)
    rays_boundary = _ray_intersection_counts(
        points, np.asarray(metrics["boundary_centroid_xy"]), ray_count
    )
    rays_area = _ray_intersection_counts(points, area_centroid, ray_count)
    axis_boundary = float(metrics["boundary_axis_angle_deg"])
    axis_area = float(metrics["area_axis_angle_deg"])
    return NautilusAnalysis(
        source_path=str(source),
        source_kind=source_kind,
        source_dimensions=dimensions,
        source_vertex_count=int(len(points)),
        points_xy=points,
        area=area,
        perimeter=float(metrics["perimeter"]),
        boundary_centroid_xy=np.asarray(metrics["boundary_centroid_xy"], dtype=np.float64),
        area_centroid_xy=area_centroid,
        centroid_separation_px=float(
            np.linalg.norm(np.asarray(metrics["boundary_centroid_xy"]) - area_centroid)
        ),
        covariance_boundary=np.asarray(metrics["covariance_boundary"], dtype=np.float64),
        covariance_area=np.asarray(metrics["covariance_area"], dtype=np.float64),
        boundary_axis_angle_deg=axis_boundary,
        area_axis_angle_deg=axis_area,
        inertia_axis_difference_deg=_angle_difference(axis_boundary, axis_area),
        parameter=parameter,
        samples_xy=samples,
        contour=z,
        ds=ds,
        frenet_tangent=tangent,
        frenet_normal=normal,
        curvature_raw=curvature_raw,
        curvature_by_sigma=curvature_by_sigma,
        curvature_p95_by_sigma=curvature_p95,
        polar_rays_boundary=rays_boundary,
        polar_rays_area=rays_area,
        fourier_indices=indices,
        coefficients=coefficients,
        reconstruction_rms=rms_by_order,
        rms_error_k256=rms_by_order[256],
        max_error_k256=float(np.max(residual256)),
        parseval_relative_error=parseval_relative_error,
    )


def select_epicycle_terms(
    indices: NDArray[np.integer], coefficients: ComplexArray, count: int = 256
) -> tuple[IntArray, ComplexArray]:
    """Select exactly `count` signed modes in order 0,+1,-1,+2,-2,..."""
    idx = np.asarray(indices, dtype=np.int64)
    coeff = np.asarray(coefficients, dtype=np.complex128)
    if (
        idx.ndim != 1
        or coeff.shape != idx.shape
        or isinstance(count, bool)
        or not isinstance(count, int)
        or count < 1
        or count > idx.size
    ):
        raise ValueError("invalid mode arrays or epicycle term count")
    positions = {int(k): i for i, k in enumerate(idx)}
    order = [0]
    for k in range(1, int(np.max(np.abs(idx))) + 1):
        order.extend((k, -k))
    selected = np.asarray([positions[k] for k in order if k in positions][:count], dtype=np.int64)
    if selected.size != count:
        raise ValueError("requested more terms than available Fourier modes")
    return idx[selected], coeff[selected]


def epicycle_partial_sum(
    indices: NDArray[np.integer], coefficients: ComplexArray, parameter: float, count: int = 256
) -> ComplexArray:
    """Return head-to-tail partial sums for one epicycle-chain time parameter."""
    selected_indices, selected_coeff = select_epicycle_terms(indices, coefficients, count)
    vectors = selected_coeff * np.exp(2j * np.pi * selected_indices * float(parameter))
    return np.concatenate(([0j], np.cumsum(vectors))).astype(np.complex128)
