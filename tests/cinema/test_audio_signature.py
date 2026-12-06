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

def test_sinusoidal_frequency_modulation_is_absolute_time_continuous() -> None:
    from dft_studio.cinema.audio_signature import HarmonicPartial

    motif = FrequencySignature(
        fundamental_hz=41.0,
        modulation_depth_hz=3.2,
        modulation_rate_hz=1.0/18.0,
        partials=(HarmonicPartial(1, 1.0), HarmonicPartial(2, 0.3, 0.2)),
    )
    first = motif.render(0.0, 0.5, 48_000)
    second = motif.render(0.5, 0.5, 48_000)
    combined = motif.render(0.0, 1.0, 48_000)

    assert np.allclose(np.vstack((first, second)), combined, atol=1e-6)


def test_frequency_modulation_that_can_cross_zero_is_rejected() -> None:
    import pytest

    from dft_studio.cinema.audio_signature import FrequencySignature

    motif = FrequencySignature(
        fundamental_hz=10.0,
        modulation_depth_hz=12.0,
        modulation_rate_hz=1.0,
    )

    with pytest.raises(ValueError, match="strictly positive"):
        motif.render(0.0, 1.0, 48_000)
