"""Deterministic mapping from screenplay shots to media time ranges."""
from __future__ import annotations

from typing import Any


def shot_duration(shot: dict[str, Any]) -> float:
    timing = shot["timing_estimate"]
    return max(
        12.0,
        float(timing["estimated_narration_seconds_at_165_wpm"])
        + float(timing.get("contemplative_pause_seconds", 0.0))
        + float(timing.get("allocated_transition_seconds", 0.0)),
    )


def build_segments(
    catalog: dict[str, Any],
    *,
    timing_mode: str,
    preview_shot_seconds: float = 14.0,
    act: int | None = None,
) -> list[dict[str, Any]]:
    """Build half-open [start, end) shot intervals in the rendered video."""
    if timing_mode not in {"master", "preview"}:
        raise ValueError("timing_mode must be 'master' or 'preview'.")
    shots = catalog.get("shots", [])
    if act is not None:
        shots = [shot for shot in shots if int(shot["act_number"]) == act]
    if not shots:
        raise ValueError(f"No screenplay shots selected for act={act!r}.")

    segments: list[dict[str, Any]] = []
    cursor = 0.0
    for shot in shots:
        duration = preview_shot_seconds if timing_mode == "preview" else shot_duration(shot)
        end = cursor + duration
        segments.append(
            {
                "shot_id": str(shot["shot_id"]),
                "act_number": int(shot["act_number"]),
                "scene_number": int(shot["scene_number"]),
                "start_seconds": round(cursor, 6),
                "end_seconds": round(end, 6),
                "duration_seconds": round(duration, 6),
                "expected_motion": bool(shot.get("qa", {}).get("expected_motion", True)),
                "visual_family": shot.get("visual_family", "unspecified"),
                "title": shot.get("title", ""),
                "source_pdf_page": shot.get("source_pdf_page"),
                "visual_direction": shot.get("visual_direction", ""),
                "camera_direction": shot.get("camera_and_sound_direction", ""),
            }
        )
        cursor = end
    return segments
