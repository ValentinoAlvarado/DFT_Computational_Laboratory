from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
from typing import Any

FPS = 60
TARGET_SHOT_SECONDS = 2736.0
EXPECTED_SHOT_COUNT = 52


class RenderTimingError(ValueError):
    """Raised when provisional narration timing cannot be allocated safely."""


def allocate_frame_counts(weights: list[float], total_frames: int) -> list[int]:
    """Allocate an exact frame budget proportionally using largest remainders."""
    if not weights or total_frames < len(weights):
        raise RenderTimingError(
            "The frame budget must provide at least one frame per shot."
        )
    if any(not math.isfinite(value) or value <= 0 for value in weights):
        raise RenderTimingError("Every shot timing weight must be finite and positive.")

    total_weight = sum(weights)
    exact = [value / total_weight * total_frames for value in weights]
    allocated = [math.floor(value) for value in exact]
    remaining = total_frames - sum(allocated)
    order = sorted(
        range(len(weights)),
        key=lambda index: (exact[index] - allocated[index], -index),
        reverse=True,
    )
    for index in order[:remaining]:
        allocated[index] += 1

    if sum(allocated) != total_frames or any(value <= 0 for value in allocated):
        raise RenderTimingError("Frame allocation failed to conserve the exact runtime.")
    return allocated


def build_render_timing_manifest(
    timeline_csv: Path,
    *,
    target_shot_seconds: float = TARGET_SHOT_SECONDS,
    fps: int = FPS,
) -> dict[str, Any]:
    """Convert unrecorded narration estimates to an exact, explicitly provisional frame budget."""
    if not math.isfinite(target_shot_seconds) or target_shot_seconds <= 0:
        raise RenderTimingError("target_shot_seconds must be finite and positive.")
    if fps <= 0:
        raise RenderTimingError("fps must be positive.")

    with timeline_csv.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != EXPECTED_SHOT_COUNT:
        raise RenderTimingError(
            f"Expected {EXPECTED_SHOT_COUNT} timeline shots; found {len(rows)}."
        )

    shot_ids = [row.get("shot_id", "").strip() for row in rows]
    if (
        any(not shot_id for shot_id in shot_ids)
        or len(set(shot_ids)) != EXPECTED_SHOT_COUNT
    ):
        raise RenderTimingError("Shot IDs must be non-empty and unique.")

    weights: list[float] = []
    for row in rows:
        try:
            duration = float(row["narration_duration_estimate_s"])
        except (KeyError, TypeError, ValueError) as exc:
            raise RenderTimingError(
                f"Invalid narration estimate for {row.get('shot_id', '<unknown>')}."
            ) from exc
        if not math.isfinite(duration) or duration <= 0:
            raise RenderTimingError(
                f"Invalid narration estimate for {row.get('shot_id', '<unknown>')}."
            )
        weights.append(duration)

    target_frames_float = target_shot_seconds * fps
    target_frames = round(target_frames_float)
    if not math.isclose(target_frames_float, target_frames, abs_tol=1e-8):
        raise RenderTimingError(
            "The total shot runtime must align to the output frame rate."
        )

    frame_counts = allocate_frame_counts(weights, target_frames)
    source_total = sum(weights)
    normalization_factor = target_shot_seconds / source_total
    shots = []
    for row, source_duration, frame_count in zip(
        rows, weights, frame_counts, strict=True
    ):
        shots.append(
            {
                "shot_id": row["shot_id"].strip(),
                "scene_id": row.get("scene_id", "").strip(),
                "manim_class": row.get("manim_class", "").strip(),
                "source_narration_estimate_seconds": round(source_duration, 6),
                "target_frames": frame_count,
                "target_duration_seconds": frame_count / fps,
            }
        )

    return {
        "schema_version": "1.0.0-provisional",
        "fps": fps,
        "target_shot_duration_seconds": target_shot_seconds,
        "target_shot_frames": target_frames,
        "source_timeline_csv": timeline_csv.as_posix(),
        "source_narration_estimate_total_seconds": round(source_total, 6),
        "normalization_factor": round(normalization_factor, 12),
        "timing_basis": "PROVISIONAL_NORMALIZED_TEXT_ESTIMATES",
        "recorded_voiceover_measurements_available": False,
        "approval_status": "NOT_APPROVED_REQUIRES_RECORDED_AUDIO_AND_EDL",
        "allocation_method": "largest_remainder_exact_frame_allocation",
        "shots": shots,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build the provisional, frame-exact V4.4 shot timing manifest."
    )
    parser.add_argument(
        "--timeline-csv",
        type=Path,
        default=Path("production/manifests/timeline_v4_4_draft.csv"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("outputs/v4_4_full_production/shot_timing_manifest.json"),
    )
    args = parser.parse_args()
    manifest = build_render_timing_manifest(args.timeline_csv)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        json.dumps(
            {
                "shots": len(manifest["shots"]),
                "shot_seconds": manifest["target_shot_duration_seconds"],
                "shot_frames": manifest["target_shot_frames"],
                "source_estimate_seconds": manifest[
                    "source_narration_estimate_total_seconds"
                ],
                "normalization_factor": manifest["normalization_factor"],
                "status": manifest["approval_status"],
                "output": str(args.output.resolve()),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
