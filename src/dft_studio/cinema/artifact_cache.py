"""Content-addressed persistent cache for expensive numerical artifacts."""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
import threading
import zipfile
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True, slots=True)
class CacheStats:
    hits: int
    misses: int
    writes: int


class ArrayArtifactCache:
    """Persist deterministic NumPy outputs without pickle or unsafe object arrays.

    Cache identity includes the namespace, canonical parameters and hashes of all
    source arrays. NPZ entries are atomically replaced, so interrupted renders do
    not leave partially written numerical artifacts.
    """

    def __init__(self, root: str | Path, compressed: bool = False) -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.compressed = compressed
        self._lock = threading.RLock()
        self._hits = 0
        self._misses = 0
        self._writes = 0

    @property
    def stats(self) -> CacheStats:
        with self._lock:
            return CacheStats(self._hits, self._misses, self._writes)

    @staticmethod
    def _array_digest(value: NDArray[np.generic]) -> str:
        array = np.ascontiguousarray(value)
        if array.dtype.hasobject:
            raise TypeError("Object arrays are not supported by the artifact cache.")
        digest = hashlib.sha256()
        digest.update(str(array.dtype).encode("utf-8"))
        digest.update(json.dumps(array.shape).encode("ascii"))
        digest.update(memoryview(array).cast("B"))
        return digest.hexdigest()

    def key_for(
        self,
        namespace: str,
        parameters: Mapping[str, object],
        sources: Mapping[str, NDArray[np.generic]] | None = None,
    ) -> str:
        if not namespace or any(part in namespace for part in ("..", "/", "\\")):
            raise ValueError("namespace must be a non-empty path-safe token.")
        payload = {
            "namespace": namespace,
            "parameters": parameters,
            "sources": {
                name: self._array_digest(np.asarray(array))
                for name, array in sorted((sources or {}).items())
            },
        }
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def get_or_compute(
        self,
        namespace: str,
        parameters: Mapping[str, object],
        compute: Callable[[], Mapping[str, NDArray[np.generic]]],
        sources: Mapping[str, NDArray[np.generic]] | None = None,
    ) -> dict[str, NDArray[np.generic]]:
        key = self.key_for(namespace, parameters, sources)
        folder = self.root / namespace
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{key}.npz"
        with self._lock:
            cached = self._load(path)
            if cached is not None:
                self._hits += 1
                return cached
            self._misses += 1
            result = dict(compute())
            if not result:
                raise ValueError("Cached computations must return at least one array.")
            if any(array.dtype.hasobject for array in map(np.asarray, result.values())):
                raise TypeError("Object arrays cannot be persisted in the artifact cache.")
            self._save_atomic(path, result, key)
            self._writes += 1
            return {name: np.asarray(value).copy() for name, value in result.items()}

    def _load(self, path: Path) -> dict[str, NDArray[np.generic]] | None:
        if not path.is_file():
            return None
        try:
            with np.load(path, allow_pickle=False) as archive:
                metadata = json.loads(str(archive["__metadata__"].item()))
                if metadata.get("schema") != 1:
                    return None
                return {
                    name: np.asarray(archive[name]).copy()
                    for name in metadata["arrays"]
                }
        except (OSError, ValueError, KeyError, json.JSONDecodeError, EOFError, zipfile.BadZipFile):
            return None

    def _save_atomic(
        self,
        path: Path,
        arrays: Mapping[str, NDArray[np.generic]],
        key: str,
    ) -> None:
        metadata = json.dumps(
            {"schema": 1, "key": key, "arrays": sorted(arrays)},
            sort_keys=True,
            separators=(",", ":"),
        )
        payload = {name: np.asarray(value) for name, value in arrays.items()}
        if "__metadata__" in payload:
            raise ValueError("'__metadata__' is a reserved cache key.")
        payload["__metadata__"] = np.asarray(metadata)
        handle, temporary_name = tempfile.mkstemp(prefix=f".{path.stem}.", suffix=".tmp", dir=path.parent)
        os.close(handle)
        temporary = Path(temporary_name)
        try:
            with temporary.open("wb") as stream:
                if self.compressed:
                    np.savez_compressed(stream, **payload)
                else:
                    np.savez(stream, **payload)
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)
