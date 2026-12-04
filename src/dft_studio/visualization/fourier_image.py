"""Fourier reconstruction for independent closed and open illustration strokes.

Closed contours use periodic Fourier coefficients. Open strokes are extended by
reflection (forward, then backward) and are drawn only over the forward half of
that period, so no artificial closing segment is shown.
"""

from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]
ComplexArray = NDArray[np.complex128]
_TOKEN = re.compile(r"[A-Za-z]|[-+]?(?:\d*\.)?\d+(?:[eE][-+]?\d+)?")
_SVG = "{http://www.w3.org/2000/svg}"


@dataclass(frozen=True)
class VectorContour:
    contour_id: str
    points: FloatArray
    closed: bool
    category: str = "detail"
    color: str = "#55CDE0"


@dataclass(frozen=True)
class FourierTrace:
    contour_id: str
    points: ComplexArray
    coefficients: dict[int, complex]
    closed: bool
    category: str
    color: str
    sample_count: int
    periodic_sample_count: int
    max_harmonic: int
    resampling_error_max: float
    source_points: ComplexArray

    @property
    def draw_end(self) -> float:
        return 1.0 if self.closed else 0.5


def _deduplicate(points: FloatArray, *, closed: bool) -> FloatArray:
    values = np.asarray(points, dtype=np.float64)
    if values.ndim != 2 or values.shape[1] != 2:
        raise ValueError("points must have shape (n, 2)")
    if len(values) < 2 or not np.isfinite(values).all():
        raise ValueError("a contour requires at least two finite points")
    keep = np.ones(len(values), dtype=bool)
    keep[1:] = np.linalg.norm(np.diff(values, axis=0), axis=1) > 1e-10
    result = values[keep]
    if closed and len(result) > 1 and np.linalg.norm(result[0] - result[-1]) < 1e-10:
        result = result[:-1]
    if len(result) < (3 if closed else 2):
        raise ValueError("contour has too few distinct points")
    return result


def polyline_length(points: FloatArray, *, closed: bool) -> float:
    values = _deduplicate(points, closed=closed)
    chain = np.vstack((values, values[0])) if closed else values
    return float(np.linalg.norm(np.diff(chain, axis=0), axis=1).sum())


def resample_uniform(points: FloatArray, count: int, *, closed: bool) -> FloatArray:
    """Resample uniformly in cumulative arclength without changing topology."""
    if isinstance(count, bool) or count < (3 if closed else 2):
        raise ValueError("sample count is too small for the requested topology")
    source = _deduplicate(points, closed=closed)
    chain = np.vstack((source, source[0])) if closed else source
    lengths = np.linalg.norm(np.diff(chain, axis=0), axis=1)
    cumulative = np.concatenate(([0.0], np.cumsum(lengths)))
    if cumulative[-1] <= 1e-12:
        raise ValueError("contour has zero length")
    targets = np.linspace(0.0, cumulative[-1], count, endpoint=not closed)
    return np.column_stack(
        (
            np.interp(targets, cumulative, chain[:, 0]),
            np.interp(targets, cumulative, chain[:, 1]),
        )
    ).astype(np.float64)


def periodic_extension(points: FloatArray, *, closed: bool) -> ComplexArray:
    """Build the periodic complex sequence; open paths use forward/reflected data."""
    source = _deduplicate(points, closed=closed)
    values = source[:, 0] + 1j * source[:, 1]
    if closed:
        return values.astype(np.complex128)
    # Do not duplicate either endpoint in the reflected return traversal.
    return np.concatenate((values, values[-2:0:-1])).astype(np.complex128)


def calculate_fourier_coefficients(samples: ComplexArray, max_harmonic: int) -> dict[int, complex]:
    values = np.asarray(samples, dtype=np.complex128)
    if values.ndim != 1 or len(values) < 4:
        raise ValueError("Fourier input must be a one-dimensional sequence of >=4 samples")
    if isinstance(max_harmonic, bool) or max_harmonic < 0 or max_harmonic > len(values) // 2:
        raise ValueError("max_harmonic must not exceed the Nyquist index")
    spectrum = np.fft.fft(values) / len(values)
    result: dict[int, complex] = {}
    for index in range(len(values)):
        harmonic = index if index < (len(values) + 1) // 2 else index - len(values)
        if abs(harmonic) <= max_harmonic:
            result[harmonic] = complex(spectrum[index])
    return result


def evaluate_fourier(
    coefficients: dict[int, complex], parameter: float | FloatArray
) -> ComplexArray:
    t = np.asarray(parameter, dtype=np.float64)
    result = np.zeros(t.shape, dtype=np.complex128)
    for harmonic, coefficient in coefficients.items():
        result += coefficient * np.exp(2j * np.pi * harmonic * t)
    return result


