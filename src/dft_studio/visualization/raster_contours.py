"""Raster line-art segmentation and independent centerline extraction.

Pillow handles grayscale conversion and optional blur. NumPy implements Otsu
thresholding, connected-component filtering and Zhang-Suen thinning. The
skeleton is traced as independent graph paths; crossings and merged junctions
are explicitly flagged for manual topology correction.
"""
from __future__ import annotations

import hashlib
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from dft_studio.visualization.fourier_image import (
    VectorContour,
    polyline_length,
    resample_uniform,
)

ByteArray = NDArray[np.uint8]
FloatArray = NDArray[np.float64]


@dataclass(frozen=True)
class RasterExtractionConfig:
    """Controls grayscale segmentation, cleanup and vector path extraction."""

    threshold: int | None = None
    invert: bool | None = None
    blur_kernel: int = 3
    min_component_area: int = 7
    min_path_length_px: float = 12.0
    simplify_epsilon_px: float = 1.15
    min_samples: int = 48
    max_samples: int = 512


def simplify_rdp(points: FloatArray, epsilon: float, *, closed: bool) -> FloatArray:
    """Ramer-Douglas-Peucker simplification without changing path topology."""
    if not np.isfinite(epsilon) or epsilon < 0:
        raise ValueError("epsilon must be finite and non-negative.")
    source = np.asarray(points, dtype=np.float64)
    if source.ndim != 2 or source.shape[1] != 2 or not np.isfinite(source).all():
        raise ValueError("points must have shape (n, 2) and be finite.")
    keep = np.ones(len(source), dtype=bool)
    if len(source) > 1:
        keep[1:] = np.linalg.norm(np.diff(source, axis=0), axis=1) > 1e-9
    source = source[keep]
    if closed and len(source) > 1 and np.linalg.norm(source[0] - source[-1]) < 1e-9:
        source = source[:-1]
    if epsilon == 0 or len(source) <= 3:
        return source.copy()

    chain = np.vstack((source, source[0])) if closed else source

    def recurse(segment: FloatArray) -> FloatArray:
        if len(segment) <= 2:
            return segment
        start, end = segment[0], segment[-1]
        delta = end - start
        norm = float(np.linalg.norm(delta))
        if norm <= 1e-12:
            distances = np.linalg.norm(segment[1:-1] - start, axis=1)
        else:
            relative = segment[1:-1] - start
            projection = np.clip((relative @ delta) / (norm * norm), 0.0, 1.0)
            closest = start + projection[:, None] * delta
            distances = np.linalg.norm(segment[1:-1] - closest, axis=1)
        if len(distances) == 0:
            return segment[[0, -1]]
        index = int(np.argmax(distances)) + 1
        if distances[index - 1] <= epsilon:
            return segment[[0, -1]]
        left = recurse(segment[: index + 1])
        right = recurse(segment[index:])
        return np.vstack((left[:-1], right))

    if closed:
        pivot = int(np.argmax(np.linalg.norm(source - source[0], axis=1)))
        first = np.vstack((source[: pivot + 1], source[0]))
        second = np.vstack((source[pivot:], source[0]))
        merged = np.vstack((recurse(first)[:-1], recurse(second)[:-1]))
    else:
        merged = recurse(chain)
    keep = np.ones(len(merged), dtype=bool)
    if len(merged) > 1:
        keep[1:] = np.linalg.norm(np.diff(merged, axis=0), axis=1) > 1e-9
    result = merged[keep]
    if closed and len(result) > 1 and np.linalg.norm(result[0] - result[-1]) < 1e-9:
        result = result[:-1]
    return result


def maximum_point_to_polyline_distance(
    source: FloatArray, simplified: FloatArray, *, closed: bool
) -> float:
    """One-sided sampled Hausdorff deviation from source vertices to the path."""
    source = np.asarray(source, dtype=np.float64)
    target = np.asarray(simplified, dtype=np.float64)
    if closed:
        chain = np.vstack((target, target[0]))
    else:
        chain = target
    starts = chain[:-1]
    deltas = chain[1:] - starts
    lengths_sq = np.einsum("ij,ij->i", deltas, deltas)
    maximum = 0.0
    for offset in range(0, len(source), 256):
        chunk = source[offset : offset + 256]
        relative = chunk[:, None, :] - starts[None, :, :]
        numerator = np.einsum("nmi,mi->nm", relative, deltas)
        fractions = np.divide(
            numerator,
            lengths_sq[None, :],
            out=np.zeros_like(numerator),
            where=lengths_sq[None, :] > 1e-18,
        )
        fractions = np.clip(fractions, 0.0, 1.0)
        closest = starts[None, :, :] + fractions[:, :, None] * deltas[None, :, :]
        distances = np.linalg.norm(chunk[:, None, :] - closest, axis=2)
        maximum = max(maximum, float(np.max(np.min(distances, axis=1))))
    return maximum


