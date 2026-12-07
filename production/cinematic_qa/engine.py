"""Orchestrate native, ML and cinematography-review QA into one release gate."""
from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from production.cinematic_qa.cinetech import validate_review
from production.cinematic_qa.native import (
    QAExecutionError,
    analyze_motion,
    decode_video,
    evaluate_native_gate,
    probe_video,
)
from production.cinematic_qa.providers import (
    run_dover,
    run_gemini_video,
    run_vbench,
    run_vmaf,
)
from production.cinematic_qa.segments import build_segments


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CATALOG = ROOT / "production" / "manim" / "film_v3_shot_catalog.json"
DEFAULT_FORMULAS = ROOT / "production" / "manim" / "shot_math_v3.json"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_profile(path: Path) -> dict[str, Any]:
    profile = load_json(path)
    if profile.get("schema") != "dft-studio-cinematic-qa-v1":
        raise ValueError(f"Unsupported QA profile schema in {path}.")
    return profile


def _build_video_review_context(
    catalog: dict[str, Any],
    segments: list[dict[str, Any]],
    motion: dict[str, Any],
    *,
    timing_mode: str,
    act: int | None,
    video_path: Path,
    video_duration_seconds: float,
) -> dict[str, Any]:
    """Join the raw-MP4 review with the exact screenplay and mathematical brief."""
    formulas_data = load_json(DEFAULT_FORMULAS)
    formulas = formulas_data.get("formulas", {})
    catalog_shots = {str(item["shot_id"]): item for item in catalog.get("shots", [])}
    motion_by_id = {
        str(item["shot_id"]): item
        for item in motion.get("shots", [])
        if isinstance(item, dict) and item.get("shot_id") is not None
    }
    shot_context: list[dict[str, Any]] = []
    for segment in segments:
        shot_id = str(segment["shot_id"])
        source = catalog_shots.get(shot_id, {})
        shot_context.append(
            {
                **segment,
                "act_title": source.get("act_title", ""),
                "scene_title": source.get("scene_title", ""),
                "shot_type": source.get("shot_type", ""),
                "on_screen_source_extract": source.get("on_screen_source_extract", ""),
                "evidence_tags": source.get("evidence_tags", []),
                "narration_es": source.get("narration_es", ""),
                "formula_latex": formulas.get(shot_id),
                "production_status": source.get("production_status", ""),
                "native_motion_metrics": motion_by_id.get(shot_id),
            }
        )
    return {
        "project": "DFT-STUDIO V3 — El espectro y el plano complejo",
        "source_of_truth": catalog.get("source_of_truth"),
        "project_structure": catalog.get("structure", {}),
        "source_validation_policy": formulas_data.get("validation_policy", {}),
        "video": {
            "file_name": video_path.name,
            "mime_type": "video/mp4",
            "sha256": sha256_file(video_path),
            "duration_seconds": video_duration_seconds,
            "timing_mode": timing_mode,
            "act_filter": act,
        },
        "screenplay": {
            "catalog_shot_count": len(catalog.get("shots", [])),
            "reviewed_shot_count": len(segments),
            "shots": shot_context,
        },
        "native_motion_analysis": {
            "method": "OpenCV Farneback dense optical flow",
            "sampling_interval_seconds": "profile-controlled",
            "results": motion.get("shots", []),
            "interpretation": (
                "Use these measurements as complementary diagnostics. They are not "
                "a substitute for visually inspecting the actual uploaded MP4."
            ),
        },
        "review_constraints": [
            "The MP4 is the evidence; screenplay and formulas define expected intent only.",
            "Do not claim that an intended object or motion exists unless visible in the MP4.",
            "Cite time ranges within the supplied shot and full video duration.",
            "Do not certify the mathematical proof; only assess visual correspondence.",
            "The source formula catalog remains a working draft pending shot-by-shot source review.",
        ],
    }


