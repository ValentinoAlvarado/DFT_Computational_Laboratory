from __future__ import annotations

import json
from pathlib import Path

import pytest

from production.cinematic_qa.video_retention import (
    VideoRetentionError,
    cleanup_video_artifacts,
    register_obsolete_video,
    sha256_file,
)


def _make_canonical_pair(root: Path) -> tuple[Path, Path]:
    canonical = root / "acts" / "DFT_STUDIO_V3_ACT_01_PREVIEW_1080p60.mp4"
    intermediate = (
        root
        / "manim_media"
        / "act_01_preview_12345678_aaaaaaaa"
        / "videos"
        / "1080p60"
        / "ActI.mp4"
    )
    canonical.parent.mkdir(parents=True)
    intermediate.parent.mkdir(parents=True)
    canonical.write_bytes(b"validated preview bitstream")
    intermediate.write_bytes(canonical.read_bytes())
    canonical.with_suffix(".render.json").write_text(
        json.dumps({
            "video_sha256": sha256_file(canonical),
            "source_fingerprint": "12345678" + "0" * 56,
        }),
        encoding="utf-8",
    )
    return canonical, intermediate


def test_cleanup_dry_run_then_deletes_only_verified_intermediate_copy(tmp_path: Path) -> None:
    canonical, intermediate = _make_canonical_pair(tmp_path)
    unrelated = tmp_path / "old_reference.mp4"
    unrelated.write_bytes(b"user reference")
    report = cleanup_video_artifacts(tmp_path)
    assert report["mode"] == "DRY_RUN"
    assert report["deleted_count"] == 0
    assert report["candidates"][0]["action"] == "WOULD_DELETE"
    assert intermediate.is_file()

    applied = cleanup_video_artifacts(tmp_path, apply=True)
    assert applied["deleted_paths"] == [
        intermediate.relative_to(tmp_path).as_posix()
    ]
    assert not intermediate.exists()
    assert canonical.is_file()
    assert unrelated.is_file()


def test_legacy_managed_act_directory_is_cleaned_after_canonical_validation(tmp_path: Path) -> None:
    canonical = tmp_path / "acts" / "DFT_STUDIO_V3_ACT_01_PREVIEW_1080p60.mp4"
    legacy_intermediate = (
        tmp_path / "manim_media" / "act_01_preview" / "videos" / "1080p60" / "ActI.mp4"
    )
    canonical.parent.mkdir(parents=True)
    legacy_intermediate.parent.mkdir(parents=True)
    canonical.write_bytes(b"validated legacy canonical")
    legacy_intermediate.write_bytes(b"old Manim intermediate")
    canonical.with_suffix(".render.json").write_text(
        json.dumps({"video_sha256": sha256_file(canonical)}),
        encoding="utf-8",
    )
    result = cleanup_video_artifacts(tmp_path, apply=True)
    assert result["deleted_count"] == 1
    assert not legacy_intermediate.exists()
    assert canonical.is_file()


def test_intermediate_with_no_verified_canonical_copy_is_preserved(tmp_path: Path) -> None:
    folder = tmp_path / "manim_media" / "act_02_12345678_aaaaaaaa"
    folder.mkdir(parents=True)
    orphan = folder / "ActII.mp4"
    orphan.write_bytes(b"orphan work product")
    report = cleanup_video_artifacts(tmp_path, apply=True)
    assert report["deleted_count"] == 0
    assert orphan.is_file()
    assert any("no canonical" in item["reason"] for item in report["blocked_or_preserved"])


def test_explicit_retirement_requires_approval_and_exact_hash(tmp_path: Path) -> None:
    target = tmp_path / "acts" / "legacy_preview.mp4"
    target.parent.mkdir(parents=True)
    target.write_bytes(b"obsolete generated render")
    pending = register_obsolete_video(
        tmp_path, target, reason="Superseded by corrected Act I render"
    )
    assert pending["approved_for_deletion"] is False
    blocked = cleanup_video_artifacts(tmp_path, apply=True)
    assert target.is_file()
    assert any("approval is missing" in item["reason"] for item in blocked["blocked_or_preserved"])

    approved = register_obsolete_video(
        tmp_path,
        target,
        reason="Superseded by corrected Act I render",
        approved_for_deletion=True,
    )
    assert approved["approved_for_deletion"] is True
    applied = cleanup_video_artifacts(tmp_path, apply=True)
    assert applied["deleted_paths"] == ["acts/legacy_preview.mp4"]
    assert not target.exists()


def test_retirement_hash_mismatch_never_deletes_modified_video(tmp_path: Path) -> None:
    target = tmp_path / "acts" / "legacy_preview.mp4"
    target.parent.mkdir(parents=True)
    target.write_bytes(b"old video")
    register_obsolete_video(
        tmp_path,
        target,
        reason="obsolete",
        approved_for_deletion=True,
    )
    target.write_bytes(b"new video at the same path")
    report = cleanup_video_artifacts(tmp_path, apply=True)
    assert target.is_file()
    assert any("SHA-256 mismatch" in item["reason"] for item in report["blocked_or_preserved"])


def test_retire_video_rejects_paths_outside_managed_root(tmp_path: Path) -> None:
    outside = tmp_path.parent / "outside.mp4"
    outside.write_bytes(b"not managed")
    with pytest.raises(VideoRetentionError):
        register_obsolete_video(tmp_path, outside, reason="must not escape root")
    outside.unlink()


def test_manifest_path_traversal_is_not_deleted(tmp_path: Path) -> None:
    manifest = tmp_path / "qa" / "VIDEO_RETENTION_MANIFEST.json"
    manifest.parent.mkdir(parents=True)
    manifest.write_text(
        json.dumps({
            "schema": "dft-studio-video-retention-v1",
            "entries": [{
                "path": "../outside.mp4",
                "sha256": "0" * 64,
                "status": "obsolete",
                "approved_for_deletion": True
            }]
        }),
        encoding="utf-8",
    )
    outside = tmp_path.parent / "outside.mp4"
    outside.write_bytes(b"do not delete")
    report = cleanup_video_artifacts(tmp_path, apply=True)
    assert outside.is_file()
    assert report["deleted_count"] == 0
    outside.unlink()