def zhang_suen_thinning(binary: ByteArray) -> ByteArray:
    """Zhang-Suen skeletonization for a uint8 foreground mask."""
    image = (np.asarray(binary) > 0).astype(np.uint8)
    if image.ndim != 2:
        raise ValueError("binary mask must be two-dimensional.")
    changed = True
    while changed:
        changed = False
        for phase in (0, 1):
            padded = np.pad(image, 1, mode="constant")
            p2 = padded[:-2, 1:-1]
            p3 = padded[:-2, 2:]
            p4 = padded[1:-1, 2:]
            p5 = padded[2:, 2:]
            p6 = padded[2:, 1:-1]
            p7 = padded[2:, :-2]
            p8 = padded[1:-1, :-2]
            p9 = padded[:-2, :-2]
            neighbors = (p2, p3, p4, p5, p6, p7, p8, p9)
            neighbor_count = sum(neighbors)
            transitions = sum(
                ((neighbors[index] == 0) & (neighbors[(index + 1) % 8] == 1)).astype(
                    np.uint8
                )
                for index in range(8)
            )
            if phase == 0:
                condition_a = (p2 * p4 * p6) == 0
                condition_b = (p4 * p6 * p8) == 0
            else:
                condition_a = (p2 * p4 * p8) == 0
                condition_b = (p2 * p6 * p8) == 0
            remove = (
                (image == 1)
                & (neighbor_count >= 2)
                & (neighbor_count <= 6)
                & (transitions == 1)
                & condition_a
                & condition_b
            )
            if np.any(remove):
                image[remove] = 0
                changed = True
    return image.astype(np.uint8)


def _skeleton_adjacency(
    skeleton: ByteArray,
) -> dict[tuple[int, int], list[tuple[int, int]]]:
    pixels = {tuple(map(int, item)) for item in np.argwhere(skeleton > 0)}
    adjacency: dict[tuple[int, int], list[tuple[int, int]]] = {}
    for row, col in pixels:
        neighbors: list[tuple[int, int]] = []
        for row_delta in (-1, 0, 1):
            for col_delta in (-1, 0, 1):
                if row_delta == 0 and col_delta == 0:
                    continue
                neighbor = (row + row_delta, col + col_delta)
                if neighbor not in pixels:
                    continue
                if row_delta != 0 and col_delta != 0 and (
                    (row + row_delta, col) in pixels
                    or (row, col + col_delta) in pixels
                ):
                    continue
                neighbors.append(neighbor)
        adjacency[(row, col)] = neighbors
    return adjacency


def trace_skeleton_paths(
    skeleton: ByteArray, *, min_path_length_px: float = 12.0
) -> list[tuple[FloatArray, bool]]:
    """Trace independent branches and loops; no artificial path connectors."""
    adjacency = _skeleton_adjacency(skeleton)
    visited: set[tuple[tuple[int, int], tuple[int, int]]] = set()

    def edge_key(
        first: tuple[int, int], second: tuple[int, int]
    ) -> tuple[tuple[int, int], tuple[int, int]]:
        return tuple(sorted((first, second)))

    paths: list[tuple[FloatArray, bool]] = []
    nodes = sorted(adjacency)
    junctions = [node for node in nodes if len(adjacency[node]) != 2]

    def trace(
        start: tuple[int, int], neighbor: tuple[int, int]
    ) -> tuple[list[tuple[int, int]], bool]:
        path = [start, neighbor]
        visited.add(edge_key(start, neighbor))
        previous, current = start, neighbor
        closed = False
        while True:
            if current == start:
                closed = True
                break
            if len(adjacency[current]) != 2:
                break
            candidates = [
                item
                for item in adjacency[current]
                if item != previous and edge_key(current, item) not in visited
            ]
            if not candidates:
                break
            following = candidates[0]
            visited.add(edge_key(current, following))
            path.append(following)
            previous, current = current, following
        return path, closed

    for node in junctions:
        for neighbor in adjacency[node]:
            if edge_key(node, neighbor) in visited:
                continue
            path, closed = trace(node, neighbor)
            points = np.asarray([(col, row) for row, col in path], dtype=np.float64)
            if (
                len(points) >= 2
                and polyline_length(points, closed=closed) >= min_path_length_px
            ):
                paths.append((points, closed))

    for node in nodes:
        for neighbor in adjacency[node]:
            if edge_key(node, neighbor) in visited:
                continue
            path, closed = trace(node, neighbor)
            points = np.asarray([(col, row) for row, col in path], dtype=np.float64)
            if (
                len(points) >= 3
                and polyline_length(points, closed=closed) >= min_path_length_px
            ):
                paths.append((points, closed))
    return paths


