"""Validate the V4 52-shot screenplay transcription and production metadata."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "production" / "manifests" / "dft_studio_v4_52shot.json"
EXPECTED_ACT_COUNTS = {1: 9, 2: 7, 3: 9, 4: 8, 5: 16, 6: 3}
EXPECTED_WORDS = 6222
EXPECTED_VOICE_SECONDS = {130: 2872, 140: 2667, 145: 2575, 150: 2489}
EXPECTED_TOTAL_SECONDS = {130: 3232, 140: 3027, 145: 2935, 150: 2849}
EXPECTED_NAUTILUS_IDS = ["M7.1", "M7.2", "M7.3", "M7.4"]


def validate_manifest() -> dict:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if data.get("source_pdf") != "DFT-STUDIO_Guion_Definitivo_v4_3.pdf":
        raise ValueError("The production manifest must point to the V4.3 source PDF.")
    if data.get("source_pdf_sha256") != (
        "5c5309756ed7163ab9dddb68f54a6fbfe872df9b660226ad00c9e992dc7e3f93"
    ):
        raise ValueError("V4.3 source PDF checksum mismatch.")
    if data.get("source_pdf_pages") != 23:
        raise ValueError("V4.3 source PDF page count mismatch.")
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
        if "PROVISIONAL_FROM_V4_3_PDF" not in plan["production_status"]:
            raise ValueError(f"{plan['shot_id']} must remain provisional pending production.")

    by_id = {plan["shot_id"]: plan for plan in plans}
    m11 = by_id["M1.1"]
    m14 = by_id["M1.4"]
    if "x|_{[0,T₀]} ∈ L²([0,T₀])" not in m11["equations_and_reported_data"]:
        raise ValueError("M1.1 must state finite energy over one period.")
    if "T₀ Σ |c_n|²" not in m11["equations_and_reported_data"]:
        raise ValueError("M1.1 Parseval normalization must include T₀.")
    if (
        "E_R" not in m11["equations_and_reported_data"]
        or "P_R" not in m11["equations_and_reported_data"]
    ):
        raise ValueError("M1.1 must separate period energy and mean power.")
    if (
        "|Δ|/2" not in m14["equations_and_reported_data"]
        or "0.08949 |Δ|" not in m14["equations_and_reported_data"]
    ):
        raise ValueError("M1.4 must distinguish the essential-supremum bound from Gibbs excess.")
    if "[LAGUNA DEL CORPUS]" not in m14["epistemic_categories"]:
        raise ValueError("M1.4 must retain its corpus-gap label.")

    implemented_ids = {
        "M1.1",
        "M1.2",
        "M1.3",
        "M1.4",
        "M2.1",
        "M2.2",
        "M2.3",
        "M2.4",
        "M2.5",
        "M5.1",
        "M5.2",
        "M5.3",
        "M6.1",
        "M6.2",
        "M6.3",
        "M6.4",
        "M6.5",
        "M6.6",
        "M8.3",
        "M8.4",
        "M9.1",
        "M9.2",
        "M9.3",
        "M9.4",
        "M9.5",
        "M9.6",
        "M10.1",
        "M10.2",
        "M10.3",
        "M10.4",
        "M10.5",
        "M10.6",
        "M11.1",
        "M11.2",
        "M11.3",
        "M11.4",
        "M12.1",
        "M12.2",
        "M12.3",
    }
    for plan in plans:
        is_implemented = plan["shot_id"] in implemented_ids
        implemented_marker = "MANIM_SOURCE_IMPLEMENTED" in plan["production_status"]
        if is_implemented != implemented_marker:
            raise ValueError(f"Incorrect Manim implementation status for {plan['shot_id']}.")
        if is_implemented and plan.get("render_class") != "MANIM_2D_ANALYTICAL":
            raise ValueError(f"Missing analytical 2D render class for {plan['shot_id']}.")

    words = sum(plan["narration_words_whitespace_count"] for plan in plans)
    audit = data["narration_audit"]
    if words != EXPECTED_WORDS:
        raise ValueError(f"Expected {EXPECTED_WORDS} narration words; found {words}.")
    if audit["declared_pdf_word_count"] != words:
        raise ValueError("V4.3 declared narration count differs from extracted plan narration.")
    if audit["extracted_whitespace_word_count"] != words:
        raise ValueError("V4.3 manifest whitespace count does not match plan narration.")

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
        "PROVISIONAL_V4_3_SOURCE_TRANSCRIPTION_PENDING_SCIENTIFIC_REVIEW_AND_RENDER_INTEGRATION"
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
