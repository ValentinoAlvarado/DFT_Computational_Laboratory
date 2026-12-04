from __future__ import annotations

import numpy as np

from dft_studio.visualization.fourier_drawing import (
    ContourPath,
    contour_error_metrics,
    fit_fourier_contour,
    resample_polyline,
)
from dft_studio.visualization.reference_portrait import build_reference_portrait


def test_closed_circle_is_reconstructed_by_its_fourier_series() -> None:
    t = np.linspace(0.0, 2.0 * np.pi, 500, endpoint=False)
    points = np.column_stack([1.3 * np.cos(t), 1.3 * np.sin(t)])
    model = fit_fourier_contour(ContourPath("circle", points, True), sample_count=256)
    test_t = np.linspace(0.0, 1.0, 512, endpoint=False)
    expected = 1.3 * np.exp(2j * np.pi * test_t)
    reconstructed = model.evaluate(test_t, order=1)
    assert np.sqrt(np.mean(np.abs(expected - reconstructed) ** 2)) < 0.02


def test_open_curve_keeps_distinct_endpoints_without_a_closing_chord() -> None:
    t = np.linspace(0.0, np.pi, 120)
    points = np.column_stack([np.linspace(-1.0, 2.0, 120), np.sin(t)])
    model = fit_fourier_contour(ContourPath("open-nose", points, False), sample_count=256)
    assert abs(model.evaluate(0.0) - model.start) < 1e-10
    assert abs(model.evaluate(1.0) - model.end) < 1e-8
    assert abs(model.start - model.end) > 1.0
    assert not model.closed


def test_arc_length_resampling_does_not_duplicate_closed_endpoint() -> None:
    angle = np.linspace(0.0, 2.0 * np.pi, 512, endpoint=False)
    points = np.column_stack([2.0 * np.cos(angle), 2.0 * np.sin(angle)])
    samples = resample_polyline(points, count=128, closed=True)
    assert abs(samples[0] - samples[-1]) > 0.01
    distances = np.abs(np.roll(samples, -1) - samples)
    assert np.max(distances) / np.min(distances) < 1.02


def test_portrait_contains_independent_open_and_closed_strokes() -> None:
    paths = build_reference_portrait()
    assert len(paths) >= 12
    assert any(path.closed for path in paths)
    assert any(not path.closed for path in paths)
    assert len({path.path_id for path in paths}) == len(paths)


def test_error_report_exposes_fourier_and_resampling_metrics() -> None:
    path = build_reference_portrait()[0]
    model = fit_fourier_contour(path, sample_count=256)
    metrics = contour_error_metrics(path, model, order=20, validation_count=512)
    assert metrics["rmse"] >= 0.0
    assert metrics["max_error"] >= metrics["rmse"]
    assert metrics["resampling_sensitivity_rmse"] >= 0.0
