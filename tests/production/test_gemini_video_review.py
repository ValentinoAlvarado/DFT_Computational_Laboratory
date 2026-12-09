from __future__ import annotations

from types import SimpleNamespace

import pytest

from production.cinematic_qa.providers.gemini_video import (
    _parse_json,
    build_video_review_prompt,
    require_uploaded_mime,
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


def test_json_parser_accepts_plain_json_and_code_fence() -> None:
    payload = '{"overall_assessment": {"decision": "APPROVE"}}'
    fenced = chr(96) * 3 + "json\n" + payload + "\n" + chr(96) * 3
    assert _parse_json(payload)["overall_assessment"]["decision"] == "APPROVE"
    assert _parse_json(fenced)["overall_assessment"]["decision"] == "APPROVE"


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



def test_review_rejects_missing_expected_evidence_fields() -> None:
    data = _review()
    del data["shot_reviews"][0]["observed_motion"]
    with pytest.raises(ValueError, match="observed_motion"):
        validate_video_review(data, _expected_shots(), duration_seconds=28.0)


def test_review_rejects_unsupported_intent_and_math_assessments() -> None:
    data = _review()
    data["shot_reviews"][0]["intent_match"] = "PASS"
    with pytest.raises(ValueError, match="intent_match"):
        validate_video_review(data, _expected_shots(), duration_seconds=28.0)

    data = _review()
    data["shot_reviews"][0]["mathematical_visual_consistency"] = "PROVED"
    with pytest.raises(ValueError, match="mathematical_visual_consistency"):
        validate_video_review(data, _expected_shots(), duration_seconds=28.0)


def test_review_rejects_empty_or_incomplete_finding_actions() -> None:
    data = _review()
    data["findings"][0]["recommendation"] = " "
    with pytest.raises(ValueError, match="recommendation"):
        validate_video_review(data, _expected_shots(), duration_seconds=28.0)


def test_review_rejects_nan_coverage_and_unsorted_timestamps() -> None:
    data = _review()
    data["coverage"]["first_timestamp_seconds"] = float("nan")
    with pytest.raises(ValueError, match="finite numbers"):
        validate_video_review(data, _expected_shots(), duration_seconds=28.0)

    data = _review()
    data["shot_reviews"][0]["timestamps_seconds"] = [12.0, 2.0]
    with pytest.raises(ValueError, match="ordered"):
        validate_video_review(data, _expected_shots(), duration_seconds=28.0)



@pytest.mark.parametrize(
    ("reported_mime", "expected_mime"),
    [
        ("video/mp4", "video/mp4"),
        ("application/pdf", "application/pdf"),
    ],
)
def test_uploaded_mime_is_accepted_only_when_exact(
    reported_mime: str,
    expected_mime: str,
) -> None:
    uploaded = SimpleNamespace(mime_type=reported_mime)
    assert require_uploaded_mime(uploaded, expected_mime) == reported_mime


@pytest.mark.parametrize("reported_mime", ["", None, "application/octet-stream"])
def test_uploaded_mime_rejects_missing_or_wrong_type(reported_mime: str | None) -> None:
    uploaded = SimpleNamespace(mime_type=reported_mime)
    with pytest.raises(RuntimeError, match="expected video/mp4"):
        require_uploaded_mime(uploaded, "video/mp4")
