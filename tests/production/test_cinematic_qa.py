from __future__ import annotations

import json
from pathlib import Path

from production.cinematic_qa.cinetech import DIMENSIONS, validate_review
from production.cinematic_qa.engine import _append_ai_video_findings, load_profile
from production.cinematic_qa.native import evaluate_native_gate
from production.cinematic_qa.providers import parse_dover_fused_score, run_vmaf
from production.cinematic_qa.segments import build_segments


ROOT = Path(__file__).resolve().parents[2]
QA_ROOT = ROOT / "production" / "cinematic_qa"


def _catalog() -> dict:
    def shot(shot_id: str, act: int, scene: int, narration: float) -> dict:
        return {
            "shot_id": shot_id,
            "act_number": act,
            "scene_number": scene,
            "timing_estimate": {
                "estimated_narration_seconds_at_165_wpm": narration,
                "contemplative_pause_seconds": 0.5,
                "allocated_transition_seconds": 0.5,
            },
        }

    return {"shots": [shot("1.1", 1, 1, 9.0), shot("1.2", 1, 1, 12.0), shot("2.1", 2, 2, 15.0)]}


def test_master_segments_use_editorial_timing_and_preview_segments_are_fixed() -> None:
    catalog = _catalog()
    master = build_segments(catalog, timing_mode="master")
    preview = build_segments(catalog, timing_mode="preview", preview_shot_seconds=14.0)
    assert master[0]["start_seconds"] == 0.0
    assert master[0]["duration_seconds"] == 12.0
    assert master[1]["start_seconds"] == 12.0
    assert preview[0]["duration_seconds"] == 14.0
    assert preview[1]["start_seconds"] == 14.0


def test_act_filter_restarts_timeline_at_zero() -> None:
    segments = build_segments(_catalog(), timing_mode="preview", act=2)
    assert [item["shot_id"] for item in segments] == ["2.1"]
    assert segments[0]["start_seconds"] == 0.0


def test_invalid_timing_mode_and_empty_act_are_rejected() -> None:
    import pytest

    with pytest.raises(ValueError):
        build_segments(_catalog(), timing_mode="fast")
    with pytest.raises(ValueError):
        build_segments(_catalog(), timing_mode="preview", act=6)


def test_motion_gate_fails_static_expected_motion_shot() -> None:
    media = {"width": 1920, "height": 1080, "fps": "60/1"}
    decode = {"status": "PASS"}
    motion = {
        "status": "PASS",
        "shots": [
            {
                "shot_id": "3.1",
                "expected_motion": True,
                "active_interval_ratio": 0.0,
                "longest_static_run_seconds": 13.0,
                "dark_frame_ratio": 0.0,
            }
        ],
    }
    findings = evaluate_native_gate(media, decode, motion, {
        "width": 1920,
        "height": 1080,
        "fps": 60,
        "minimum_active_interval_ratio": 0.30,
        "maximum_static_run_seconds": 2.0,
        "maximum_dark_frame_ratio": 0.05,
    })
    codes = {item["code"] for item in findings}
    assert "INSUFFICIENT_MOTION" in codes
    assert "LONG_STATIC_HOLD" in codes


def test_native_gate_passes_valid_motion_and_media() -> None:
    media = {"width": 1920, "height": 1080, "fps": "60/1"}
    decode = {"status": "PASS"}
    motion = {
        "status": "PASS",
        "shots": [
            {
                "shot_id": "3.1",
                "expected_motion": True,
                "active_interval_ratio": 0.92,
                "longest_static_run_seconds": 0.5,
                "dark_frame_ratio": 0.0,
            }
        ],
    }
    findings = evaluate_native_gate(media, decode, motion, {
        "width": 1920,
        "height": 1080,
        "fps": 60,
        "minimum_active_interval_ratio": 0.30,
        "maximum_static_run_seconds": 2.0,
        "maximum_dark_frame_ratio": 0.05,
    })
    assert findings == []


def test_cinetech_review_requires_evidence_and_timecodes_for_all_dimensions() -> None:
    review = {
        "schema": "dft-studio-cinetech-review-v1",
        "reviews": [
            {
                "shot_id": "3.1",
                "time_range_seconds": [0.0, 14.0],
                "dimensions": {
                    dimension: {
                        "score_1_to_5": 4,
                        "confidence_1_to_5": 4,
                        "evidence": (
                            "The two rotating vectors remain clearly separated "
                            "in the sampled frames."
                        ),
                        "timestamp_seconds": 7.0,
                    }
                    for dimension in DIMENSIONS
                },
            }
        ],
    }
    result = validate_review(review, {"3.1"})
    assert result["status"] == "PASS"
    assert result["completion_ratio"] == 1.0
    assert result["mean_score_1_to_5"] == 4.0


