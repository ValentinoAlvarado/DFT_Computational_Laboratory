import numpy as np

from dft_studio.cinema.audio_signature import FrequencySignature
from dft_studio.cinema.camera import CameraKeyframe, KeyframedCameraRig
from dft_studio.cinema.interfaces import AudioMotif, CameraRig, ComplexFieldModel
from dft_studio.cinema.transitions import LaplaceToZTransition


class IdentityComplexField:
    def evaluate(self, z: np.ndarray, time_seconds: float) -> np.ndarray:
        return z.astype(np.complex128)


def test_concrete_services_satisfy_runtime_protocols() -> None:
    camera = KeyframedCameraRig(
        (
            CameraKeyframe(0.0, (0, 0, 1), (0, 0, 0)),
            CameraKeyframe(1.0, (1, 0, 1), (0, 0, 0)),
        )
    )
    audio = FrequencySignature()
    model = IdentityComplexField()

    assert isinstance(camera, CameraRig)
    assert isinstance(audio, AudioMotif)
    assert isinstance(model, ComplexFieldModel)


def test_transition_clamps_progress_to_valid_interval() -> None:
    import numpy as np

    transition = LaplaceToZTransition(
        sampling_period_seconds=0.1,
        duration_seconds=2.0,
        s_domain=np.array([-1 + 0j, 0 + 1j, 1 + 0j]),
    )

    assert transition.sample(-2.0)["progress"] == 0.0
    assert transition.sample(4.0)["progress"] == 1.0
