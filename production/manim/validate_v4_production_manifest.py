"""Validate the V4 52-shot screenplay transcription and production metadata."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "production" / "manifests" / "dft_studio_v4_52shot.json"
EXPECTED_ACT_COUNTS = {1: 9, 2: 7, 3: 9, 4: 8, 5: 16, 6: 3}
EXPECTED_WORDS = 5915
EXPECTED_VOICE_SECONDS = {130: 2730, 140: 2535, 145: 2448, 150: 2366}
EXPECTED_TOTAL_SECONDS = {130: 3090, 140: 2895, 145: 2808, 150: 2726}
EXPECTED_NAUTILUS_IDS = ["M7.1", "M7.2", "M7.3", "M7.4"]


def validate_manifest() -> dict:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    plans = data["plans"]
    ids = [plan["shot_id"] for plan in plans]
    if len(plans) != 52 or len(set(ids)) != 52:
        raise ValueError(f"Expected 52 unique shot IDs; found {len(ids)}.")
    if data["structure"]["acts"] != 6 or data["structure"]["scenes"] != 12:
        raise ValueError("V4 must contain six acts and twelve scenes.")
    if data["structure"]["plans_declared"] != 52:
        raise ValueError("Preserve the V4 declared plan count.")
    act_counts = Counter(plan["act_number"] for plan in plans)
    act_counts = dict(sorted(act_counts.items()))
    if act_counts != EXPECTED_ACT_COUNTS:
        raise ValueError(f"Act membership mismatch: {act_counts}")

    scene_pairs = {(plan["act_number"], plan["scene_number"]) for plan in plans}
    if len(scene_pairs) != 12:
        raise ValueError(f"Expected 12 act/scene pairs; found {len(scene_pairs)}.")
    for plan in plans:
        required = (
            "shot_id",
            "shot_title",
            "source_traceability",
            "visual_direction",
            "equations_and_reported_data",
            "narration",
            "production_status",
        )
        missing = [key for key in required if not str(plan.get(key, "")).strip()]
        if missing:
            raise ValueError(f"{plan['shot_id']} has empty required fields: {missing}")
        measured_words = len(plan["narration"].split())
        if measured_words != plan["narration_words_whitespace_count"]:
            raise ValueError(
                f"{plan['shot_id']} word count mismatch: "
                f"{measured_words} != {plan['narration_words_whitespace_count']}."
            )
        if "PROVISIONAL_FROM_V4_PDF" not in plan["production_status"]:
            raise ValueError(f"{plan['shot_id']} must remain provisional pending production.")

    words = sum(plan["narration_words_whitespace_count"] for plan in plans)
    audit = data["narration_audit"]
    if words != EXPECTED_WORDS:
        raise ValueError(f"Expected {EXPECTED_WORDS} narration words; found {words}.")
    if audit["declared_pdf_word_count"] != words:
        raise ValueError("V4 declared narration count differs from extracted plan narration.")
    if audit["extracted_whitespace_word_count"] != words:
        raise ValueError("V4 manifest whitespace count does not match plan narration.")

    for wpm, expected in EXPECTED_VOICE_SECONDS.items():
        if audit[f"voice_only_seconds_at_{wpm}_wpm"] != expected:
            raise ValueError(f"Unexpected voice-only duration at {wpm} wpm.")
        total_seconds = (
            expected
            + audit["non_narrated_demo_seconds_declared"]
            + audit["transition_seconds_declared"]
        )
        if total_seconds != EXPECTED_TOTAL_SECONDS[wpm]:
            raise ValueError(f"Unexpected total runtime at {wpm} wpm.")

    nautilus = [plan for plan in plans if plan["shot_id"].startswith("M7.")]
    nautilus_ids = [plan["shot_id"] for plan in nautilus]
    if nautilus_ids != EXPECTED_NAUTILUS_IDS:
        raise ValueError(f"Expected four Nautilus illustration plans; found {nautilus_ids}.")
    if any(plan["act_number"] != 4 or plan["scene_number"] != 7 for plan in nautilus):
        raise ValueError("Nautilus plans must remain within Act IV, Scene 7.")
    if data["structure"]["nautilus_plan_count"] != 4:
        raise ValueError("The V4 Nautilus count must remain four plans.")

    unlocked_fields = (
        "demo_duration_s",
        "transition_duration_s",
        "timecode_in",
        "timecode_out",
    )
    populated_timing = [
        plan["shot_id"]
        for plan in plans
        if any(str(plan.get(key, "")).strip() for key in unlocked_fields)
    ]
    if populated_timing:
        raise ValueError(
            "Shot-level demonstrations, transitions and timecodes must not be invented: "
            f"{populated_timing}"
        )
    if audit["timecodes_locked"] is not False:
        raise ValueError("V4 timecodes must remain explicitly unlocked.")
    if not data["global_review_flags"]:
        raise ValueError("Scientific and editorial review flags must remain visible.")
    if data["status"] != (
        "PROVISIONAL_SOURCE_TRANSCRIPTION_PENDING_SCIENTIFIC_REVIEW_AND_RENDER_INTEGRATION"
    ):
        raise ValueError("Do not promote the V4 manifest to approved production status.")

    return {
        "status": "PASS",
        "plans": len(plans),
        "acts": act_counts,
        "scenes": len(scene_pairs),
        "narration_words": words,
        "voice_only_seconds": EXPECTED_VOICE_SECONDS,
        "total_seconds_including_declared_six_minutes": EXPECTED_TOTAL_SECONDS,
        "nautilus_role": "illustrative_epicycle_example_only",
        "nautilus_plan_ids": nautilus_ids,
        "timecodes_locked": False,
        "rendered": False,
        "scientific_approval": "PENDING",
    }


def main() -> None:
    print(json.dumps(validate_manifest(), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