def order_error_metrics(
    target: ComplexArray,
    coefficients: dict[int, complex],
    *,
    draw_end: float,
    orders: tuple[int, ...] = (1, 2, 4, 8, 12, 16, 24, 32, 40),
) -> dict[str, dict[str, float]]:
    source = np.asarray(target, dtype=np.complex128)
    time = np.linspace(0.0, draw_end, len(source), endpoint=False)
    output: dict[str, dict[str, float]] = {}
    available = max(abs(key) for key in coefficients)
    for order in sorted(set(min(int(k), available) for k in orders) | {available}):
        subset = {k: v for k, v in coefficients.items() if abs(k) <= order}
        error = np.abs(evaluate_fourier(subset, time) - source)
        output[str(order)] = {
            "rmse": float(np.sqrt(np.mean(error**2))),
            "max_abs": float(np.max(error)),
        }
    return output


def maximum_resampling_deviation(
    original: FloatArray, sampled: FloatArray, *, closed: bool
) -> float:
    """Approximate one-sided vertex-to-polyline deviation in source coordinates."""
    source = _deduplicate(original, closed=closed)
    target = _deduplicate(sampled, closed=closed)
    chain = np.vstack((target, target[0])) if closed else target
    starts, vectors = chain[:-1], np.diff(chain, axis=0)
    denominator = np.einsum("ij,ij->i", vectors, vectors)
    maximum = 0.0
    for point in source:
        relative = point - starts
        fraction = np.divide(
            np.einsum("ij,ij->i", relative, vectors),
            denominator,
            out=np.zeros_like(denominator),
            where=denominator > 1e-18,
        )
        fraction = np.clip(fraction, 0.0, 1.0)
        nearest = starts + fraction[:, None] * vectors
        maximum = max(maximum, float(np.min(np.linalg.norm(nearest - point, axis=1))))
    return maximum


def build_fourier_trace(
    contour: VectorContour,
    *,
    sample_count: int = 320,
    max_harmonic: int = 40,
    view_box: tuple[float, float, float, float] | None = None,
    target_extent: float = 7.0,
) -> FourierTrace:
    source_points = np.asarray(contour.points, dtype=np.float64)
    if view_box is not None:
        x0, y0, width, height = view_box
        if width <= 0 or height <= 0 or target_extent <= 0:
            raise ValueError("view_box and target_extent must be positive.")
        scale = target_extent / max(width, height)
        normalized = np.column_stack(
            (
                (source_points[:, 0] - (x0 + width / 2.0)) * scale,
                -(
                    source_points[:, 1] - (y0 + height / 2.0)
                ) * scale,
            )
        )
    else:
        normalized = source_points.copy()
    normalized_contour = VectorContour(
        contour_id=contour.contour_id,
        points=normalized,
        closed=contour.closed,
        category=contour.category,
        color=contour.color,
    )
    sampled = resample_uniform(
        normalized_contour.points,
        sample_count,
        closed=normalized_contour.closed,
    )
    periodic = periodic_extension(sampled, closed=normalized_contour.closed)
    max_allowed = len(periodic) // 2
    order = min(max_harmonic, max_allowed)
    coefficients = calculate_fourier_coefficients(periodic, order)
    return FourierTrace(
        contour_id=contour.contour_id,
        points=periodic,
        coefficients=coefficients,
        closed=contour.closed,
        category=contour.category,
        color=contour.color,
        sample_count=sample_count,
        periodic_sample_count=len(periodic),
        max_harmonic=order,
        resampling_error_max=maximum_resampling_deviation(
            normalized_contour.points, sampled, closed=normalized_contour.closed
        ),
        source_points=np.asarray(
            normalized_contour.points[:, 0] + 1j * normalized_contour.points[:, 1],
            dtype=np.complex128,
        ),
    )


def _parse_svg_path(data: str, *, curve_steps: int = 24) -> tuple[FloatArray, bool]:
    tokens = _TOKEN.findall(data.replace(",", " "))
    points: list[tuple[float, float]] = []
    current = np.array([0.0, 0.0])
    start = current.copy()
    command = ""
    index = 0

    def read(count: int) -> list[float]:
        nonlocal index
        raw = tokens[index : index + count]
        if len(raw) != count:
            raise ValueError("malformed SVG path data")
        try:
            values = [float(item) for item in raw]
        except ValueError as error:
            raise ValueError("malformed SVG path data") from error
        index += count
        return values

    closed = False
    while index < len(tokens):
        if re.fullmatch(r"[A-Za-z]", tokens[index]):
            command = tokens[index]
            index += 1
        if not command:
            raise ValueError("SVG path must start with a command")
        relative = command.islower()
        op = command.upper()
        if op == "Z":
            points.append((float(start[0]), float(start[1])))
            current = start.copy()
            closed = True
            command = ""
            continue
        if op == "M":
            x, y = read(2)
            target = np.array([x, y], dtype=float)
            if relative:
                target += current
            current = target
            start = target.copy()
            points.append((float(current[0]), float(current[1])))
            command = "l" if relative else "L"
        elif op == "L":
            x, y = read(2)
            target = np.array([x, y], dtype=float)
            if relative:
                target += current
            current = target
            points.append((float(current[0]), float(current[1])))
        elif op == "H":
            x = read(1)[0]
            current = np.array([current[0] + x if relative else x, current[1]])
            points.append((float(current[0]), float(current[1])))
        elif op == "V":
            y = read(1)[0]
            current = np.array([current[0], current[1] + y if relative else y])
            points.append((float(current[0]), float(current[1])))
        elif op == "C":
            x1, y1, x2, y2, x3, y3 = read(6)
            p0 = current.copy()
            p1 = np.array([x1, y1], dtype=float)
            p2 = np.array([x2, y2], dtype=float)
            p3 = np.array([x3, y3], dtype=float)
            if relative:
                p1, p2, p3 = p1 + p0, p2 + p0, p3 + p0
            for u in np.linspace(1.0 / curve_steps, 1.0, curve_steps):
                q = (
                    (1 - u) ** 3 * p0
                    + 3 * (1 - u) ** 2 * u * p1
                    + 3 * (1 - u) * u**2 * p2
                    + u**3 * p3
                )
                points.append((float(q[0]), float(q[1])))
            current = p3
        elif op == "Q":
            x1, y1, x2, y2 = read(4)
            p0 = current.copy()
            p1 = np.array([x1, y1], dtype=float)
            p2 = np.array([x2, y2], dtype=float)
            if relative:
                p1, p2 = p1 + p0, p2 + p0
            for u in np.linspace(1.0 / curve_steps, 1.0, curve_steps):
                q = (1 - u) ** 2 * p0 + 2 * (1 - u) * u * p1 + u**2 * p2
                points.append((float(q[0]), float(q[1])))
            current = p2
        else:
            raise ValueError(f"unsupported SVG path command: {command}")
    return np.asarray(points, dtype=np.float64), closed


