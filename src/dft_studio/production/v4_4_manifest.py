from __future__ import annotations

import json
import re
from pathlib import Path

MANIFEST_PATH = (
    Path(__file__).resolve().parents[3] / "production" / "manifests" / "scene_manifest_v4_4.json"
)
_TIME = re.compile(r"^(\d{2}):(\d{2})$")


def timecode_seconds(value: str) -> int:
    """Convert a strict MM:SS timecode to integer seconds."""
    match = _TIME.fullmatch(value)
    if match is None:
        raise ValueError(f"Invalid MM:SS timecode: {value!r}")
    minutes, seconds = map(int, match.groups())
    if seconds >= 60:
        raise ValueError(f"Invalid seconds component: {value!r}")
    return minutes * 60 + seconds


def validate_manifest(data: dict) -> list[str]:
    """Return structural, association and global-runtime validation errors."""
    errors: list[str] = []
    work = data.get("work", {})
    policy = data.get("validation_policy", {})
    acts = data.get("acts", [])
    scenes = data.get("scenes", [])
    shots = data.get("shots", [])

    counts = {
        "act_count": len(acts),
        "scene_count": len(scenes),
        "shot_count": len(shots),
    }
    for key, actual in counts.items():
        if work.get(key) != actual:
            errors.append(f"work.{key}: declared {work.get(key)}, found {actual}")

    required_counts = (
        ("required_acts", len(acts)),
        ("required_scenes", len(scenes)),
        ("required_shots", len(shots)),
    )
    for key, actual in required_counts:
        if policy.get(key) != actual:
            errors.append(f"validation_policy.{key}: expected {actual}, found {policy.get(key)}")

    identifiers = (
        ("act", [item.get("id") for item in acts]),
        ("scene", [item.get("id") for item in scenes]),
        ("shot", [item.get("id") for item in shots]),
    )
    for label, values in identifiers:
        if len(values) != len(set(values)):
            errors.append(f"duplicate {label} IDs")

    act_map = {item.get("id"): item for item in acts}
    scene_map = {item.get("id"): item for item in scenes}
    shot_map = {item.get("id"): item for item in shots}
    nested_ids: list[str] = []

    for scene in scenes:
        scene_id = scene.get("id")
        act_id = scene.get("act_id")
        if act_id not in act_map:
            errors.append(f"{scene_id}: unknown act {act_id!r}")
        elif scene_id not in act_map[act_id].get("scene_ids", []):
            errors.append(f"{scene_id}: not listed under {act_id}")

        for item in scene.get("shots", []):
            shot_id = item.get("id")
            nested_ids.append(shot_id)
            flat = shot_map.get(shot_id)
            if flat is None:
                errors.append(f"{scene_id}: {shot_id} absent from flat shot index")
            elif flat.get("scene_id") != scene_id or flat.get("act_id") != act_id:
                errors.append(f"{shot_id}: scene/act association mismatch")
            elif flat.get("title") != item.get("title"):
                errors.append(f"{shot_id}: title mismatch between indexes")
            else:
                for field in (
                    "implementation_status",
                    "prototype_class",
                    "render_status",
                    "visual_review_status",
                    "manim_class",
                ):
                    if flat.get(field) != item.get(field):
                        errors.append(f"{shot_id}: {field} mismatch between indexes")

    if sorted(nested_ids) != sorted(shot_map):
        errors.append("nested scene shots do not match flat shot index")

    implemented_statuses = {"prototype_implemented"}
    implemented = [
        shot for shot in shots if shot.get("implementation_status") in implemented_statuses
    ]
    unimplemented = [
        shot for shot in shots if shot.get("implementation_status") == "not_implemented"
    ]
    if len(implemented) + len(unimplemented) != len(shots):
        errors.append("unknown or missing shot implementation status")
    manim_classes = [
        shot.get("manim_class")
        for shot in shots
        if shot.get("implementation_status") == "prototype_implemented"
    ]
    if any(not isinstance(name, str) or not name for name in manim_classes):
        errors.append("implemented shots require a non-empty manim_class")
    if len(manim_classes) != len(set(manim_classes)):
        errors.append("Manim class names must be unique across shots")
    if work.get("manim_class_count") != len(manim_classes):
        errors.append("manim_class_count does not match shot mappings")
    if work.get("implemented_prototype_count") != len(implemented):
        errors.append("implemented_prototype_count does not match shot statuses")
    if work.get("not_implemented_count") != len(unimplemented):
        errors.append("not_implemented_count does not match shot statuses")
    if work.get("rendered_count") != sum(shot.get("render_status") == "rendered" for shot in shots):
        errors.append("rendered_count does not match shot render statuses")

    for shot in shots:
        status = shot.get("implementation_status")
        render_status = shot.get("render_status")
        review_status = shot.get("visual_review_status")
        if status == "prototype_implemented":
            if shot.get("prototype_class") not in {
                "S1_computational_demonstration",
                "S1_qualitative",
            }:
                errors.append(f"{shot.get('id')}: invalid prototype class")
            if render_status not in {"not_rendered", "rendered"}:
                errors.append(f"{shot.get('id')}: invalid render status")
            if review_status not in {"pending", "approved", "rejected"}:
                errors.append(f"{shot.get('id')}: invalid visual review status")
        elif status == "not_implemented":
            if shot.get("prototype_class") is not None:
                errors.append(f"{shot.get('id')}: unimplemented shot has prototype class")
            if render_status != "not_applicable":
                errors.append(f"{shot.get('id')}: unimplemented shot has render status")
            if review_status != "not_started":
                errors.append(f"{shot.get('id')}: unimplemented shot has review status")

    for act in acts:
        for scene_id in act.get("scene_ids", []):
            scene = scene_map.get(scene_id)
            if scene is None or scene.get("act_id") != act.get("id"):
                errors.append(f"{act.get('id')}: invalid scene association {scene_id}")

    rates = work.get("duration_by_speech_rate", {})
    words = work.get("dense_narration_words")
    visual_seconds = work.get("demonstrations_seconds", 0) + work.get("transitions_seconds", 0)
    if not isinstance(words, int) or words < 0:
        errors.append("dense_narration_words must be a non-negative integer")
        return errors

    for label, row in rates.items():
        match = re.fullmatch(r"(\d+)_wpm", label)
        if match is None:
            errors.append(f"invalid speech-rate key: {label}")
            continue

        wpm = int(match.group(1))
        if wpm <= 0:
            errors.append(f"speech rate must be positive: {label}")
            continue

        speech_seconds = round(words * 60 / wpm)
        total_seconds = speech_seconds + visual_seconds
        if row.get("speech_seconds") != speech_seconds:
            errors.append(f"{label}: speech seconds should be {speech_seconds}")
        if row.get("total_seconds") != total_seconds:
            errors.append(f"{label}: total seconds should be {total_seconds}")
        try:
            actual_timecode = timecode_seconds(row.get("timecode", ""))
        except ValueError as exc:
            errors.append(f"{label}: {exc}")
        else:
            if actual_timecode != total_seconds:
                errors.append(f"{label}: timecode does not match total seconds")

    standard = rates.get("140_wpm", {})
    if standard.get("total_seconds") != work.get("target_duration_seconds"):
        errors.append("target_duration_seconds does not match 140 wpm total")
    if standard.get("timecode") != work.get("target_timecode"):
        errors.append("target_timecode does not match 140 wpm timecode")
    return errors


def load_manifest(path: Path = MANIFEST_PATH) -> dict:
    """Load the canonical V4.4 JSON manifest."""
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    data = load_manifest()
    errors = validate_manifest(data)
    if errors:
        print("V4.4 manifest validation FAILED:")
        for error in errors:
            print(f"- {error}")
        return 1

    print(
        f"V4.4 manifest OK: {len(data['acts'])} acts, "
        f"{len(data['scenes'])} scenes, {len(data['shots'])} shots; "
        f"{data['work']['target_timecode']} @ 140 wpm."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