def test_cinetech_review_rejects_out_of_range_score_and_out_of_shot_timecode() -> None:
    review = {
        "schema": "dft-studio-cinetech-review-v1",
        "reviews": [
            {
                "shot_id": "3.1",
                "time_range_seconds": [0.0, 14.0],
                "dimensions": {
                    dimension: {
                        "score_1_to_5": 6,
                        "confidence_1_to_5": 5,
                        "evidence": "The composition is visible and should be checked again.",
                        "timestamp_seconds": 18.0,
                    }
                    for dimension in DIMENSIONS
                },
            }
        ],
    }
    result = validate_review(review, {"3.1"})
    assert result["status"] == "INCOMPLETE"
    assert result["completion_ratio"] == 0.0
    assert result["problems"]


def test_cinetech_review_detects_missing_shot() -> None:
    result = validate_review(
        {"schema": "dft-studio-cinetech-review-v1", "reviews": []},
        {"1.1", "1.2"},
    )
    assert result["status"] == "INCOMPLETE"
    assert result["missing_shot_ids"] == ["1.1", "1.2"]


def test_dover_parser_extracts_only_normalized_fused_score() -> None:
    assert parse_dover_fused_score(
        "Normalized fused overall quality score (scale in [0,1]): 0.7312"
    ) == 0.7312
    assert parse_dover_fused_score(
        "Normalized fused overall score (scale in [0,1]): 0.7312"
    ) == 0.7312
    assert parse_dover_fused_score("No score available") is None
    assert parse_dover_fused_score("Normalized fused overall quality score: 1.9") is None
    assert parse_dover_fused_score("Normalized fused overall quality score: 1.0001") is None


def test_profiles_keep_model_dependencies_optional_and_release_review_mandatory() -> None:
    preview = load_profile(QA_ROOT / "profiles" / "preview.json")
    release = load_profile(QA_ROOT / "profiles" / "release.json")
    assert not preview["providers"]["vbench"]["enabled"]
    assert not preview["providers"]["dover"]["enabled"]
    assert preview["providers"]["gemini_video"]["media_processing"] == "AGENTIC"
    assert preview["providers"]["gemini_video"]["fallback_media_processing"] == "STATIC"
    assert preview["providers"]["gemini_video"]["required"] is True
    assert preview["providers"]["gemini_video"]["source_pdf_required"] is True
    assert preview["providers"]["gemini_video"]["source_pdf_env"] == "DFT_STUDIO_SOURCE_PDF"
    assert preview["native"]["sampling_interval_seconds"] == 0.25
    assert release["providers"]["gemini_video"]["required"] is True
    assert preview["cinetech"]["required_for_release"] is False
    assert release["cinetech"]["required_for_release"] is True


def test_vbench_custom_input_profile_uses_only_supported_dimensions() -> None:
    profile = json.loads((QA_ROOT / "profiles" / "preview.json").read_text(encoding="utf-8"))
    allowed = {
        "subject_consistency", "background_consistency", "motion_smoothness",
        "dynamic_degree", "aesthetic_quality", "imaging_quality",
    }
    assert set(profile["providers"]["vbench"]["dimensions"]) <= allowed

def test_vmaf_is_skipped_without_reference_and_preserves_required_flag(tmp_path: Path) -> None:
    video = tmp_path / "render.mp4"
    video.write_bytes(b"not inspected because VMAF is disabled")
    skipped = run_vmaf(
        video,
        None,
        tmp_path / "vmaf",
        enabled=False,
        required=True,
    )
    assert skipped["status"] == "SKIPPED"
    assert skipped["required"] is True


def test_vmaf_is_not_run_without_reference_even_when_enabled(tmp_path: Path) -> None:
    video = tmp_path / "render.mp4"
    video.write_bytes(b"not inspected because there is no reference")
    skipped = run_vmaf(
        video,
        None,
        tmp_path / "vmaf",
        enabled=True,
        required=False,
    )
    assert skipped["status"] == "SKIPPED"
    assert "no reference" in skipped["reason"].lower()



def test_gemini_decisions_are_translated_into_gate_severity() -> None:
    cases = (
        ("REJECT", 0.95, "ERROR"),
        ("REVISE", 0.90, "ERROR"),
        ("REVISE", 0.60, "WARNING"),
        ("CONDITIONAL_APPROVAL", 0.95, "WARNING"),
        ("APPROVE", 0.99, None),
    )
    for decision, confidence, expected_severity in cases:
        findings: list[dict] = []
        _append_ai_video_findings(
            findings,
            {
                "status": "PASS",
                "review": {
                    "overall_assessment": {
                        "decision": decision,
                        "summary": "Assessment from the source MP4.",
                        "confidence": confidence,
                    },
                    "findings": [],
                },
            },
        )
        decision_findings = [
            finding for finding in findings
            if finding["code"].startswith("AI_VIDEO_DECISION_")
        ]
        if expected_severity is None:
            assert decision_findings == []
        else:
            assert len(decision_findings) == 1
            assert decision_findings[0]["severity"] == expected_severity