def load_svg_contours(
    path: str | Path,
) -> tuple[list[VectorContour], tuple[float, float, float, float]]:
    source = Path(path)
    root = ET.parse(source).getroot()
    view_box = tuple(float(v) for v in root.attrib.get("viewBox", "0 0 100 100").split())
    if len(view_box) != 4:
        raise ValueError("SVG viewBox must contain four values")
    contours: list[VectorContour] = []
    for index, element in enumerate(root.iter(f"{_SVG}path")):
        path_data = element.attrib.get("d", "").strip()
        if not path_data:
            continue
        points, parsed_closed = _parse_svg_path(path_data)
        closed = parsed_closed or path_data.rstrip().upper().endswith("Z")
        contours.append(
            VectorContour(
                contour_id=element.attrib.get("id", f"trace_{index:03d}"),
                points=points,
                closed=closed,
                category=element.attrib.get("data-category", "detail"),
                color=element.attrib.get("stroke", root.attrib.get("stroke", "#55CDE0")),
            )
        )
    if not contours:
        raise ValueError(f"no SVG path elements found in {source}")
    return contours, view_box  # type: ignore[return-value]


def write_fourier_manifest(
    traces: list[FourierTrace],
    destination: str | Path,
    *,
    source_path: str | Path,
    view_box: tuple[float, float, float, float],
    requested_max_harmonic: int,
    source_metadata: dict[str, Any] | None = None,
    simplification_errors: dict[str, float] | None = None,
) -> Path:
    payload: dict[str, Any] = {
        "schema": "dft-studio/fourier-image-traces/v1",
        "source": {
            "path": str(source_path),
            **(source_metadata or {}),
        },
        "view_box": list(view_box),
        "sample_count_per_trace": traces[0].sample_count if traces else 0,
        "requested_max_harmonic": requested_max_harmonic,
        "contour_count": len(traces),
        "closed_contours": sum(trace.closed for trace in traces),
        "open_contours": sum(not trace.closed for trace in traces),
        "coefficient_convention": "c_k = (1/N) sum_n z_n exp(-j 2 pi k n/N)",
        "synthesis_convention": "z_K(t) = sum_|k|<=K c_k exp(j 2 pi k t)",
        "traces": [],
    }
    for trace in traces:
        source_xy = np.column_stack(
            (trace.source_points.real, trace.source_points.imag)
        )
        sensitivity: dict[str, float] = {}
        for requested_count in (48, 96, 128, 192, 256, 384):
            minimum = 3 if trace.closed else 2
            count = max(requested_count, minimum)
            resampled = resample_uniform(
                source_xy, count, closed=trace.closed
            )
            sensitivity[str(count)] = maximum_resampling_deviation(
                source_xy, resampled, closed=trace.closed
            )
        payload["traces"].append(
            {
                "id": trace.contour_id,
                "topology": ("closed-periodic" if trace.closed else "open-reflection-periodic"),
                "category": trace.category,
                "color": trace.color,
                "sample_count": trace.sample_count,
                "periodic_sample_count": trace.periodic_sample_count,
                "max_harmonic": trace.max_harmonic,
                "draw_end": trace.draw_end,
                "resampling_error_max_model_units": trace.resampling_error_max,
                "resampling_sensitivity_by_count_model_units": sensitivity,
                "simplification_error_max_px": (simplification_errors or {}).get(
                    trace.contour_id
                ),
                "coefficients": {
                    str(k): [float(v.real), float(v.imag)] for k, v in trace.coefficients.items()
                },
                "fourier_error_by_order": order_error_metrics(
                    trace.points, trace.coefficients, draw_end=1.0
                ),
            }
        )
    target = Path(destination)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return target
