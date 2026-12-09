"""Validate the reconciled 49-plan DFT-STUDIO v2 production manifest."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "production" / "manifests" / "dft_studio_v2_49shot.json"
EXPECTED_ACT_COUNTS = {1: 9, 2: 10, 3: 10, 4: 4, 5: 13, 6: 3}
EXPECTED_FIELDS = {
    "concept",
    "equations_hypotheses_units",
    "derivation_phenomenon",
    "data_parameters",
    "limitations_gaps",
    "visual_direction",
    "sonification",
    "narration",
}


def validate_manifest() -> dict:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    plans = data["plans"]
    ids = [plan["id"] for plan in plans]
    if len(plans) != 49 or len(set(ids)) != 49:
        raise ValueError(f"Expected 49 unique plans; found {len(ids)}.")
    if data["structure"]["act_count"] != 6 or data["structure"]["scene_count"] != 12:
        raise ValueError("Expected six acts and twelve scenes.")
    if data["structure"]["plan_count_declared_in_report_header"] != 45:
        raise ValueError("Preserve the source report's declared 45-plan count.")
    if data["structure"]["plan_count_enumerated_in_report_body"] != 49:
        raise ValueError("The report body must enumerate 49 plans.")
    counts = {act: sum(plan["act_number"] == act for plan in plans) for act in range(1, 7)}
    if counts != EXPECTED_ACT_COUNTS:
        raise ValueError(f"Act membership mismatch: {counts}")
    narrative_policy = data["narrative_policy"]
    act_three = data["act_framing"]["3"]
    if "not protagonist" not in act_three["narrative_role"]:
        raise ValueError("Act III must remain a supporting epicycle case study.")
    if "not pre-approved" not in act_three["editorial_rule"]:
        raise ValueError("Do not pre-approve Nautilus plan count or duration.")
    if "not the protagonist" not in narrative_policy["nautilus_role"]:
        raise ValueError("The Nautilus must remain an illustrative case, not the film protagonist.")
    nautilus_plans = [plan for plan in plans if plan["id"].startswith("7.")]
    if len(nautilus_plans) != 10 or any(
        plan.get("narrative_role") != "illustrative_case_study" for plan in nautilus_plans
    ):
        raise ValueError(
            "All ten Act III plans must be framed as an illustrative epicycle case study."
        )
    for plan in plans:
        if plan["scene_number"] not in range(1, 13):
            raise ValueError(f"Invalid scene number in {plan['id']}.")
        fields = plan.get("fields", {})
        if set(fields) != EXPECTED_FIELDS:
            raise ValueError(
                f"{plan['id']} is missing or has extra production fields: {set(fields)}"
            )
        if not all(str(value).strip() for value in fields.values()):
            raise ValueError(f"{plan['id']} contains an empty production field.")
    timing = data["timing_audit"]["per_shot_table"]
    timing_rows = timing["values"]
    if len(timing_rows) != 49 or {row["shot_id"] for row in timing_rows} != set(ids):
        raise ValueError("Per-shot timing rows do not match the 49 plan IDs.")
    computed_sum = sum(int(row["duration_seconds"]) for row in timing_rows)
    if computed_sum != 1818 or timing["sum_seconds"] != computed_sum:
        raise ValueError(f"Expected per-shot sum 1818 s (30:18); got {computed_sum}.")
    act_sum = int(data["timing_audit"]["per_act_total_seconds"])
    if act_sum != 1793:
        raise ValueError(f"Expected declared act subtotal 1793 s (29:53); got {act_sum}.")
    discrepancy = computed_sum - act_sum
    if discrepancy != 25 or data["timing_audit"]["discrepancy_seconds"] != discrepancy:
        raise ValueError("The known 25-second duration discrepancy must remain explicit.")
    expected_status = "source_transcribed_manifest_pending"
    expected_status += "_mathematical_source_verification_and_render_integration"
    if data["status"] != expected_status:
        raise ValueError("Do not promote the source-transcribed manifest to approved status.")
    return {
        "status": "PASS",
        "plans": len(plans),
        "acts": counts,
        "scenes": data["structure"]["scene_count"],
        "per_shot_duration_seconds": computed_sum,
        "declared_act_subtotal_seconds": act_sum,
        "duration_discrepancy_seconds": discrepancy,
        "open_parameter_gaps": ["1.4B:N"],
        "nautilus_role": "illustrative_case_study",
        "act_three_title": act_three["working_title"],
        "nautilus_plan_ids": [plan["id"] for plan in nautilus_plans],
        "rendered": False,
        "visual_approval": "PENDING",
    }


def main() -> None:
    report = validate_manifest()
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
