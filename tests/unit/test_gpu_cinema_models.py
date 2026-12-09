from __future__ import annotations

import numpy as np
import pytest

from dft_studio.cinema.camera import CameraKeyframe, KeyframedCameraRig
from dft_studio.cinema.complex_color import ComplexFieldColorMapper, ComplexFieldScale
from dft_studio.cinema.field_geometry import (
    DivergingFieldPalette,
    DivergingFieldScale,
    PerspectiveProjection,
)
from dft_studio.cinema.transitions import LaplaceToZMap
from dft_studio.experiments.spectral_leakage import run_spectral_leakage_experiment


def test_complex_field_color_mapper_preserves_invalid_mask_and_shape() -> None:
    field = np.array(
        [[1.0 + 1.0j, 0.0 + 0.0j], [10.0 + 0.0j, complex(np.nan, 0.0)]],
        dtype=np.complex128,
    )
    mapper = ComplexFieldColorMapper(ComplexFieldScale(-2.0, 2.0))
    result = mapper.map(field)

    assert result.rgb.shape == (2, 2, 3)
    assert result.rgb.dtype == np.uint8
    assert result.valid_mask.tolist() == [[True, True], [True, False]]
    assert np.all(result.rgb[1, 1] == 0)
    assert np.isfinite(result.normalized_magnitude).all()


def test_diverging_palette_maps_calibration_anchors() -> None:
    scale = DivergingFieldScale()
    values = np.array([scale.minimum, 0.0, scale.maximum], dtype=np.float64)
    rgba = DivergingFieldPalette(scale).map(values)

    assert rgba.shape == (3, 4)
    np.testing.assert_array_equal(rgba[0, :3], scale.negative)
    np.testing.assert_array_equal(rgba[1, :3], scale.neutral)
    np.testing.assert_array_equal(rgba[2, :3], scale.positive)
    assert np.all(rgba[:, 3] == 255)


def test_perspective_projection_returns_camera_space_depth_and_pixels() -> None:
    axis = np.linspace(-0.5, 0.5, 9)
    xx, yy = np.meshgrid(axis, axis, indexing="xy")
    points = np.stack((xx, yy, np.zeros_like(xx)), axis=-1)
    camera = {"position": (0.0, -5.0, 2.0), "target": (0.0, 0.0, 0.0)}

    projected = PerspectiveProjection((640.0, 360.0)).project(points, camera)

    assert projected.pixels.shape == (9, 9, 2)
    assert projected.depth.shape == (9, 9)
    assert projected.visible.all()
    assert np.isfinite(projected.pixels).all()
    assert np.isfinite(projected.depth).all()


def test_camera_keyframe_rig_uses_smooth_midpoint_interpolation() -> None:
    rig = KeyframedCameraRig(
        (
            CameraKeyframe(0.0, (0.0, -5.0, 2.0), (0.0, 0.0, 0.0)),
            CameraKeyframe(2.0, (2.0, -5.0, 2.0), (1.0, 0.0, 0.0)),
        )
    )
    state = rig.sample(1.0)

    np.testing.assert_allclose(state["position"], (1.0, -5.0, 2.0))
    np.testing.assert_allclose(state["target"], (0.5, 0.0, 0.0))
    assert state["field_of_view_degrees"] == pytest.approx(35.0)


def test_laplace_to_z_map_preserves_stability_region_correspondence() -> None:
    points = np.array([-1.0 + 0.0j, 0.0 + 2.0j, 1.0 + 0.0j])
    mapping = LaplaceToZMap(0.1)
    mapped = mapping.evaluate(points)

    assert abs(mapped[0]) < 1.0
    assert abs(mapped[1]) == pytest.approx(1.0)
    assert abs(mapped[2]) > 1.0
    assert mapping.classify_real_part(points).tolist() == [
        "inside_unit_circle",
        "unit_circle",
        "outside_unit_circle",
    ]


def test_spectral_leakage_experiment_uses_expected_fft_grids() -> None:
    result = run_spectral_leakage_experiment(
        sample_rate_hz=1024.0,
        sample_count=128,
        bin_index=10.25,
        zero_padding_factor=8,
    )

    assert result.signal.shape == (128,)
    assert result.boxcar_frequency_hz.shape == (65,)
    assert result.hann_frequency_hz.shape == (65,)
    assert result.padded_frequency_hz.shape == (513,)
    assert result.padded_magnitude.shape == (513,)
    assert np.isfinite(result.padded_magnitude).all()
    assert result.zero_padded_bin_spacing_hz == pytest.approx(1.0)
