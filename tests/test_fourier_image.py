from __future__ import annotations

import numpy as np
import pytest

from dft_studio.visualization.fourier_image import (
    VectorContour,
    build_fourier_trace,
    calculate_fourier_coefficients,
    evaluate_fourier,
    load_svg_contours,
    periodic_extension,
    resample_uniform,
)
from dft_studio.visualization.raster_contours import (
    RasterExtractionConfig,
    extract_raster_contours,
    trace_skeleton_paths,
    zhang_suen_thinning,
)


def test_fft_recovers_a_single_complex_harmonic() -> None:
    t = np.arange(128) / 128
    samples = 0.7 - 0.2j + 1.25 * np.exp(2j * np.pi * 7 * t)
    coefficients = calculate_fourier_coefficients(samples, 12)

    assert np.isclose(coefficients[0], 0.7 - 0.2j, atol=1e-12)
    assert np.isclose(coefficients[7], 1.25 + 0j, atol=1e-12)
    assert abs(coefficients[-7]) < 1e-12


def test_open_stroke_reflection_does_not_create_a_closing_chord() -> None:
    points = np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [1.0, 2.0]])
    periodic = periodic_extension(points, closed=False)
    coefficients = calculate_fourier_coefficients(periodic, 3)

    assert np.allclose(evaluate_fourier(coefficients, 0.0), 0.0j, atol=1e-12)
    assert np.allclose(evaluate_fourier(coefficients, 0.5), 1.0 + 2.0j, atol=1e-12)
    assert len(periodic) == 6


def test_uniform_resampling_preserves_open_endpoints_and_closed_topology() -> None:
    path = np.array([[0, 0], [1, 0], [1, 2]], dtype=float)
    open_samples = resample_uniform(path, 21, closed=False)

    assert np.allclose(open_samples[0], path[0])
    assert np.allclose(open_samples[-1], path[-1])

    square = np.array([[0, 0], [2, 0], [2, 2], [0, 2]], dtype=float)
    closed_samples = resample_uniform(square, 32, closed=True)

    assert len(closed_samples) == 32
    assert not np.allclose(closed_samples[0], closed_samples[-1])


def test_svg_loader_preserves_23_independent_paths() -> None:
    from pathlib import Path

    asset = Path(__file__).parents[1] / "assets" / "illustrations" / "portrait_line_art.svg"
    contours, view_box = load_svg_contours(asset)

    assert view_box == (0.0, 0.0, 720.0, 760.0)
    assert len(contours) == 23
    assert sum(item.closed for item in contours) == 8
    assert sum(not item.closed for item in contours) == 15


def test_fourier_trace_uses_shared_viewbox_normalization() -> None:
    points = np.array([[0.0, 0.0], [100.0, 0.0], [100.0, 100.0], [0.0, 100.0]])
    source = VectorContour("square", points, True)
    trace = build_fourier_trace(
        source,
        view_box=(0.0, 0.0, 100.0, 100.0),
        target_extent=8.0,
        sample_count=128,
        max_harmonic=20,
    )

    assert np.max(np.abs(trace.points.real)) <= 4.0 + 1e-9
    assert np.max(np.abs(trace.points.imag)) <= 4.0 + 1e-9
    assert len(trace.source_points) == 4


def test_fourier_trace_reports_independent_contour_and_harmonic_error() -> None:
    t = np.linspace(0.0, 2 * np.pi, 256, endpoint=False)
    points = np.column_stack((np.cos(t), np.sin(t)))
    source = VectorContour("circle", points, True)
    trace = build_fourier_trace(
        source,
        sample_count=128,
        max_harmonic=20,
    )

    assert trace.closed
    assert trace.periodic_sample_count == 128
    assert np.isclose(evaluate_fourier(trace.coefficients, 0.0), 1.0 + 0j, atol=1e-10)
    assert trace.resampling_error_max < 0.001


def test_fourier_coefficients_are_finite_for_each_trace() -> None:
    points = np.array([[0.0, 0.0], [0.2, 0.8], [1.0, 0.0]])
    trace = build_fourier_trace(
        VectorContour("open", points, False),
        sample_count=64,
        max_harmonic=12,
    )

    assert not trace.closed
    assert trace.draw_end == 0.5
    assert all(
        np.isfinite(value.real) and np.isfinite(value.imag) for value in trace.coefficients.values()
    )


def test_skeletonizer_and_graph_tracer_preserve_an_open_stroke() -> None:
    mask = np.zeros((80, 100), dtype=np.uint8)
    mask[20:61, 50] = 1
    skeleton = zhang_suen_thinning(mask)
    paths = trace_skeleton_paths(skeleton, min_path_length_px=10)

    assert len(paths) == 1
    points, closed = paths[0]
    assert not closed
    assert len(points) >= 30


def test_raster_extraction_keeps_independent_open_and_closed_contours(tmp_path) -> None:
    pytest.importorskip("PIL")
    from PIL import Image, ImageDraw

    image = Image.new("L", (220, 180), 255)
    drawing = ImageDraw.Draw(image)
    drawing.ellipse((31, 36, 99, 140), outline=0, width=5)
    drawing.line((130, 45, 185, 125), fill=0, width=5)
    image_path = tmp_path / "line_art.png"
    image.save(image_path)

    contours, metadata = extract_raster_contours(
        image_path,
        config=RasterExtractionConfig(
            min_component_area=3,
            min_path_length_px=10,
            simplify_epsilon_px=0.5,
        ),
    )

    assert len(contours) >= 2
    assert metadata["contour_count"] == len(contours)
    assert metadata["closed_contours"] >= 1
    assert metadata["open_contours"] >= 1
    assert "junction_warning" in metadata
