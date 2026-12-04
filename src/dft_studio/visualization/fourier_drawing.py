"""Fourier reconstruction for independent open strokes and closed image contours."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]
ComplexArray = NDArray[np.complex128]


@dataclass(frozen=True, slots=True)
class ContourPath:
    """One independent open stroke or closed outline in image coordinates."""

    path_id: str
    points: FloatArray
    closed: bool
    group: str = "drawing"
    role: str = "contour"
    color: str = "#55D6C2"

    def __post_init__(self) -> None:
        points = np.asarray(self.points, dtype=np.float64)
        minimum = 3 if self.closed else 2
        if points.ndim != 2 or points.shape[1] != 2 or len(points) < minimum:
            raise ValueError("A path needs at least three closed or two open 2D points.")
        if not np.isfinite(points).all():
            raise ValueError("Contour coordinates must be finite.")
        if not self.path_id.strip():
            raise ValueError("path_id must not be empty.")
        object.__setattr__(self, "points", points)


@dataclass(frozen=True, slots=True)
class FourierContour:
    """Discrete Fourier model; open curves retain distinct endpoints via affine drift."""

    path_id: str
    closed: bool
    start: complex
    end: complex
    frequencies: NDArray[np.int64]
    coefficients: ComplexArray
    sample_count: int
    source_group: str
    role: str
    color: str

    def evaluate(
        self, parameter: float | FloatArray, order: int | None = None
    ) -> complex | ComplexArray:
        values = np.asarray(parameter, dtype=np.float64)
        if not np.isfinite(values).all():
            raise ValueError("Fourier parameters must be finite.")
        if order is not None and (isinstance(order, bool) or int(order) < 0):
            raise ValueError("Fourier order must be a non-negative integer.")
        mask = (
            np.ones(len(self.frequencies), dtype=bool)
            if order is None
            else np.abs(self.frequencies) <= int(order)
        )
        frequencies = self.frequencies[mask]
        coefficients = self.coefficients[mask]
        flat = values.reshape(-1)
        phase = np.exp(2j * np.pi * np.outer(flat, frequencies))
        result = phase @ coefficients
        if not self.closed:
            result += self.start + (self.end - self.start) * flat
        result = result.reshape(values.shape)
        return complex(result) if values.ndim == 0 else result.astype(np.complex128)

    def ordered_terms(self, order: int | None = None) -> list[tuple[int, complex]]:
        """Return head-to-tail frequency order: 0,+1,-1,+2,-2,..."""
        mask = (
            np.ones(len(self.frequencies), dtype=bool)
            if order is None
            else np.abs(self.frequencies) <= int(order)
        )
        terms = [
            (int(k), complex(value))
            for k, value in zip(self.frequencies[mask], self.coefficients[mask], strict=True)
        ]
        return sorted(terms, key=lambda item: (abs(item[0]), item[0] < 0))


def resample_polyline(
    points: FloatArray, *, count: int, closed: bool, endpoint: bool = False
) -> ComplexArray:
    """Resample vertices uniformly by normalized arc length."""
    vertices = np.asarray(points, dtype=np.float64)
    if count < 8:
        raise ValueError("count must be at least 8.")
    if vertices.ndim != 2 or vertices.shape[1] != 2 or not np.isfinite(vertices).all():
        raise ValueError("points must be a finite (n, 2) array.")
    path = np.vstack([vertices, vertices[0]]) if closed else vertices
    lengths = np.linalg.norm(np.diff(path, axis=0), axis=1)
    cumulative = np.concatenate([[0.0], np.cumsum(lengths)])
    total = float(cumulative[-1])
    if total <= 1e-12:
        raise ValueError("A contour must have non-zero arc length.")
    parameters = np.linspace(0.0, 1.0, count, endpoint=endpoint)
    distances = parameters * total
    x = np.interp(distances, cumulative, path[:, 0])
    y = np.interp(distances, cumulative, path[:, 1])
    return np.asarray(x + 1j * y, dtype=np.complex128)


def fit_fourier_contour(path: ContourPath, *, sample_count: int = 1024) -> FourierContour:
    """Fit the complex Fourier coefficients to an arc-length-resampled path."""
    if sample_count < 64 or sample_count % 2:
        raise ValueError("sample_count must be an even integer of at least 64.")
    sampled = resample_polyline(path.points, count=sample_count, closed=path.closed)
    start = complex(sampled[0])
    end = complex(path.points[-1, 0] + 1j * path.points[-1, 1])
    if path.closed:
        residual = sampled
    else:
        t = np.arange(sample_count, dtype=np.float64) / sample_count
        residual = sampled - (start + (end - start) * t)
    coefficients = np.fft.fft(residual) / sample_count
    frequencies = np.rint(np.fft.fftfreq(sample_count, d=1.0 / sample_count)).astype(np.int64)
    return FourierContour(
        path.path_id,
        path.closed,
        start,
        end,
        frequencies,
        np.asarray(coefficients, dtype=np.complex128),
        sample_count,
        path.group,
        path.role,
        path.color,
    )


def point_to_polyline_distance(
    points: ComplexArray, polyline: ComplexArray, *, closed: bool
) -> FloatArray:
    """Minimum Euclidean distance from each query point to a polyline."""
    vertices = np.asarray(polyline, dtype=np.complex128)
    query = np.asarray(points, dtype=np.complex128).reshape(-1)
    if closed:
        vertices = np.concatenate([vertices, vertices[:1]])
    starts = vertices[:-1]
    vectors = vertices[1:] - starts
    denominator = np.maximum(np.abs(vectors) ** 2, 1e-24)
    offsets = query[:, None] - starts[None, :]
    projection = np.real(offsets * np.conjugate(vectors)[None, :]) / denominator[None, :]
    projection = np.clip(projection, 0.0, 1.0)
    closest = starts[None, :] + projection * vectors[None, :]
    return np.min(np.abs(query[:, None] - closest), axis=1)


def contour_error_metrics(
    path: ContourPath,
    model: FourierContour,
    *,
    order: int,
    validation_count: int = 2048,
    include_model_diagnostics: bool = True,
) -> dict[str, float | int | str | bool | None]:
    """Measure Fourier truncation and resampling sensitivity independently."""
    reference = resample_polyline(
        path.points, count=validation_count, closed=path.closed, endpoint=not path.closed
    )
    parameters = np.linspace(0.0, 1.0, validation_count, endpoint=not path.closed)
    reconstructed = np.asarray(model.evaluate(parameters, order=order), dtype=np.complex128)
    error = np.abs(reference - reconstructed)
    full_rmse = None
    sensitivity_rmse = None
    sensitivity_max = None
    if include_model_diagnostics:
        full = np.asarray(model.evaluate(parameters), dtype=np.complex128)
        higher = fit_fourier_contour(path, sample_count=model.sample_count * 2)
        sensitivity = np.asarray(
            higher.evaluate(parameters, order=order), dtype=np.complex128
        )
        full_error = np.abs(reference - full)
        delta = np.abs(sensitivity - reconstructed)
        full_rmse = float(np.sqrt(np.mean(full_error**2)))
        sensitivity_rmse = float(np.sqrt(np.mean(delta**2)))
        sensitivity_max = float(np.max(delta))
    return {
        "path_id": path.path_id,
        "closed": path.closed,
        "fourier_order": int(order),
        "sample_count": int(model.sample_count),
        "rmse": float(np.sqrt(np.mean(error**2))),
        "max_error": float(np.max(error)),
        "full_order_rmse": full_rmse,
        "resampling_sensitivity_rmse": sensitivity_rmse,
        "resampling_sensitivity_max": sensitivity_max,
    }


def measure_simplification_error(
    original: ContourPath, simplified: ContourPath, *, sample_count: int = 1024
) -> dict[str, float]:
    """Estimate geometric loss from simplification, not from Fourier truncation."""
    raw = resample_polyline(
        original.points,
        count=sample_count,
        closed=original.closed,
        endpoint=not original.closed,
    )
    reduced = resample_polyline(
        simplified.points,
        count=sample_count,
        closed=simplified.closed,
        endpoint=not simplified.closed,
    )
    forward = point_to_polyline_distance(raw, reduced, closed=simplified.closed)
    backward = point_to_polyline_distance(reduced, raw, closed=original.closed)
    return {
        "symmetric_mean_distance": float((np.mean(forward) + np.mean(backward)) / 2.0),
        "symmetric_max_distance": float(max(np.max(forward), np.max(backward))),
    }


def extract_raster_contours(
    image_path: str | Path,
    *,
    mode: str = "canny",
    canny_low: int = 45,
    canny_high: int = 130,
    threshold: int = 150,
    blur_kernel: int = 3,
    min_perimeter: float = 18.0,
    simplify_epsilon_px: float = 1.0,
) -> tuple[list[ContourPath], dict[str, Any]]:
    """Extract independent raster boundaries; requires optional OpenCV."""
    try:
        import cv2
    except ImportError as exc:
        raise RuntimeError(
            "Raster extraction requires OpenCV. Install opencv-python-headless "
            "in the current project environment."
        ) from exc
    source = Path(image_path)
    image = cv2.imread(str(source), cv2.IMREAD_COLOR)
    if image is None:
        raise FileNotFoundError(f"Could not read reference image: {source}")
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    if blur_kernel < 1 or blur_kernel % 2 == 0:
        raise ValueError("blur_kernel must be a positive odd integer.")
    filtered = cv2.GaussianBlur(gray, (blur_kernel, blur_kernel), 0) if blur_kernel > 1 else gray
    if mode == "canny":
        segmented = cv2.Canny(filtered, canny_low, canny_high)
    elif mode == "threshold":
        _, segmented = cv2.threshold(filtered, threshold, 255, cv2.THRESH_BINARY_INV)
    else:
        raise ValueError("mode must be either canny or threshold.")
    raw_contours, _hierarchy = cv2.findContours(segmented, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    paths: list[ContourPath] = []
    simplification: dict[str, dict[str, float]] = {}
    for contour in raw_contours:
        perimeter = float(cv2.arcLength(contour, True))
        if perimeter < min_perimeter:
            continue
        raw_points = np.asarray(contour, dtype=np.float64).reshape(-1, 2)
        simplified_points = np.asarray(
            cv2.approxPolyDP(contour, simplify_epsilon_px, True),
            dtype=np.float64,
        ).reshape(-1, 2)
        if len(raw_points) < 3 or len(simplified_points) < 3:
            continue
        path_id = f"raster_{len(paths):03d}"
        raw_path = ContourPath(path_id, raw_points, True, "raster", "raw-boundary")
        path = ContourPath(path_id, simplified_points, True, "raster", "extracted-boundary")
        paths.append(path)
        simplification[path_id] = measure_simplification_error(raw_path, path)
    paths.sort(
        key=lambda path: abs(float(cv2.contourArea(path.points.astype(np.float32)))),
        reverse=True,
    )
    metadata = {
        "source_image": str(source),
        "image_width": int(gray.shape[1]),
        "image_height": int(gray.shape[0]),
        "mode": mode,
        "grayscale": True,
        "blur_kernel": blur_kernel,
        "segmented_pixel_count": int(np.count_nonzero(segmented)),
        "raw_contour_count": len(raw_contours),
        "retained_contour_count": len(paths),
        "retrieval": "RETR_LIST; each returned boundary remains a separate path",
        "simplification_error_by_contour": simplification,
        "topology_note": (
            "Raster findContours returns boundaries of segmented regions, not inferred "
            "centerlines. Thick raster strokes may become paired boundary loops. It does "
            "not recover open pen strokes; supply explicit vector paths for those."
        ),
        "image_extraction_ground_truth_error": None,
    }
    return paths, metadata


def drawing_to_json(
    paths: list[ContourPath],
    models: list[FourierContour],
    *,
    source_metadata: dict[str, Any],
) -> dict[str, Any]:
    """Serialize separate source paths, coefficients, topology and provenance."""
    by_id = {model.path_id: model for model in models}
    contours: list[dict[str, Any]] = []
    for path in paths:
        model = by_id[path.path_id]
        contours.append(
            {
                "path_id": path.path_id,
                "closed": path.closed,
                "group": path.group,
                "role": path.role,
                "color": path.color,
                "points_xy": path.points.tolist(),
                "fourier": {
                    "sample_count": model.sample_count,
                    "frequencies": model.frequencies.tolist(),
                    "coefficients_real": model.coefficients.real.tolist(),
                    "coefficients_imag": model.coefficients.imag.tolist(),
                    "open_path_affine_start": [model.start.real, model.start.imag],
                    "open_path_affine_end": [model.end.real, model.end.imag],
                },
            }
        )
    return {
        "schema": "dft-studio.fourier-drawing.v1",
        "parameterization": "normalized arc length",
        "closed_curve_model": "z(t) = sum_k c_k exp(j 2 pi k t)",
        "open_curve_model": "z(t) = (1-t) z0 + t z1 + sum_k d_k exp(j 2 pi k t)",
        "source_metadata": source_metadata,
        "contour_count": len(paths),
        "contours": contours,
    }


def write_drawing_svg(
    paths: list[ContourPath],
    destination: str | Path,
    *,
    stroke_width: float = 2.4,
    padding: float = 20.0,
) -> Path:
    """Export a target SVG with separate path elements and preserved open endpoints."""
    target = Path(destination)
    target.parent.mkdir(parents=True, exist_ok=True)
    all_points = np.vstack([path.points for path in paths])
    minimum = np.min(all_points, axis=0) - padding
    maximum = np.max(all_points, axis=0) + padding
    width, height = maximum - minimum
    view_box = f"{minimum[0]:.5f} {minimum[1]:.5f} {width:.5f} {height:.5f}"
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view_box}">',
        '<g fill="none" stroke-linecap="round" stroke-linejoin="round">',
    ]
    for path in paths:
        move = path.points[0]
        body = " ".join(f"L {x:.5f} {y:.5f}" for x, y in path.points[1:])
        close = " Z" if path.closed else ""
        lines.append(
            f'<path d="M {move[0]:.5f} {move[1]:.5f} {body}{close}" '
            f'stroke="{path.color}" stroke-width="{stroke_width:.4f}" '
            f'data-path-id="{path.path_id}" data-closed="{str(path.closed).lower()}"/>'
        )
    lines.extend(["</g>", "</svg>"])
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target


def save_drawing_json(data: dict[str, Any], destination: str | Path) -> Path:
    target = Path(destination)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return target
