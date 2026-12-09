"""Direct full-MP4 review through the Gemini Files API.

The provider uploads the original MP4 as video/mp4. It does not substitute a
contact sheet or extracted stills for the video input. Local native QA remains
responsible for frame-level motion and media-integrity checks.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import time

from pathlib import Path
from typing import Any


VALID_DECISIONS = {"REJECT", "REVISE", "CONDITIONAL_APPROVAL", "APPROVE"}
VALID_SEVERITIES = {"BLOCKER", "MAJOR", "MINOR", "INFO"}


def require_uploaded_mime(uploaded_file: Any, expected_mime: str) -> str:
    """Fail closed when the Files API reports an unexpected upload MIME type."""
    actual_mime = str(getattr(uploaded_file, "mime_type", None) or "").lower()
    if actual_mime != expected_mime.lower():
        raise RuntimeError(
            f"Gemini Files API expected {expected_mime}, "
            f"but reported {actual_mime or 'no MIME type'}."
        )
    return actual_mime

def _result(
    *,
    status: str,
    required: bool,
    reason: str | None = None,
    error: str | None = None,
) -> dict[str, Any]:
    result: dict[str, Any] = {
        "provider": "Gemini full-video review",
        "status": status,
        "required": required,
        "input_mode": "original_mp4_via_gemini_files_api",
    }
    if reason:
        result["reason"] = reason
    if error:
        result["error"] = error
    return result


def build_video_review_prompt(
    *,
    context: dict[str, Any],
    media_processing: str,
    source_pdf_attached: bool = True,
) -> str:
    source_document_instruction = (
        "SOURCE DOCUMENT: The original, checksum-verified 30-page DFT-STUDIO screenplay PDF "
        "is attached as a separate document. Read it as the authoritative screenplay source. "
        "Use its full shot descriptions, formulae, visual directions, narration, timing and "
        "epistemic labels to assess the MP4. Preserve the distinction between DEMOSTRACIÓN, "
        "MODELO, APROXIMACIÓN, DATO DEL USUARIO and LAGUNA DEL CORPUS. The PDF declares 36 "
        "shots but the source contains 45 explicit PLANO headings; the full film must "
        "preserve all 45. For this uploaded MP4, review exactly the shot IDs listed in the "
        "provided context (for an Act preview, review only that Act's shots; never invent "
        "or score shots that are not in the MP4). "
        "The project context also includes the parsed 45-shot catalog and LaTeX formula map. "
        "The 57 research sources mentioned in the PDF are not individually attached; do not "
        "claim to have read those papers or infer their contents."
        if source_pdf_attached
        else
        "SOURCE DOCUMENT LIMITATION: The original screenplay PDF was not attached. Use only "
        "the supplied catalog, formulas, narration and extracted metadata; do not imply that "
        "you inspected the full PDF or the 57 cited source papers."
    )
    return (
        "ROLE: You are the independent senior picture editor, mathematical-animation "
        "reviewer and temporal continuity auditor for DFT-STUDIO.\n"
        "INPUT: The attached file is the original MP4 picture master. Inspect the video "
        "itself as a time-ordered audiovisual asset. Do not pretend that a contact sheet, "
        "single frame, metadata probe, or screenplay description is the video. Do not infer "
        "motion from intention: motion must be visible in the supplied MP4.\n"
        + source_document_instruction + "\n"
        + "CONTEXT: The JSON context below is the full production brief for the exact shots "
        "in this MP4: screenplay timing, shot ID, intended visual, camera direction, "
        "Spanish narration, source PDF page, and the working LaTeX formula. Treat these as "
        "the specification, not proof that the render contains the specified content.\n"
        "REVIEW SCOPE: inspect every shot in order. Check (1) whether the visual content "
        "actually matches the intended mathematical construction; (2) whether animated "
        "objects move continuously and in the correct direction; (3) whether vector sums, "
        "projections, markers and trajectories are visibly and geometrically coherent; "
        "(4) whether the yellow tracking marker exists and follows the intended endpoint "
        "where the brief calls for one; (5) framing, safe areas, visual hierarchy, clipping, "
        "equation readability, contrast, transitions and unwanted static holds; "
        "(6) whether one shot's transition damages the next shot; (7) audio only when an "
        "audio stream is actually present.\n"
        "MATHEMATICAL CAUTION: You are reviewing the visual representation, not proving a "
        "theorem. Flag an apparent mismatch between formula and visible geometry, but use "
        "NOT_ASSESSABLE when the video alone cannot establish mathematical validity. "
        "Never invent symbols, measurements, camera motion, or audio.\n"
        "EVIDENCE: Every finding must cite a real timestamp range in seconds, shot ID, "
        "visible evidence, confidence in [0,1], and a concrete corrective action. If no "
        "issue exists, say so. Review the entire duration; do not stop after the opening.\n"
        f"VIDEO PROCESSING MODE: {media_processing}.\n"
        "OUTPUT: Return only valid JSON, with exactly these top-level keys: "
        "overall_assessment, shot_reviews, findings, coverage. "
        "overall_assessment = {decision: one of REJECT/REVISE/CONDITIONAL_APPROVAL/APPROVE, "
        "summary: string, confidence: number}. "
        "shot_reviews = one item for every supplied shot: {shot_id, observed_visual, "
        "observed_motion, intent_match: MATCH/PARTIAL/MISMATCH/NOT_ASSESSABLE, "
        "mathematical_visual_consistency: CONSISTENT/INCONSISTENT/NOT_ASSESSABLE, "
        "timestamps_seconds: [number], notes: string}. "
        "findings = [{severity: BLOCKER/MAJOR/MINOR/INFO, code: string, shot_id: string or null, "
        "timestamp_start_seconds: number, timestamp_end_seconds: number, category: string, "
        "observed: string, expected: string, recommendation: string, confidence: number}]. "
        "coverage = {video_duration_reviewed_seconds: number, first_timestamp_seconds: number, "
        "last_timestamp_seconds: number, full_video_reviewed: boolean}. "
        "Do not report full_video_reviewed=true unless you evaluated the entire MP4.\n\n"
        "PRODUCTION CONTEXT JSON:\n"
        + json.dumps(context, ensure_ascii=False, separators=(",", ":"))
    )


def _parse_json(text: str) -> dict[str, Any]:
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = re.sub(r"^\`\`\`(?:json)?\s*", "", stripped, flags=re.IGNORECASE)
        stripped = re.sub(r"\s*\`\`\`$", "", stripped)
    try:
        data = json.loads(stripped)
    except json.JSONDecodeError:
        start, end = stripped.find("{"), stripped.rfind("}")
        if start < 0 or end <= start:
            raise ValueError("Gemini response did not contain a JSON object.") from None
        data = json.loads(stripped[start:end + 1])
    if not isinstance(data, dict):
        raise ValueError("Gemini video review must be a JSON object.")
    return data


def validate_video_review(
    data: dict[str, Any],
    expected_shots: list[dict[str, Any]],
    *,
    duration_seconds: float,
) -> None:
    assessment = data.get("overall_assessment")
    if not isinstance(assessment, dict) or assessment.get("decision") not in VALID_DECISIONS:
        raise ValueError("Gemini review is missing a valid overall_assessment.decision.")
    summary = assessment.get("summary")
    if not isinstance(summary, str) or not summary.strip():
        raise ValueError("Gemini overall assessment needs a non-empty summary.")
    confidence = assessment.get("confidence")
    if (
        not isinstance(confidence, (int, float))
        or not math.isfinite(float(confidence))
        or not 0 <= float(confidence) <= 1
    ):
        raise ValueError("Gemini overall confidence must be finite and in [0,1].")

    reviews = data.get("shot_reviews")
    if not isinstance(reviews, list):
        raise ValueError("Gemini review must contain shot_reviews.")
    expected_ids = {str(item["shot_id"]) for item in expected_shots}
    actual_ids = [
        str(item.get("shot_id"))
        for item in reviews
        if isinstance(item, dict)
    ]
    if set(actual_ids) != expected_ids or len(actual_ids) != len(expected_ids):
        raise ValueError(
            "Gemini must review every expected shot exactly once; "
            f"expected={sorted(expected_ids)}, actual={sorted(actual_ids)}."
        )

    findings = data.get("findings")
    if not isinstance(findings, list):
        raise ValueError("Gemini review must contain a findings list.")
    allowed_ranges = {
        str(item["shot_id"]): (
            float(item["start_seconds"]),
            float(item["end_seconds"]),
        )
        for item in expected_shots
    }
    reviews_by_id = {
        str(item["shot_id"]): item
        for item in reviews
        if isinstance(item, dict)
    }
    valid_intent = {"MATCH", "PARTIAL", "MISMATCH", "NOT_ASSESSABLE"}
    valid_math = {"CONSISTENT", "INCONSISTENT", "NOT_ASSESSABLE"}
    for shot_id, (low, high) in allowed_ranges.items():
        shot_review = reviews_by_id[shot_id]
        for field in ("observed_visual", "observed_motion", "notes"):
            value = shot_review.get(field)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Shot {shot_id} needs non-empty {field} evidence.")
        if shot_review.get("intent_match") not in valid_intent:
            raise ValueError(f"Shot {shot_id} has an unsupported intent_match value.")
        if shot_review.get("mathematical_visual_consistency") not in valid_math:
            raise ValueError(
                f"Shot {shot_id} has an unsupported mathematical_visual_consistency value."
            )
        timestamps = shot_review.get("timestamps_seconds")
        if not isinstance(timestamps, list) or not timestamps:
            raise ValueError(
                f"Shot {shot_id} must include at least one visual-review timestamp."
            )
        numeric_timestamps = []
        for timestamp in timestamps:
            if (
                not isinstance(timestamp, (int, float))
                or not math.isfinite(float(timestamp))
                or not low <= float(timestamp) <= high
            ):
                raise ValueError(
                    f"Shot {shot_id} has a review timestamp outside its timeline."
                )
            numeric_timestamps.append(float(timestamp))
        if numeric_timestamps != sorted(numeric_timestamps):
            raise ValueError(f"Shot {shot_id} review timestamps must be ordered.")

    for finding in findings:
        if not isinstance(finding, dict):
            raise ValueError("Each Gemini finding must be an object.")
        if finding.get("severity") not in VALID_SEVERITIES:
            raise ValueError("Gemini finding has an unsupported severity.")
        for field in ("code", "category", "observed", "expected", "recommendation"):
            value = finding.get(field)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Every Gemini finding needs non-empty {field}.")
        shot_id = finding.get("shot_id")
        start = finding.get("timestamp_start_seconds")
        end = finding.get("timestamp_end_seconds")
        finding_confidence = finding.get("confidence")
        if (
            not isinstance(start, (int, float))
            or not isinstance(end, (int, float))
            or not math.isfinite(float(start))
            or not math.isfinite(float(end))
        ):
            raise ValueError("Every Gemini finding needs finite numeric start/end timestamps.")
        if not 0 <= float(start) <= float(end) <= duration_seconds:
            raise ValueError("Gemini finding timestamp is outside the MP4 duration.")
        if (
            not isinstance(finding_confidence, (int, float))
            or not math.isfinite(float(finding_confidence))
            or not 0 <= float(finding_confidence) <= 1
        ):
            raise ValueError("Gemini finding confidence must be finite and in [0,1].")
        if shot_id is not None:
            if not isinstance(shot_id, str):
                raise ValueError("Gemini finding shot_id must be a string or null.")
            if shot_id not in allowed_ranges:
                raise ValueError(f"Gemini finding references unknown shot {shot_id}.")
            low, high = allowed_ranges[shot_id]
            if not low <= float(start) <= float(end) <= high:
                raise ValueError(
                    f"Gemini finding time range falls outside shot {shot_id}."
                )

    coverage = data.get("coverage")
    if not isinstance(coverage, dict):
        raise ValueError("Gemini coverage must be an object.")
    if coverage.get("full_video_reviewed") is not True:
        raise ValueError("Gemini did not attest that the full MP4 was reviewed.")
    first = coverage.get("first_timestamp_seconds")
    last = coverage.get("last_timestamp_seconds")
    reviewed_duration = coverage.get("video_duration_reviewed_seconds")
    coverage_values = (first, last, reviewed_duration)
    if not all(
        isinstance(value, (int, float)) and math.isfinite(float(value))
        for value in coverage_values
    ):
        raise ValueError("Gemini coverage timestamps and duration must be finite numbers.")
    if float(first) > 1.0:
        raise ValueError("Gemini coverage does not start at the beginning of the MP4.")
    if float(last) < duration_seconds - 1.0:
        raise ValueError("Gemini coverage does not reach the end of the MP4.")
    if float(reviewed_duration) < duration_seconds - 1.0:
        raise ValueError("Gemini reviewed duration is shorter than the supplied MP4.")


def run_gemini_video(
    video: Path,
    config: dict[str, Any],
    output_dir: Path,
    *,
    context: dict[str, Any],
    expected_shots: list[dict[str, Any]],
    duration_seconds: float,
    timeout_seconds: int = 7200,
) -> dict[str, Any]:
    provider = config.get("gemini_video", {})
    enabled = bool(provider.get("enabled", False))
    required = bool(provider.get("required", False))
    if not enabled:
        return _result(
            status="SKIPPED",
            required=required,
            reason="Gemini full-video review is disabled in the selected QA profile.",
        )
    api_key_env = str(provider.get("api_key_env", "GEMINI_API_KEY"))
    api_key = os.environ.get(api_key_env)
    if not api_key:
        return _result(
            status="FAILED" if required else "SKIPPED",
            required=required,
            reason=f"Environment variable {api_key_env} is not configured.",
        )
    try:
        from google import genai
        from google.genai import types
    except ImportError:
        return _result(
            status="FAILED",
            required=required,
            error="Install the optional dependency with: pip install -e \".[cinematic-ai]\"",
        )

    video = video.expanduser().resolve()
    if not video.is_file():
        return _result(status="FAILED", required=required, error=f"MP4 not found: {video}")
    if video.suffix.lower() != ".mp4":
        return _result(
            status="FAILED",
            required=required,
            error=f"Expected an MP4 input, received: {video.suffix or 'no extension'}",
        )
    video_digest = hashlib.sha256()
    with video.open("rb") as video_stream:
        for block in iter(lambda: video_stream.read(1024 * 1024), b""):
            video_digest.update(block)
    video_sha256 = video_digest.hexdigest()
    source_pdf_env = str(provider.get("source_pdf_env", "DFT_STUDIO_SOURCE_PDF"))
    source_pdf_value = os.environ.get(source_pdf_env)
    source_pdf_required = bool(provider.get("source_pdf_required", False))
    source_pdf_path: Path | None = None
    source_pdf_sha256: str | None = None
    source_of_truth = context.get("source_of_truth", {})
    expected_pdf_sha256 = (
        source_of_truth.get("sha256") if isinstance(source_of_truth, dict) else None
    )
    if source_pdf_value:
        source_pdf_path = Path(source_pdf_value).expanduser().resolve()
        if not source_pdf_path.is_file() or source_pdf_path.suffix.lower() != ".pdf":
            return _result(
                status="FAILED",
                required=required,
                error=f"{source_pdf_env} must point to an existing PDF file.",
            )
        digest = hashlib.sha256()
        with source_pdf_path.open("rb") as source_stream:
            for block in iter(lambda: source_stream.read(1024 * 1024), b""):
                digest.update(block)
        source_pdf_sha256 = digest.hexdigest()
        if expected_pdf_sha256 and source_pdf_sha256 != expected_pdf_sha256:
            return _result(
                status="FAILED",
                required=required,
                error=(
                    "The supplied screenplay PDF SHA-256 does not match the repository "
                    f"source-of-truth hash. Expected {expected_pdf_sha256}; "
                    f"received {source_pdf_sha256}."
                ),
            )
    elif source_pdf_required:
        return _result(
            status="FAILED",
            required=required,
            reason=(
                f"{source_pdf_env} is not configured; the original screenplay PDF is "
                "required by this QA profile."
            ),
        )
    output_dir.mkdir(parents=True, exist_ok=True)
    if duration_seconds <= 0:
        return _result(
            status="FAILED", required=required,
            error="A positive ffprobe duration is required before sending the MP4 to Gemini.",
        )
    model = str(provider.get("model", "gemini-3.8-flash"))
    media_processing = str(provider.get("media_processing", "AGENTIC")).upper()
    fallback_processing = str(provider.get("fallback_media_processing", "STATIC")).upper()
    if media_processing not in {"STATIC", "AGENTIC"}:
        return _result(
            status="FAILED", required=required,
            error="media_processing must be STATIC or AGENTIC.",
        )
    if fallback_processing not in {"STATIC", "AGENTIC"}:
        return _result(
            status="FAILED", required=required,
            error="fallback_media_processing must be STATIC or AGENTIC.",
        )
    processing_modes = [media_processing]
    if fallback_processing != media_processing:
        processing_modes.append(fallback_processing)
    wait_seconds = int(provider.get("upload_processing_timeout_seconds", 1800))
    poll_seconds = float(provider.get("poll_interval_seconds", 5.0))
    max_tokens = int(provider.get("max_output_tokens", 12000))
    remote_files: list[Any] = []
    remote_file = None
    remote_pdf_file = None
    client = None
    remote_deleted = False
    remote_pdf_deleted = False
    remote_cleanup_warning = None
    started = time.monotonic()
    try:
        client = genai.Client(api_key=api_key)
        remote_file = client.files.upload(file=str(video))
        remote_files.append(remote_file)
        if source_pdf_path is not None:
            remote_pdf_file = client.files.upload(file=str(source_pdf_path))
            remote_files.append(remote_pdf_file)

        upload_deadline = time.monotonic() + min(wait_seconds, timeout_seconds)
        for uploaded in remote_files:
            current = uploaded
            while True:
                state = getattr(current, "state", None)
                state_name = getattr(state, "name", str(state)).upper()
                if state_name == "ACTIVE":
                    break
                if state_name == "FAILED":
                    raise RuntimeError(
                        f"Gemini Files API reported FAILED for uploaded file {current.name}."
                    )
                if time.monotonic() >= upload_deadline:
                    raise TimeoutError(
                        f"Gemini file {current.name} did not become ACTIVE within "
                        f"{wait_seconds} seconds."
                    )
                time.sleep(max(1.0, poll_seconds))
                current = client.files.get(name=current.name)
            if remote_file is not None and str(remote_file.name) == str(current.name):
                remote_file = current
            if remote_pdf_file is not None and str(remote_pdf_file.name) == str(current.name):
                remote_pdf_file = current

        remote_video_mime = require_uploaded_mime(remote_file, "video/mp4")
        if remote_pdf_file is not None:
            remote_pdf_mime = require_uploaded_mime(remote_pdf_file, "application/pdf")

        attempt_errors: list[str] = []
        review: dict[str, Any] | None = None
        used_media_processing: str | None = None
        generation_deadline = time.monotonic() + timeout_seconds
        for mode in processing_modes:
            try:
                video_part = types.Part(
                    file_data=types.FileData(
                        file_uri=remote_file.uri,
                        mime_type=remote_video_mime,
                    ),
                    media_processing=mode,
                )
                review_context = dict(context)
                review_context["source_pdf_attachment"] = {
                    "attached": remote_pdf_file is not None,
                    "filename": source_pdf_path.name if source_pdf_path else None,
                    "sha256": source_pdf_sha256,
                    "verified_against_catalog": bool(
                        source_pdf_sha256
                        and expected_pdf_sha256
                        and source_pdf_sha256 == expected_pdf_sha256
                    ),
                }
                prompt = build_video_review_prompt(
                    context=review_context,
                    media_processing=mode,
                    source_pdf_attached=remote_pdf_file is not None,
                )
                contents: list[Any] = []
                if remote_pdf_file is not None:
                    contents.append(
                        types.Part.from_uri(
                            file_uri=remote_pdf_file.uri,
                            mime_type=remote_pdf_file.mime_type or "application/pdf",
                        )
                    )
                contents.extend([video_part, prompt])
                attempt_text = ""
                chunks = client.models.generate_content_stream(
                    model=model,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.1,
                        max_output_tokens=max_tokens,
                    ),
                )
                for chunk in chunks:
                    if time.monotonic() > generation_deadline:
                        raise TimeoutError(
                            f"Gemini full-video review exceeded {timeout_seconds} seconds."
                        )
                    attempt_text += chunk.text or ""
                if not attempt_text.strip():
                    raise RuntimeError("Gemini returned an empty video-review response.")
                candidate_review = _parse_json(attempt_text)
                validate_video_review(
                    candidate_review,
                    expected_shots,
                    duration_seconds=duration_seconds,
                )
                review = candidate_review
                used_media_processing = mode
                break
            except Exception as attempt_exc:
                attempt_errors.append(f"{mode}: {type(attempt_exc).__name__}: {attempt_exc}")
                if time.monotonic() >= generation_deadline:
                    break
        if review is None or used_media_processing is None:
            raise RuntimeError(
                "Gemini MP4 review failed in all configured processing modes. "
                + " | ".join(attempt_errors)
            )
        review_path = output_dir / "GEMINI_FULL_VIDEO_REVIEW.json"
        review_path.write_text(
            json.dumps(review, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        if bool(provider.get("delete_remote_upload", True)):
            for uploaded in list(remote_files):
                try:
                    client.files.delete(name=uploaded.name)
                    if remote_file is not None and str(uploaded.name) == str(remote_file.name):
                        remote_deleted = True
                    if (
                        remote_pdf_file is not None
                        and str(uploaded.name) == str(remote_pdf_file.name)
                    ):
                        remote_pdf_deleted = True
                except Exception as cleanup_exc:
                    remote_cleanup_warning = (
                        f"{type(cleanup_exc).__name__}: {cleanup_exc}"
                    )
        return {
            "provider": "Gemini full-video review",
            "status": "PASS",
            "required": required,
            "model": model,
            "input_mode": "original_mp4_via_gemini_files_api",
            "media_processing": used_media_processing,
            "attempted_media_processing": processing_modes,
            "fallback_reason": attempt_errors[0] if attempt_errors else None,
            "mime_type": remote_video_mime,
            "video_name": video.name,
            "video_sha256": video_sha256,
            "uploaded_file_deleted_after_review": remote_deleted,
            "source_pdf_uploaded": remote_pdf_file is not None,
            "source_pdf_sha256": source_pdf_sha256,
            "source_pdf_verified_against_catalog": bool(
                source_pdf_sha256
                and expected_pdf_sha256
                and source_pdf_sha256 == expected_pdf_sha256
            ),
            "source_pdf_deleted_after_review": remote_pdf_deleted,
            "remote_cleanup_warning": remote_cleanup_warning,
            "review_path": str(review_path),
            "overall_assessment": review["overall_assessment"],
            "coverage": review["coverage"],
            "shot_count_reviewed": len(review["shot_reviews"]),
            "finding_count": len(review["findings"]),
            "review": review,
            "elapsed_seconds": round(time.monotonic() - started, 3),
            "limitations": [
                (
                    "Gemini inspects the uploaded original MP4, but its visual sampling "
                    "is model-controlled."
                ),
                "Native optical-flow QA remains the frame-level motion diagnostic.",
                (
                "The model reviews visual correspondence; it does not certify "
                "mathematical proofs."
            ),
            ],
        }
    except Exception as exc:
        return _result(
            status="FAILED",
            required=required,
            error=f"{type(exc).__name__}: {exc}",
        )
    finally:
        if client is not None and bool(provider.get("delete_remote_upload", True)):
            for uploaded in remote_files:
                try:
                    client.files.delete(name=uploaded.name)
                except Exception:
                    pass
        if client is not None:
            try:
                client.close()
            except Exception:
                pass