def _otsu_threshold(grayscale: ByteArray) -> int:
    histogram = np.bincount(grayscale.ravel(), minlength=256).astype(np.float64)
    total = float(grayscale.size)
    weighted_total = float(np.dot(np.arange(256, dtype=np.float64), histogram))
    background_weight = 0.0
    background_sum = 0.0
    best_variance = -1.0
    best_threshold = 127
    for threshold in range(256):
        background_weight += histogram[threshold]
        if background_weight <= 0:
            continue
        foreground_weight = total - background_weight
        if foreground_weight <= 0:
            break
        background_sum += threshold * histogram[threshold]
        background_mean = background_sum / background_weight
        foreground_mean = (weighted_total - background_sum) / foreground_weight
        between_variance = (
            background_weight
            * foreground_weight
            * (background_mean - foreground_mean) ** 2
        )
        if between_variance > best_variance:
            best_variance = between_variance
            best_threshold = threshold
    return best_threshold


def _remove_small_components(
    foreground: ByteArray, min_area: int
) -> tuple[ByteArray, int]:
    height, width = foreground.shape
    visited = np.zeros((height, width), dtype=bool)
    cleaned = np.zeros((height, width), dtype=np.uint8)
    retained = 0
    for row_value, col_value in np.argwhere(foreground > 0):
        row, col = int(row_value), int(col_value)
        if visited[row, col]:
            continue
        queue: deque[tuple[int, int]] = deque([(row, col)])
        visited[row, col] = True
        component: list[tuple[int, int]] = []
        while queue:
            current_row, current_col = queue.popleft()
            component.append((current_row, current_col))
            for row_delta in (-1, 0, 1):
                for col_delta in (-1, 0, 1):
                    if row_delta == 0 and col_delta == 0:
                        continue
                    next_row = current_row + row_delta
                    next_col = current_col + col_delta
                    if (
                        0 <= next_row < height
                        and 0 <= next_col < width
                        and not visited[next_row, next_col]
                        and foreground[next_row, next_col] > 0
                    ):
                        visited[next_row, next_col] = True
                        queue.append((next_row, next_col))
        if len(component) >= min_area:
            rows, columns = zip(*component, strict=True)
            cleaned[np.asarray(rows), np.asarray(columns)] = 1
            retained += 1
    return cleaned, retained


