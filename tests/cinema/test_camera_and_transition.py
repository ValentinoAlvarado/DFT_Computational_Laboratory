import numpy as np

from dft_studio.cinema.camera import CameraKeyframe, KeyframedCameraRig
from dft_studio.cinema.transitions import LaplaceToZMap, LaplaceToZTransition


def test_camera_samples_endpoints_and_smooth_midpoint() -> None:
    rig = KeyframedCameraRig(
        (
            CameraKeyframe(0.0, (0, 0, 5), (0, 0, 0), 40),
            CameraKeyframe(2.0, (4, 0, 5), (1, 0, 0), 30),
        )
    )

    start = rig.sample(0.0)
    middle = rig.sample(1.0)
    end = rig.sample(2.0)

    assert start["position"] == (0.0, 0.0, 5.0)
    assert middle["position"] == (2.0, 0.0, 5.0)
    assert middle["target"] == (0.5, 0.0, 0.0)
    assert end["field_of_view_degrees"] == 30.0


def test_laplace_to_z_mapping_preserves_stability_regions() -> None:
    mapping = LaplaceToZMap(sampling_period_seconds=0.1)
    s = np.array([-1 + 0j, 0 + 2j, 1 + 0j], dtype=np.complex128)

    z = mapping.evaluate(s)
    regions = mapping.classify_real_part(s)

    assert abs(z[0]) < 1.0
    assert np.isclose(abs(z[1]), 1.0)
    assert abs(z[2]) > 1.0
    assert regions.tolist() == [
        "inside_unit_circle",
        "unit_circle",
        "outside_unit_circle",
    ]


def test_laplace_to_z_transition_exposes_continuous_domain_samples() -> None:
    s = np.array([-1 + 0j, 0 + 1j, 1 + 0j], dtype=np.complex128)
    transition = LaplaceToZTransition(0.02, 3.0, s)

    sample = transition.sample(0.4)

    assert sample["progress"] == 0.4
    assert sample["source_domain"] == "s = sigma + i omega"
    assert sample["target_domain"] == "z = exp(s T_s)"
    assert len(sample["z_values"]) == 3
