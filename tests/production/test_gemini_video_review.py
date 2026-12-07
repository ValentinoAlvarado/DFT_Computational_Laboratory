from __future__ import annotations

import pytest

from production.cinematic_qa.providers.gemini_video import (
    _parse_json,
    build_video_review_prompt,
    validate_video_review,
)


def _expected_shots() -> list[dict]:
    return [
        {"shot_id": "1.1", "start_seconds": 0.0, "end_seconds": 14.0},
        {"shot_id": "1.2", "start_seconds": 14.0, "end_seconds": 28.0},
    ]


def _review() -> dict:
    return {
        "overall_assessment": {
            "decision": "REVISE",
            "summary": "Two shots need timing cleanup.",
            "confidence": 0.91,
        },
        "shot_reviews": [
            {
                "shot_id": shot_id,
                "observed_visual": "The intended diagram is visible.",
                "observed_motion": "The marker moves across the frame.",
                "intent_match": "PARTIAL",
                "mathematical_visual_consistency": "NOT_ASSESSABLE",
                "timestamps_seconds": [start + 2.0, end - 2.0],
                "notes": "Visual review only; not a proof check.",
            }
            for shot_id, start, end in [("1.1", 0.0, 14.0), ("1.2", 14.0, 28.0)]
        ],
        "findings": [
            {
                "severity": "MAJOR",
                "code": "MARKER_NOT_TRACKING",
                "shot_id": "1.1",
                "timestamp_start_seconds": 3.0,
                "timestamp_end_seconds": 6.0,
                "category": "animation",
                "observed": "The yellow marker remains fixed.",
                "expected": "The marker follows the changing resultant.",
                "recommendation": "Bind the marker position to the resultant endpoint.",
                "confidence": 0.96,
            }
        ],
        "coverage": {
            "video_duration_reviewed_seconds": 28.0,
            "first_timestamp_seconds": 0.0,
            "last_timestamp_seconds": 28.0,
            "full_video_reviewed": True,
        },
    }


def test_prompt_uses_mp4_as_evidence_and_includes_project_context() -> None:
    prompt = build_video_review_prompt(
        context={"shots": [{"shot_id": "3.1", "formula_latex": "z(t)=..."}]},
        media_processing="AGENTIC",
    )
    assert "original MP4" in prompt
    assert "Do not infer motion from intention" in prompt
    assert "formula_latex" in prompt
    assert "AGENTIC" in prompt


def test_prompt_marks_source_pdf_as_authoritative_and_discloses_unattached_corpus() -> None:
    prompt = build_video_review_prompt(
        context={"source_of_truth": {"filename": "DFT-STUDIO_Guion_Definitivo.pdf"}},
        media_processing="STATIC",
        source_pdf_attached=True,
    )
    assert "checksum-verified 30-page" in prompt
    assert "45 explicit PLANO headings" in prompt
    assert "57 research sources mentioned in the PDF are not individually attached" in prompt


def test_prompt_discloses_when_source_pdf_is_not_attached() -> None:
    prompt = build_video_review_prompt(
        context={"shots": []},
        media_processing="STATIC",
        source_pdf_attached=False,
    )
    assert "original screenplay PDF was not attached" in prompt
    assert "do not imply that you inspected the full PDF" in prompt


def test_json_parser_accepts_plain_json_and_code_fence() -> None:
    payload = '{"overall_assessment": {"decision": "APPROVE"}}'
    fenced = chr(96) * 3 + "json\n" + payload + "\n" + chr(96) * 3
    assert _parse_json(payload)["overall_assessment"]["decision"] == "APPROVE"
    assert _parse_json(fenced)["overall_assessment"]["decision"] == "APPROVE"


def test_ai_revise_recommendation_blocks_release_gate() -> None:
    from production.cinematic_qa.engine import _append_ai_video_findings

    findings: list[dict] = []
    _append_ai_video_findings(
        findings,
        {
            "status": "PASS",
            "review": {
                "overall_assessment": {
                    "decision": "REVISE",
                    "summary": "Motion marker is not tracking.",
                    "confidence": 0.92,
                },
                "findings": [],
            },
        },
    )
    assert findings[0]["severity"] == "ERROR"
    assert findings[0]["code"] == "AI_VIDEO_RECOMMENDATION_REVISE"


def test_full_video_review_requires_all_shots_and_end_coverage() -> None:
    validate_video_review(_review(), _expected_shots(), duration_seconds=28.0)


def test_full_video_review_rejects_missing_shot() -> None:
    data = _review()
    data["shot_reviews"] = data["shot_reviews"][:1]
    with pytest.raises(ValueError, match="every expected shot"):
        validate_video_review(data, _expected_shots(), duration_seconds=28.0)


def test_full_video_review_rejects_finding_outside_shot_time_range() -> None:
    data = _review()
    data["findings"][0]["timestamp_start_seconds"] = 16.0
    data["findings"][0]["timestamp_end_seconds"] = 17.0
    with pytest.raises(ValueError, match="outside shot"):
        validate_video_review(data, _expected_shots(), duration_seconds=28.0)


def test_full_video_review_requires_per_shot_timestamps() -> None:
    data = _review()
    data["shot_reviews"][0]["timestamps_seconds"] = []
    with pytest.raises(ValueError, match="at least one visual-review timestamp"):
        validate_video_review(data, _expected_shots(), duration_seconds=28.0)


def test_full_video_review_requires_coverage_from_the_beginning() -> None:
    data = _review()
    data["coverage"]["first_timestamp_seconds"] = 5.0
    with pytest.raises(ValueError, match="beginning of the MP4"):
        validate_video_review(data, _expected_shots(), duration_seconds=28.0)


def test_full_video_review_rejects_incomplete_video_coverage() -> None:
    data = _review()
    data["coverage"]["full_video_reviewed"] = False
    with pytest.raises(ValueError, match="full MP4"):
        validate_video_review(data, _expected_shots(), duration_seconds=28.0)