def extract_raster_contours(
    image_path: str | Path,
    *,
    config: RasterExtractionConfig = RasterExtractionConfig(),
) -> tuple[list[VectorContour], dict[str, Any]]:
    """Convert raster line art into separate centerline traces and diagnostics."""
    try:
        from PIL import Image, ImageFilter
    except ImportError as error:  # pragma: no cover
        raise RuntimeError(
            "Raster extraction requires Pillow; install it with the cinema extra."
        ) from error

    if config.blur_kernel < 1 or config.blur_kernel % 2 == 0:
        raise ValueError("blur_kernel must be a positive odd integer.")
    if config.threshold is not None and not 0 <= config.threshold <= 255:
        raise ValueError("threshold must be between 0 and 255.")
    if config.min_component_area < 1 or config.min_samples < 2:
        raise ValueError("component area and minimum sample count must be positive.")
    if config.max_samples < config.min_samples:
        raise ValueError("max_samples must be greater than or equal to min_samples.")

    source_path = Path(image_path)
    try:
        with Image.open(source_path) as image:
            grayscale_image = image.convert("L")
            if config.blur_kernel > 1:
                radius = max(0.5, (config.blur_kernel - 1) / 2.0)
                grayscale_image = grayscale_image.filter(
                    ImageFilter.GaussianBlur(radius)
                )
            grayscale = np.asarray(grayscale_image, dtype=np.uint8)
    except OSError as error:
        raise FileNotFoundError(
            f"Could not read raster reference: {source_path}"
        ) from error

    threshold = (
        _otsu_threshold(grayscale)
        if config.threshold is None
        else config.threshold
    )
    binary = (grayscale > threshold).astype(np.uint8)
    invert = config.invert
    if invert is None:
        border = np.concatenate(
            (binary[0], binary[-1], binary[:, 0], binary[:, -1])
        )
        invert = float(np.mean(border)) > 0.5
    foreground = 1 - binary if invert else binary
    cleaned, retained_components = _remove_small_components(
        foreground, config.min_component_area
    )
    skeleton = zhang_suen_thinning(cleaned)
    traced = trace_skeleton_paths(
        skeleton, min_path_length_px=config.min_path_length_px
    )

    contours: list[VectorContour] = []
    simplification_errors: dict[str, float] = {}
    for index, (points, closed) in enumerate(traced):
        simplified = simplify_rdp(
            points, config.simplify_epsilon_px, closed=closed
        )
        contour_id = f"raster_trace_{index:03d}"
        simplification_errors[contour_id] = maximum_point_to_polyline_distance(
            points, simplified, closed=closed
        )
        length = polyline_length(simplified, closed=closed)
        sample_count = int(
            np.clip(
                round(length / 3.0),
                config.min_samples,
                config.max_samples,
            )
        )
        resampled = resample_uniform(
            simplified, sample_count, closed=closed
        )
        contours.append(
            VectorContour(
                contour_id=contour_id,
                points=resampled,
                closed=closed,
                category="raster-extracted",
                color="#55CDE0",
            )
        )
    if not contours:
        raise ValueError(
            "No usable contours found; adjust threshold and component filters."
        )

    metadata: dict[str, Any] = {
        "source_image": str(source_path),
        "source_sha256": hashlib.sha256(source_path.read_bytes()).hexdigest(),
        "image_width": int(grayscale.shape[1]),
        "image_height": int(grayscale.shape[0]),
        "threshold_method": "otsu" if config.threshold is None else "fixed",
        "threshold": threshold,
        "invert_foreground": bool(invert),
        "retained_components": retained_components,
        "contour_count": len(contours),
        "closed_contours": sum(item.closed for item in contours),
        "open_contours": sum(not item.closed for item in contours),
        "simplify_epsilon_px": config.simplify_epsilon_px,
        "min_component_area": config.min_component_area,
        "centerline_method": "Zhang-Suen thinning + pixel-graph tracing",
        "topology_policy": (
            "separate connected graph branches; no inter-contour connectors"
        ),
        "junction_warning": (
            "crossings and merged skeleton branches may require manual topology correction"
        ),
        "simplification_error_max_by_contour_px": simplification_errors,
        "simplification_error_max_px": max(
            simplification_errors.values(), default=0.0
        ),
        "fourier_error_policy": (
            "computed after extraction and simplification; not conflated with either"
        ),
    }
    return contours, metadata


def write_vector_svg(
    contours: list[VectorContour],
    destination: str | Path,
    view_box: tuple[float, float, float, float],
) -> Path:
    """Export separate source paths without joining open strokes."""
    x0, y0, width, height = view_box
    lines = [
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:g}" '
            f'height="{height:g}" viewBox="{x0:g} {y0:g} {width:g} {height:g}">'
        ),
        "  <title>DFT-STUDIO extracted independent contours</title>",
        '  <g fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">',
    ]
    for contour in contours:
        points = np.asarray(contour.points, dtype=np.float64)
        commands = [f"M {points[0, 0]:.3f} {points[0, 1]:.3f}"]
        commands.extend(
            f"L {x:.3f} {y:.3f}" for x, y in points[1:]
        )
        if contour.closed:
            commands.append("Z")
        path_data = " ".join(commands)
        lines.append(
            f'    <path id="{contour.contour_id}" '
            f'data-category="{contour.category}" stroke="{contour.color}" '
            f'd="{path_data}"/>'
        )
    lines.extend(("  </g>", "</svg>"))
    target = Path(destination)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target
