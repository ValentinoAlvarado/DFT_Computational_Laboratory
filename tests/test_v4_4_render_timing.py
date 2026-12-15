from __future__ import annotations

import csv
from pathlib import Path

import pytest

from dft_studio.production.render_timing_v4_4 import (
    RenderTimingError,
    allocate_frame_counts,
    build_render_timing_manifest,
)

ROOT = Path(__file__).resolve().parents[1]
TIMELINE_CSV = ROOT / "production" / "manifests" / "timeline_v4_4_draft.csv"


def test_v44_render_timing_allocates_exact_45m36s_at_60fps() -> None:
    manifest = build_render_timing_manifest(TIMELINE_CSV)
    assert manifest["target_shot_duration_seconds"] == 2736.0
    assert manifest["target_shot_frames"] == 2736 * 60
    assert len(manifest["shots"]) == 52
    assert sum(item["target_frames"] for item in manifest["shots"]) == 2736 * 60
    assert sum(item["target_duration_seconds"] for item in manifest["shots"]) == pytest.approx(
        2736.0
    )
    assert all(item["target_frames"] > 0 for item in manifest["shots"])


def test_v44_render_timing_preserves_source_order_and_provisional_status() -> None:
    manifest = build_render_timing_manifest(TIMELINE_CSV)
    with TIMELINE_CSV.open(encoding="utf-8-sig") as handle:
        source_rows = list(csv.DictReader(handle))
    assert [item["shot_id"] for item in manifest["shots"]] == [
        row["shot_id"] for row in source_rows
    ]
    assert manifest["recorded_voiceover_measurements_available"] is False
    assert manifest["approval_status"] == "NOT_APPROVED_REQUIRES_RECORDED_AUDIO_AND_EDL"
    assert manifest["timing_basis"] == "PROVISIONAL_NORMALIZED_TEXT_ESTIMATES"


def test_largest_remainder_allocation_is_exact_and_stable() -> None:
    assert allocate_frame_counts([1.0, 1.0, 1.0], 10) == [4, 3, 3]
    assert allocate_frame_counts([1.0, 2.0, 3.0], 60) == [10, 20, 30]


def test_frame_allocator_rejects_non_positive_weights() -> None:
    with pytest.raises(RenderTimingError, match="finite and positive"):
        allocate_frame_counts([1.0, 0.0], 60)


def test_render_timing_rejects_missing_shot_rows(tmp_path: Path) -> None:
    with TIMELINE_CSV.open(encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    output = tmp_path / "short.csv"
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows[:-1])
    with pytest.raises(RenderTimingError, match="Expected 52"):
        build_render_timing_manifest(output)
