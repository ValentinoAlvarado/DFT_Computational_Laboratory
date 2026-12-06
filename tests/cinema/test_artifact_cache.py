import numpy as np
import pytest

from dft_studio.cinema.artifact_cache import ArrayArtifactCache


def test_array_cache_computes_once_and_reuses_persisted_result(tmp_path) -> None:
    cache = ArrayArtifactCache(tmp_path)
    calls = 0

    def compute():
        nonlocal calls
        calls += 1
        return {"spectrum": np.arange(10, dtype=np.float64)}

    first = cache.get_or_compute("fourier", {"n": 10}, compute)
    second = cache.get_or_compute("fourier", {"n": 10}, compute)
    assert calls == 1
    assert np.array_equal(first["spectrum"], second["spectrum"])
    assert cache.stats.hits == 1
    assert cache.stats.misses == 1


def test_cache_key_changes_when_source_array_changes(tmp_path) -> None:
    cache = ArrayArtifactCache(tmp_path)
    first = cache.key_for("mask", {"threshold": 8}, {"source": np.zeros((4, 4), dtype=np.uint8)})
    second = cache.key_for("mask", {"threshold": 8}, {"source": np.ones((4, 4), dtype=np.uint8)})
    third = cache.key_for("mask", {"threshold": 9}, {"source": np.zeros((4, 4), dtype=np.uint8)})
    assert first != second
    assert first != third


def test_cache_rejects_object_arrays(tmp_path) -> None:
    cache = ArrayArtifactCache(tmp_path)
    with pytest.raises(TypeError, match="Object arrays"):
        cache.key_for("invalid", {}, {"payload": np.array([object()], dtype=object)})


def test_corrupt_cache_is_recomputed(tmp_path) -> None:
    cache = ArrayArtifactCache(tmp_path)
    params = {"method": "dft", "n": 8}
    key = cache.key_for("coefficients", params)
    path = tmp_path / "coefficients" / f"{key}.npz"
    path.parent.mkdir(parents=True)
    path.write_bytes(b"not an npz file")
    result = cache.get_or_compute("coefficients", params, lambda: {"c": np.ones(8)})
    assert np.array_equal(result["c"], np.ones(8))
    assert path.stat().st_size > 20
