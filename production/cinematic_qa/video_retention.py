"""Safe lifecycle management for generated DFT-STUDIO video artifacts.

Deletion is opt-in. The module only deletes:
1) MP4 intermediates inside a known Manim act work directory when its canonical
   act MP4 and render sidecar are checksum-verified; and
2) exact MP4 paths explicitly entered and approved in the retention manifest.

Unknown, untracked, unverified, and reference videos are never deleted.
"""
from __future__ import annotations

import hashlib
import json
import re

from datetime import UTC, datetime
from pathlib import Path
from typing import Any


MANIFEST_NAME = "VIDEO_RETENTION_MANIFEST.json"
REPORT_NAME = "VIDEO_CLEANUP_REPORT.json"
SCHEMA = "dft-studio-video-retention-v1"


class VideoRetentionError(RuntimeError):
    """Raised when a requested video-retention operation is unsafe."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _safe_relative_file(root: Path, value: str) -> Path:
    relative = Path(value)
    if relative.is_absolute() or ".." in relative.parts:
        raise VideoRetentionError(f"Unsafe manifest path: {value}")
    candidate = root / relative
    resolved = candidate.resolve(strict=False)
    try:
        resolved.relative_to(root.resolve())
    except ValueError as exc:
        raise VideoRetentionError(f"Path escapes managed output root: {value}") from exc
    current = candidate
    while current != root and current != current.parent:
        if current.is_symlink():
            raise VideoRetentionError(f"Symlinks are not eligible for deletion: {value}")
        current = current.parent
    return candidate


def _read_manifest(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {"schema": SCHEMA, "entries": []}
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema") != SCHEMA or not isinstance(data.get("entries"), list):
        raise VideoRetentionError(f"Unsupported or malformed retention manifest: {path}")
    return data


def _write_json_atomic(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def register_obsolete_video(
    root: Path,
    video: Path,
    *,
    reason: str,
    approved_for_deletion: bool = False,
    manifest_path: Path | None = None,
) -> dict[str, Any]:
    """Register one exact generated MP4; approval must be an explicit CLI choice."""
    root = root.expanduser().resolve()
    video = video.expanduser()
    if not video.is_absolute():
        video = root / video
    if video.is_symlink():
        raise VideoRetentionError("Symlinks are not eligible for retirement.")
    video = video.resolve(strict=True)
    try:
        relative = video.relative_to(root).as_posix()
    except ValueError as exc:
        raise VideoRetentionError(
            "The video must be inside the managed DFT-STUDIO output root."
        ) from exc
    if video.suffix.lower() != ".mp4" or not video.is_file() or video.is_symlink():
        raise VideoRetentionError("Only an existing, regular MP4 file can be retired.")
    if not reason.strip():
        raise VideoRetentionError("A non-empty retirement reason is required.")

    manifest_path = (manifest_path or root / "qa" / MANIFEST_NAME).expanduser().resolve()
    try:
        manifest_path.relative_to(root)
    except ValueError as exc:
        raise VideoRetentionError(
            "The retention manifest must stay inside the managed output root."
        ) from exc
    data = _read_manifest(manifest_path)
    digest = sha256_file(video)
    entry = {
        "path": relative,
        "sha256": digest,
        "size_bytes": video.stat().st_size,
        "status": "obsolete",
        "reason": reason.strip(),
        "approved_for_deletion": bool(approved_for_deletion),
        "registered_at_utc": datetime.now(UTC).isoformat(),
    }
    entries = [
        item for item in data["entries"]
        if not (item.get("path") == relative and item.get("sha256") == digest)
    ]
    entries.append(entry)
    data["entries"] = entries
    _write_json_atomic(manifest_path, data)
    return entry


def _canonical_for_intermediate(
    root: Path, path: Path
) -> tuple[Path, str | None] | None:
    """Resolve only known Manim act work directories to their final act MP4."""
    try:
        relative = path.relative_to(root / "manim_media")
    except ValueError:
        return None
    folder = relative.parts[0] if relative.parts else ""
    match = re.fullmatch(
        r"act_(0[1-6])(_preview)?(?:_([0-9a-f]{8})_([0-9a-f]{8}))?",
        folder,
    )
    if not match:
        return None
    act_number, preview_suffix, source_fingerprint_prefix, _run_id = match.groups()
    suffix = preview_suffix or ""
    canonical = root / "acts" / f"DFT_STUDIO_V3_ACT_{act_number}{suffix.upper()}_1080p60.mp4"
    return canonical, source_fingerprint_prefix


def cleanup_video_artifacts(
    root: Path,
    *,
    apply: bool = False,
    manifest_path: Path | None = None,
) -> dict[str, Any]:
    """Plan or apply narrowly scoped cleanup; dry-run is the default."""
    root = root.expanduser().resolve()
    if not root.exists() or not root.is_dir():
        raise VideoRetentionError(f"Managed output root does not exist: {root}")
    manifest_path = (manifest_path or root / "qa" / MANIFEST_NAME).expanduser().resolve()
    try:
        manifest_path.relative_to(root)
    except ValueError as exc:
        raise VideoRetentionError(
            "The retention manifest must stay inside the managed output root."
        ) from exc
    manifest = _read_manifest(manifest_path)
    candidates: list[dict[str, Any]] = []
    blocked: list[dict[str, Any]] = []
    deleted: list[str] = []
    handled: set[tuple[str, str]] = set()

    media_root = root / "manim_media"
    if media_root.is_dir():
        for intermediate in sorted(media_root.rglob("*.mp4")):
            if intermediate.is_symlink():
                blocked.append({"path": str(intermediate), "reason": "symlink"})
                continue
            resolved = _canonical_for_intermediate(root, intermediate)
            if resolved is None:
                blocked.append({
                    "path": str(intermediate),
                    "reason": "not a fingerprinted managed Manim work directory; preserved",
                })
                continue
            canonical, source_fingerprint_prefix = resolved
            if not canonical.is_file():
                blocked.append({
                    "path": str(intermediate),
                    "reason": "no canonical act render found; preserved",
                })
                continue
            sidecar = canonical.with_suffix(".render.json")
            if not sidecar.is_file():
                blocked.append({
                    "path": str(intermediate),
                    "reason": "canonical render manifest missing; preserved",
                })
                continue
            try:
                render_data = json.loads(sidecar.read_text(encoding="utf-8"))
                canonical_hash = sha256_file(canonical)
                if render_data.get("video_sha256") != canonical_hash:
                    raise ValueError("canonical checksum does not match its render manifest")
                if source_fingerprint_prefix is not None:
                    recorded_fingerprint = str(render_data.get("source_fingerprint", ""))
                    if not recorded_fingerprint.startswith(source_fingerprint_prefix):
                        raise ValueError(
                            "canonical render source fingerprint does not match this work directory"
                        )
                intermediate_hash = sha256_file(intermediate)
            except (OSError, ValueError, json.JSONDecodeError) as exc:
                blocked.append({"path": str(intermediate), "reason": str(exc)})
                continue
            key = (intermediate.relative_to(root).as_posix(), intermediate_hash)
            handled.add(key)
            candidates.append({
                "path": key[0],
                "sha256": intermediate_hash,
                "reason": (
                    "MP4 intermediate inside a recognized current or legacy "
                    "Manim act work directory; the canonical act MP4 and its "
                    "SHA-256 sidecar are verified"
                ),
                "source": "verified_manim_intermediate",
                "approved": True,
            })

    for entry in manifest["entries"]:
        if entry.get("status") != "obsolete":
            continue
        if not entry.get("approved_for_deletion", False):
            blocked.append({
                "path": entry.get("path"),
                "reason": "explicit retirement approval is missing; preserved",
            })
            continue
        try:
            target = _safe_relative_file(root, str(entry["path"]))
            expected_hash = str(entry["sha256"])
            if not re.fullmatch(r"[0-9a-f]{64}", expected_hash):
                raise VideoRetentionError("Manifest entry has no valid SHA-256 digest.")
            if not target.exists():
                blocked.append({"path": entry["path"], "reason": "already missing"})
                continue
            if not target.is_file() or target.suffix.lower() != ".mp4":
                raise VideoRetentionError("Manifest target is not a regular MP4.")
            actual_hash = sha256_file(target)
            if actual_hash != expected_hash:
                blocked.append({
                    "path": entry["path"],
                    "reason": "SHA-256 mismatch; file changed after retirement approval",
                })
                continue
            key = (str(entry["path"]), actual_hash)
            if key in handled:
                continue
            candidates.append({
                "path": str(entry["path"]),
                "sha256": actual_hash,
                "reason": entry.get("reason", "explicitly retired generated video"),
                "source": "approved_retirement_manifest",
                "approved": True,
            })
        except (KeyError, OSError, VideoRetentionError) as exc:
            blocked.append({"path": entry.get("path"), "reason": str(exc)})

    for candidate in candidates:
        candidate["action"] = "DELETE" if apply else "WOULD_DELETE"
        if not apply:
            continue
        target = _safe_relative_file(root, candidate["path"])
        if not target.is_file() or sha256_file(target) != candidate["sha256"]:
            candidate["action"] = "SKIPPED_CHANGED_DURING_CLEANUP"
            continue
        target.unlink()
        candidate["action"] = "DELETED"
        deleted.append(candidate["path"])
        for entry in manifest["entries"]:
            if (
                entry.get("path") == candidate["path"]
                and entry.get("sha256") == candidate["sha256"]
            ):
                entry["status"] = "deleted"
                entry["deleted_at_utc"] = datetime.now(UTC).isoformat()

    if apply:
        _write_json_atomic(manifest_path, manifest)
    report = {
        "schema": "dft-studio-video-cleanup-report-v1",
        "mode": "APPLY" if apply else "DRY_RUN",
        "managed_root": str(root),
        "candidates": candidates,
        "blocked_or_preserved": blocked,
        "deleted_count": len(deleted),
        "deleted_paths": deleted,
        "policy": (
            "Only Manim intermediates in recognized act work directories with verified canonical "
            "renders, plus individually approved manifest "
            "entries are eligible. Canonical act renders, picture masters, score workprints, "
            "reference videos, and unknown MP4 files are preserved."
        ),
    }
    report_path = root / "qa" / REPORT_NAME
    _write_json_atomic(report_path, report)
    report["report_path"] = str(report_path)
    return report