def _append_ai_video_findings(
    findings: list[dict[str, Any]],
    provider_result: dict[str, Any],
) -> None:
    """Translate high-confidence full-video observations into release-gate findings."""
    review = provider_result.get("review")
    if provider_result.get("status") != "PASS" or not isinstance(review, dict):
        return
    for item in review.get("findings", []):
        confidence = float(item.get("confidence", 0.0))
        model_severity = item.get("severity", "INFO")
        if model_severity == "BLOCKER":
            severity = "ERROR" if confidence >= 0.75 else "WARNING"
        elif model_severity == "MAJOR":
            severity = "ERROR" if confidence >= 0.90 else "WARNING"
        elif model_severity == "MINOR":
            severity = "WARNING"
        else:
            severity = "INFO"
        findings.append(
            {
                "severity": severity,
                "code": f"AI_VIDEO_{str(item.get('code', 'FINDING')).upper()}",
                "shot_id": item.get("shot_id"),
                "evidence": {
                    "timestamp_start_seconds": item.get("timestamp_start_seconds"),
                    "timestamp_end_seconds": item.get("timestamp_end_seconds"),
                    "category": item.get("category"),
                    "observed": item.get("observed"),
                    "expected": item.get("expected"),
                    "recommendation": item.get("recommendation"),
                    "confidence": confidence,
                    "model_severity": model_severity,
                },
            }
        )
    decision = review.get("overall_assessment", {}).get("decision")
    confidence = float(review.get("overall_assessment", {}).get("confidence", 0.0))
    if decision in {"REJECT", "REVISE"} and confidence >= 0.75:
        has_ai_blocker = any(
            item.get("severity") == "ERROR"
            and str(item.get("code", "")).startswith("AI_VIDEO_")
            for item in findings
        )
        if not has_ai_blocker:
            findings.append(
                {
                    "severity": "ERROR",
                    "code": f"AI_VIDEO_RECOMMENDATION_{decision}",
                    "evidence": review["overall_assessment"],
                }
            )
    elif decision == "CONDITIONAL_APPROVAL" and confidence >= 0.75:
        findings.append(
            {
                "severity": "WARNING",
                "code": "AI_VIDEO_RECOMMENDATION_CONDITIONAL",
                "evidence": review["overall_assessment"],
            }
        )


def _write_markdown(report: dict[str, Any], destination: Path) -> None:
    lines = [
        "# DFT-STUDIO — Cinematic QA report",
        "",
        f"- Gate: **{report['gate']['status']}**",
        f"- Video: {report['video']['path']}",
        f"- SHA-256: {report['video']['sha256']}",
        f"- Timing mode: {report['timing_mode']}",
        f"- Duration: {report['video']['media'].get('duration_seconds', 0):.3f} s",
        "",
        "## Native technical and motion analysis",
        "",
        "| Shot | Active intervals | Longest static run | Flow P98 | Dark frames |",
        "|---|---:|---:|---:|---:|",
    ]
    for row in report.get("native", {}).get("motion", {}).get("shots", []):
        lines.append(
            f"| {row['shot_id']} | {row['active_interval_ratio']:.3f} | "
            f"{row['longest_static_run_seconds']:.2f}s | "
            f"{row['optical_flow_p98_mean_px']:.3f}px | "
            f"{row['dark_frame_ratio']:.3f} |"
        )
    lines.extend(["", "## Findings", ""])
    findings = report["gate"].get("findings", [])
    if not findings:
        lines.append("No blocking findings.")
    for finding in findings:
        shot = f" — shot {finding['shot_id']}" if finding.get("shot_id") else ""
        evidence = json.dumps(finding.get("evidence", {}), ensure_ascii=False)
        lines.append(f"- **{finding['severity']} · {finding['code']}**{shot}: {evidence}")
    lines.extend(["", "## Model-backed providers", ""])
    for name, result in report.get("providers", {}).items():
        detail = result.get("reason") or result.get("error") or "See raw provider output."
        lines.append(f"- **{name}: {result.get('status')}** — {detail}")

    ai = report.get("providers", {}).get("gemini_video", {})
    lines.extend(["", "## Direct MP4 AI review", ""])
    if ai.get("status") == "PASS":
        assessment = ai.get("overall_assessment", {})
        coverage = ai.get("coverage", {})
        lines.extend(
            [
                f"- Decision: **{assessment.get('decision', 'UNKNOWN')}** — "
                f"{assessment.get('summary', '')}",
                f"- Processing mode: **{ai.get('media_processing')}**; "
                f"attempted: {', '.join(ai.get('attempted_media_processing', []))}",
                f"- Model-declared coverage: "
                f"{coverage.get('first_timestamp_seconds')}–"
                f"{coverage.get('last_timestamp_seconds')} s of "
                f"{coverage.get('video_duration_reviewed_seconds')} s; "
                f"full-video claim: {coverage.get('full_video_reviewed')}",
                f"- Source screenplay PDF: attached={ai.get('source_pdf_uploaded')}; "
                f"SHA-256 verified={ai.get('source_pdf_verified_against_catalog')}",
                f"- Findings: {ai.get('finding_count', 0)} across "
                f"{ai.get('shot_count_reviewed', 0)} reviewed shots",
            ]
        )
        fallback_reason = ai.get("fallback_reason")
        if fallback_reason:
            lines.append(f"- Fallback reason: {fallback_reason}")
        ai_review = ai.get("review", {})
        for finding in ai_review.get("findings", []):
            shot = finding.get("shot_id") or "GLOBAL"
            start = float(finding.get("timestamp_start_seconds", 0.0))
            end = float(finding.get("timestamp_end_seconds", start))
            lines.append(
                f"- **{finding.get('severity')} / {shot} / {start:.2f}–{end:.2f}s / "
                f"{finding.get('code')}** — {finding.get('observed')} "
                f"Recommendation: {finding.get('recommendation')}"
            )
    else:
        lines.append(
            f"- Status: **{ai.get('status', 'SKIPPED')}** — "
            f"{ai.get('reason') or ai.get('error') or 'No full-MP4 review was returned.'}"
        )

    native_config = report.get("native", {})
    lines.append(
        f"- Native optical-flow sampling interval: "
        f"{native_config.get('sampling_interval_seconds', 'not reported')} s "
        "(not a per-frame 60 FPS inspection)."
    )
    lines.append(
        "- Coverage is the model's timestamped attestation validated against the "
        "timeline; it is not independent proof that every encoded frame was inspected."
    )

    lines.extend(["", "## CineTech review", ""])
    review = report.get("cinetech_review", {})
    lines.append(
        f"- Status: **{review.get('status', 'PENDING')}**; "
        f"completion: {review.get('completion_ratio', 0):.1%}; "
        f"mean: {review.get('mean_score_1_to_5')}"
    )
    lines.extend(
        [
            "",
            "> No single aggregate number is presented as cinematic quality. "
            "VBench and DOVER are advisory predictors; technical integrity, motion, "
            "perceptual predictors and expert review remain separate axes.",
            "",
        ]
    )
    destination.write_text("\n".join(lines), encoding="utf-8")


