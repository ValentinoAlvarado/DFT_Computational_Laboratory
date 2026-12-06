import numpy as np

from dft_studio.cinema.audio_signature import FrequencySignature


def test_audio_motif_is_stereo_and_reproducible() -> None:
    motif = FrequencySignature()
    audio = motif.render(2.0, 0.25, 48_000)

    assert audio.shape == (12_000, 2)
    assert audio.dtype == np.float32
    assert np.max(np.abs(audio)) <= 1.0
    assert np.array_equal(audio, motif.render(2.0, 0.25, 48_000))


def test_adjacent_absolute_time_renders_join_without_phase_reset() -> None:
    motif = FrequencySignature()
    left = motif.render(0.0, 0.1, 48_000)
    right = motif.render(0.1, 0.1, 48_000)
    combined = motif.render(0.0, 0.2, 48_000)

    assert np.allclose(np.vstack((left, right)), combined, atol=1e-6)
