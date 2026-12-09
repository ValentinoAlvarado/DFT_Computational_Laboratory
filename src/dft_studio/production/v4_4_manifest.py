from __future__ import annotations

import json
import re
from pathlib import Path

MANIFEST_PATH = Path(__file__).resolve().parents[3] / "production" / "manifests" / "scene_manifest_v4_4.json"
_TIME = re.compile(r"^(\d{2}):(\d{2})$")


def timecode_seconds(value: str) -> int:
    match = _TIME.fullmatch(value)
    if not match:
        raise ValueError(f"Invalid MM:SS timecode: {value!r}")
    minutes, seconds = map(int, match.groups())
    if seconds >= 60:
        raise ValueError(f"Invalid seconds component: {value!r}")
    return minutes * 60 + seconds


def validate_manifest(data: dict) -> list[str]:
    errors: list[str] = []
    work, policy = data.get("work", {}), data.get("validation_policy", {})
    acts, scenes, shots = data.get("acts", []), data.get("scenes", []), data.get("shots", [])
    counts = {"act_count": len(acts), "scene_count": len(scenes), "shot_count": len(shots)}
    for key, found in counts.items():
        if work.get(key) != found:
            errors.append(f"work.{key}: declared {work.get(key)}, found {found}")
    for key, found in (("required_acts", len(acts)), ("required_scenes", len(scenes)), ("required_shots", len(shots))):
        if policy.get(key) != found:
            errors.append(f"validation_policy.{key}: expected {found}, found {policy.get(key)}")

    for label, values in (
        ("act", [x.get("id") for x in acts]),
        ("scene", [x.get("id") for x in scenes]),
        ("shot", [x.get("id") for x in shots]),
    ):
        if len(values) != len(set(values)):
            errors.append(f"duplicate {label} IDs")

    act_map = {x.get("id"): x for x in acts}
    scene_map = {x.get("id"): x for x in scenes}
    shot_map = {x.get("id"): x for x in shots}
    nested_ids: list[str] = []
    for scene in scenes:
        scene_id, act_id = scene.get("id"), scene.get("act_id")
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
    if sorted(nested_ids) != sorted(shot_map):
        errors.append("nested scene shots do not match flat shot index")

    for act in acts:
        for scene_id in act.get("scene_ids", []):
            scene = scene_map.get(scene_id)
            if scene is None or scene.get("act_id") != act.get("id"):
                errors.append(f"{act.get('id')}: invalid scene association {scene_id}")

    rates = work.get("duration_by_speech_rate", {})
    words = work.get("dense_narration_words")
    fixed_visual = work.get("demonstrations_seconds", 0) + work.get("transitions_seconds", 0)
    for label, row in rates.items():
        match = re.fullmatch(r"(\d+)_wpm", label)
        if not match or not isinstance(words, int):
            errors.append(f"invalid rate key or narration word count: {label}")
            continue
        speech = round(words * 60 / int(match.group(1)))
        total = speech + fixed_visual
        if row.get("speech_seconds") != speech:
            errors.append(f"{label}: speech seconds should be {speech}")
        if row.get("total_seconds") != total:
            errors.append(f"{label}: total seconds should be {total}")
        try:
            if timecode_seconds(row.get("timecode", "")) != total:
                errors.append(f"{label}: timecode does not match total seconds")
        except ValueError as exc:
            errors.append(str(exc))

    standard = rates.get("140_wpm", {})
    if standard.get("total_seconds") != work.get("target_duration_seconds"):
        errors.append("target_duration_seconds does not match 140 wpm total")
    if standard.get("timecode") != work.get("target_timecode"):
        errors.append("target_timecode does not match 140 wpm timecode")
    return errors


def load_manifest(path: Path = MANIFEST_PATH) -> dict:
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
        f"V4.4 manifest OK: {len(data['acts'])} acts, {len(data['scenes'])} scenes, "
        f"{len(data['shots'])} shots; {data['work']['target_timecode']} @ 140 wpm."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
