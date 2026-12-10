from __future__ import annotations

import numpy as np
import pytest

from dft_studio.production.procedural_audio_v4_4 import (
    SCENE_IDS,
    pcm24_bytes,
    synthesize_ambience_chunk,
    synthesize_music_chunk,
)


TEST_DURATIONS = {scene_id: 258.0 for scene_id in SCENE_IDS}


def test_music_chunk_is_finite_stereo_and_chunk_boundary_independent() -> None:
    whole = synthesize_music_chunk(
        0,
        12_000,
        TEST_DURATIONS,
        sample_rate_hz=8_000,
    )
    first = synthesize_music_chunk(
        0,
        5_000,
        TEST_DURATIONS,
        sample_rate_hz=8_000,
    )
    second = synthesize_music_chunk(
        5_000,
        7_000,
        TEST_DURATIONS,
        sample_rate_hz=8_000,
    )

    assert whole.shape == (12_000, 2)
    assert np.all(np.isfinite(whole))
    np.testing.assert_allclose(
        np.concatenate((first, second), axis=0),
        whole,
        rtol=1e-12,
        atol=1e-12,
    )


def test_ambience_chunk_uses_absolute_programme_time() -> None:
    whole = synthesize_ambience_chunk(0, 12_000, sample_rate_hz=8_000)
    first = synthesize_ambience_chunk(0, 5_000, sample_rate_hz=8_000)
    second = synthesize_ambience_chunk(5_000, 7_000, sample_rate_hz=8_000)

    assert whole.shape == (12_000, 2)
    assert np.max(np.abs(whole)) < 0.1
    np.testing.assert_allclose(
        np.concatenate((first, second), axis=0),
        whole,
        rtol=1e-12,
        atol=1e-12,
    )


def test_pcm24_encoder_writes_three_bytes_per_stereo_sample() -> None:
    samples = np.array(
        [[-1.0, 0.0], [0.5, 0.999], [0.25, -0.25]],
        dtype=np.float64,
    )
    encoded = pcm24_bytes(samples)
    assert len(encoded) == samples.shape[0] * 2 * 3


def test_music_generator_rejects_scene_duration_budget_mismatch() -> None:
    invalid = dict(TEST_DURATIONS)
    invalid["SC12"] = 257.0
    with pytest.raises(ValueError, match="3096 seconds"):
        synthesize_music_chunk(0, 16, invalid, sample_rate_hz=8_000)
