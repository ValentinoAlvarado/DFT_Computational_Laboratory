from __future__ import annotations

import numpy as np
import pytest

from dft_studio.visualization.curve_sampling import adaptive_sample_parametric


def test_adaptive_sampler_keeps_a_straight_line_as_one_segment() -> None:
    parameters, values = adaptive_sample_parametric(
        lambda t: complex(2.0 * t, -3.0 * t),
        pixels_per_unit=100.0,
        max_segment_px=1000.0,
    )
    assert parameters.tolist() == [0.0, 1.0]
    assert np.allclose(values, [0.0j, 2.0 - 3.0j])


def test_adaptive_sampler_refines_a_circle_in_screen_space() -> None:
    scale = 180.0
    tolerance = 0.25
    parameters, values = adaptive_sample_parametric(
        lambda t: np.exp(2j * np.pi * t),
        pixels_per_unit=scale,
        tolerance_px=tolerance,
        max_segment_px=7.0,
    )
    assert len(parameters) > 100
    assert parameters[0] == 0.0
    assert parameters[-1] == 1.0
    assert abs(values[0] - values[-1]) < 1e-12

    for left, right, t0, t1 in zip(
        values[:-1], values[1:], parameters[:-1], parameters[1:], strict=True
    ):
        midpoint = 0.5 * (t0 + t1)
        exact = np.exp(2j * np.pi * midpoint)
        chord_midpoint = 0.5 * (left + right)
        assert abs(exact - chord_midpoint) * scale <= tolerance + 1e-9
        assert abs(right - left) * scale <= 7.0 + 1e-9


def test_adaptive_sampler_rejects_non_finite_curve_values() -> None:
    with pytest.raises(ValueError, match="non-finite"):
        adaptive_sample_parametric(lambda _t: complex(float("nan"), 0.0))


def test_adaptive_sampler_rejects_invalid_interval() -> None:
    with pytest.raises(ValueError, match="end"):
        adaptive_sample_parametric(lambda t: complex(t, 0.0), start=1.0, end=0.0)