def evaluate_video(
    video: Path,
    *,
    catalog_path: Path = DEFAULT_CATALOG,
    timing_mode: str = "master",
    act: int | None = None,
    profile_path: Path,
    output_dir: Path,
    cinetech_review_path: Path | None = None,
    reference_video: Path | None = None,
) -> dict[str, Any]:
    video = video.expanduser().resolve()
    if not video.is_file():
        raise FileNotFoundError(video)
    catalog_path = catalog_path.expanduser().resolve()
    profile_path = profile_path.expanduser().resolve()
    catalog = load_json(catalog_path)
    profile = load_profile(profile_path)
    segments = build_segments(
        catalog,
        timing_mode=timing_mode,
        preview_shot_seconds=float(profile.get("preview_shot_seconds", 14.0)),
        act=act,
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    findings: list[dict[str, Any]] = []

    media: dict[str, Any] = {}
    decode: dict[str, Any] = {"status": "FAIL", "errors": ["Not executed"]}
    motion: dict[str, Any] = {"status": "FAIL", "shots": []}
    try:
        media = probe_video(video)
        decode = decode_video(video)
        motion = analyze_motion(
            video,
            segments,
            interval_seconds=float(profile["native"]["sampling_interval_seconds"]),
            resize_width=int(profile["native"]["resize_width"]),
            motion_pixel_threshold=float(profile["native"]["motion_pixel_threshold"]),
            moving_pixel_ratio_threshold=float(profile["native"]["moving_pixel_ratio_threshold"]),
        )
        findings.extend(
            evaluate_native_gate(media, decode, motion, profile["native"]["thresholds"])
        )
        expected_duration = segments[-1]["end_seconds"]
        actual_duration = float(media["duration_seconds"])
        tolerance = float(profile["native"]["thresholds"].get("duration_tolerance_seconds", 2.0))
        if abs(actual_duration - expected_duration) > tolerance:
            findings.append(
                {
                    "severity": "ERROR",
                    "code": "SHOT_TIMELINE_DURATION_MISMATCH",
                    "evidence": {
                        "actual_seconds": actual_duration,
                        "expected_seconds": expected_duration,
                        "tolerance_seconds": tolerance,
                    },
                }
            )
    except (QAExecutionError, OSError, ValueError) as exc:
        findings.append(
            {
                "severity": "ERROR",
                "code": "NATIVE_QA_EXECUTION_FAILED",
                "evidence": {"error": str(exc)},
            }
        )

    provider_timeout = int(profile.get("provider_timeout_seconds", 7200))
    provider_config = profile.get("providers", {})
    provider_output = output_dir / "providers"
    video_review_context = _build_video_review_context(
        catalog,
        segments,
        motion,
        timing_mode=timing_mode,
        act=act,
        video_path=video,
        video_duration_seconds=float(media.get("duration_seconds", 0.0)),
    )
    providers = {
        "gemini_video": run_gemini_video(
            video,
            provider_config,
            provider_output / "gemini_video",
            context=video_review_context,
            expected_shots=segments,
            duration_seconds=float(media.get("duration_seconds", 0.0)),
            timeout_seconds=provider_timeout,
        ),
        "vbench": run_vbench(
            video, provider_config, provider_output / "vbench",
            timeout_seconds=provider_timeout,
        ),
        "dover": run_dover(
            video, provider_config, provider_output / "dover",
            timeout_seconds=provider_timeout,
        ),
        "vmaf": run_vmaf(
            video, reference_video,
            provider_output / "vmaf",
            enabled=bool(provider_config.get("vmaf", {}).get("enabled", False)),
            required=bool(provider_config.get("vmaf", {}).get("required", False)),
            timeout_seconds=provider_timeout,
        ),
    }
    _append_ai_video_findings(findings, providers["gemini_video"])
    for name, result in providers.items():
        if result.get("required") and result.get("status") != "PASS":
            findings.append(
                {
                    "severity": "ERROR",
                    "code": f"REQUIRED_PROVIDER_{name.upper()}_FAILED",
                    "evidence": result,
                }
            )
        elif result.get("status") == "FAILED":
            findings.append(
                {
                    "severity": "WARNING",
                    "code": f"OPTIONAL_PROVIDER_{name.upper()}_FAILED",
                    "evidence": result,
                }
            )

    review_summary: dict[str, Any] = {"status": "PENDING", "completion_ratio": 0.0}
    if cinetech_review_path:
        review_data = load_json(cinetech_review_path)
        expected_ids = {segment["shot_id"] for segment in segments}
        review_summary = validate_review(review_data, expected_ids)
        if review_summary["status"] != "PASS":
            severity = (
                "ERROR"
                if profile.get("cinetech", {}).get("required_for_release", False)
                else "WARNING"
            )
            findings.append(
                {
                    "severity": severity,
                    "code": "CINETECH_REVIEW_INCOMPLETE",
                    "evidence": review_summary,
                }
            )
    elif profile.get("cinetech", {}).get("required_for_release", False):
        findings.append(
            {
                "severity": "ERROR",
                "code": "CINETECH_REVIEW_REQUIRED",
                "evidence": {
                    "message": "Prepare and complete the seven-dimension per-shot review packet."
                },
            }
        )

    errors = [item for item in findings if item["severity"] == "ERROR"]
    warnings = [item for item in findings if item["severity"] == "WARNING"]
    report: dict[str, Any] = {
        "schema": "dft-studio-cinematic-qa-report-v1",
        "created_at_utc": datetime.now(UTC).isoformat(),
        "project": "DFT-STUDIO V3",
        "timing_mode": timing_mode,
        "act_filter": act,
        "video": {
            "path": str(video),
            "sha256": sha256_file(video),
            "media": media,
        },
        "screenplay": {
            "catalog_path": str(catalog_path),
            "shot_count": len(segments),
            "segments": segments,
        },
        "native": {
            "sampling_interval_seconds": float(profile["native"]["sampling_interval_seconds"]),
            "resize_width": int(profile["native"]["resize_width"]),
            "method": "OpenCV Farneback dense optical flow",
            "decode": decode,
            "motion": motion,
        },
        "providers": providers,
        "cinetech_review": review_summary,
        "gate": {
            "status": "FAIL" if errors else "PASS",
            "errors": len(errors),
            "warnings": len(warnings),
            "findings": findings,
            "blocking_findings": errors,
        },
        "interpretation": {
            "aggregate_cinematic_score": None,
            "reason": (
                "Incompatible model scores are not collapsed into a fake universal score. "
                "Technical integrity, motion, perceptual predictors and expert "
                "review remain separate."
            ),
        },
    }
    report_path = output_dir / "CINEMATIC_QA_REPORT.json"
    markdown_path = output_dir / "CINEMATIC_QA_SCORECARD.md"
    report["artifacts"] = {"json": str(report_path), "markdown": str(markdown_path)}
    report_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    _write_markdown(report, markdown_path)
    return report
