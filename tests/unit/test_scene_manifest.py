from __future__ import annotations

from copy import deepcopy

import pytest

from dft_studio.validation.scene_manifest import load_manifest, validate_manifest


def test_canonical_manifest_has_exact_49_minute_timeline():
    manifest = load_manifest()

    assert manifest["work"]["target_duration_seconds"] == 2940
    assert manifest["work"]["total_frames"] == 176400
    assert len(manifest["acts"]) == 6
    assert len(manifest["scenes"]) == 10
    assert len(manifest["planes"]) == 41


def test_validator_rejects_a_plane_duration_mismatch():
    manifest = load_manifest()
    invalid = deepcopy(manifest)
    invalid["planes"][0]["duration_seconds"] += 1

    with pytest.raises(ValueError, match="duration|timeline"):
        validate_manifest(invalid)


def test_validator_rejects_missing_or_reordered_plane_ids():
    manifest = load_manifest()
    invalid = deepcopy(manifest)
    invalid["planes"][1]["id"] = "P41"

    with pytest.raises(ValueError, match="unique|ordered contiguously"):
        validate_manifest(invalid)
