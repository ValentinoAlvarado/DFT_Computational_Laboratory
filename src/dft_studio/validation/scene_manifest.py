"""Validate the canonical 49-minute, 41-plane DFT-STUDIO timeline."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

DEFAULT_MANIFEST = (
    Path(__file__).resolve().parents[3]
    / "production"
    / "manifests"
    / "scene_manifest.json"
)


def validate_manifest(manifest: dict[str, Any]) -> None:
    """Validate IDs, memberships, contiguous time ranges and exact duration."""
    errors: list[str] = []
    work = manifest.get("work", {})
    acts = manifest.get("acts", [])
    scenes = manifest.get("scenes", [])
    planes = manifest.get("planes", [])

    if work.get("target_duration_seconds") != 2940:
        errors.append("target duration must be exactly 2940 seconds (49:00).")
    if work.get("target_timecode") != "49:00":
        errors.append("target_timecode must be 49:00.")
    if work.get("final_frame_rate") != 60:
        errors.append("final frame rate must be 60.")
    if work.get("final_resolution") != "1920x1080":
        errors.append("final resolution must be 1920x1080.")
    if len(acts) != 6 or work.get("act_count") != 6:
        errors.append("the manifest must contain exactly six acts.")
    if len(scenes) != 10 or work.get("scene_count") != 10:
        errors.append("the manifest must contain exactly ten scenes.")
    if len(planes) != 41 or work.get("plane_count") != 41:
        errors.append("the manifest must contain exactly 41 planes.")
    if work.get("total_frames") != work.get("target_duration_seconds", 0) * 60:
        errors.append("total_frames must equal duration_seconds × 60 FPS.")

    act_ids = [item.get("id") for item in acts]
    scene_ids = [item.get("id") for item in scenes]
    plane_ids = [item.get("id") for item in planes]
    if len(set(act_ids)) != len(act_ids):
        errors.append("act IDs must be unique.")
    if len(set(scene_ids)) != len(scene_ids):
        errors.append("scene IDs must be unique.")
    if len(set(plane_ids)) != len(plane_ids):
        errors.append("plane IDs must be unique.")

    expected_plane_ids = [f"P{index:02d}" for index in range(1, 42)]
    if plane_ids != expected_plane_ids:
        errors.append("plane IDs must be ordered contiguously from P01 to P41.")

    act_by_id = {item.get("id"): item for item in acts}
    scene_by_id = {item.get("id"): item for item in scenes}
    plane_by_id = {item.get("id"): item for item in planes}

    cursor = 0
    for act in acts:
        act_id = act.get("id")
        if act.get("start_seconds") != cursor:
            errors.append(f"{act_id}: act timeline has a gap or overlap.")
        contained_scenes = [
            scene_by_id[scene_id]
            for scene_id in act.get("scene_ids", [])
            if scene_id in scene_by_id
        ]
        if len(contained_scenes) != len(act.get("scene_ids", [])):
            errors.append(f"{act_id}: references an unknown scene.")
        expected_duration = sum(
            scene.get("duration_seconds", 0) for scene in contained_scenes
        )
        if act.get("duration_seconds") != expected_duration:
            errors.append(f"{act_id}: duration does not equal its scene durations.")
        expected_end = cursor + expected_duration
        if act.get("end_seconds") != expected_end:
            errors.append(f"{act_id}: end_seconds is inconsistent.")
        for scene in contained_scenes:
            if scene.get("act_id") != act_id:
                errors.append(f"{scene.get('id')}: incorrect parent act.")
        cursor = expected_end

    if cursor != 2940:
        errors.append(f"act timeline totals {cursor} seconds, not 2940.")

    cursor = 0
    for scene in scenes:
        scene_id = scene.get("id")
        if scene.get("act_id") not in act_by_id:
            errors.append(f"{scene_id}: references an unknown act.")
        if scene.get("start_seconds") != cursor:
            errors.append(f"{scene_id}: scene timeline has a gap or overlap.")
        contained_planes = [
            plane_by_id[plane_id]
            for plane_id in scene.get("plane_ids", [])
            if plane_id in plane_by_id
        ]
        if len(contained_planes) != len(scene.get("plane_ids", [])):
            errors.append(f"{scene_id}: references an unknown plane.")
        expected_duration = sum(
            plane.get("duration_seconds", 0) for plane in contained_planes
        )
        if scene.get("duration_seconds") != expected_duration:
            errors.append(f"{scene_id}: duration does not equal its plane durations.")
        expected_end = cursor + expected_duration
        if scene.get("end_seconds") != expected_end:
            errors.append(f"{scene_id}: end_seconds is inconsistent.")
        for plane in contained_planes:
            if plane.get("scene_id") != scene_id:
                errors.append(f"{plane.get('id')}: incorrect parent scene.")
        cursor = expected_end

    if cursor != 2940:
        errors.append(f"scene timeline totals {cursor} seconds, not 2940.")

    cursor = 0
    for plane in planes:
        plane_id = plane.get("id")
        duration = plane.get("duration_seconds")
        if not isinstance(duration, int) or isinstance(duration, bool) or duration <= 0:
            errors.append(f"{plane_id}: duration must be a positive integer.")
            continue
        if plane.get("start_seconds") != cursor:
            errors.append(f"{plane_id}: plane timeline has a gap or overlap.")
        if plane.get("end_seconds") != cursor + duration:
            errors.append(f"{plane_id}: end_seconds is inconsistent.")
        if not plane.get("figure_id"):
            errors.append(f"{plane_id}: figure_id is required.")
        if not plane.get("evidence_classes"):
            errors.append(f"{plane_id}: at least one evidence class is required.")
        unknown = set(plane.get("evidence_classes", [])) - {"A", "B", "C"}
        if unknown:
            errors.append(f"{plane_id}: unknown evidence classes {sorted(unknown)}.")
        cursor += duration

    if cursor != 2940:
        errors.append(f"plane timeline totals {cursor} seconds, not 2940.")

    if errors:
        raise ValueError("\n".join(errors))


def load_manifest(path: Path = DEFAULT_MANIFEST) -> dict[str, Any]:
    """Load and validate a JSON production manifest."""
    with path.open("r", encoding="utf-8") as manifest_file:
        manifest = json.load(manifest_file)
    validate_manifest(manifest)
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate the 49:00 / 6-act / 10-scene / 41-plane timeline."
    )
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    args = parser.parse_args()
    manifest = load_manifest(args.manifest)
    work = manifest["work"]
    print(
        "PASS — "
        f"{work['act_count']} acts, {work['scene_count']} scenes, "
        f"{work['plane_count']} planes, {work['target_timecode']}, "
        f"{work['total_frames']} frames @ {work['final_frame_rate']} FPS"
    )


if __name__ == "__main__":
    main()
