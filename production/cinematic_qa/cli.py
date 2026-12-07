"""CLI entry point for DFT-STUDIO cinematic QA."""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import sys
from pathlib import Path
from typing import Any

from production.cinematic_qa.cinetech import prepare_review_packet, validate_review
from production.cinematic_qa.engine import (
    DEFAULT_CATALOG,
    evaluate_video,
    load_json,
    sha256_file,
)
from production.cinematic_qa.segments import build_segments
from production.cinematic_qa.video_retention import (
    cleanup_video_artifacts,
    register_obsolete_video,
)


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PREVIEW_PROFILE = ROOT / "production" / "cinematic_qa" / "profiles" / "preview.json"
DEFAULT_OUTPUT_ROOT = ROOT / "outputs" / "DFT_STUDIO_V3_FULL_FILM"


def _add_video_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--video", required=True, type=Path)
    parser.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG)
    parser.add_argument("--timing-mode", choices=("master", "preview"), default="master")
    parser.add_argument("--act", type=int, choices=range(1, 7))
    parser.add_argument("--profile", type=Path, default=DEFAULT_PREVIEW_PROFILE)


def command_evaluate(args: argparse.Namespace) -> int:
    output_dir = args.output_dir or (
        ROOT / "outputs" / "DFT_STUDIO_V3_FULL_FILM" / "qa" / "cinematic"
    )
    report = evaluate_video(
        args.video,
        catalog_path=args.catalog,
        timing_mode=args.timing_mode,
        act=args.act,
        profile_path=args.profile,
        output_dir=output_dir,
        cinetech_review_path=args.review,
        reference_video=args.reference_video,
    )
    print(json.dumps(report["gate"], indent=2, ensure_ascii=False))
    print(f"JSON: {report['artifacts']['json']}")
    print(f"Scorecard: {report['artifacts']['markdown']}")
    return 0 if report["gate"]["status"] == "PASS" else 2


def command_prepare_review(args: argparse.Namespace) -> int:
    profile = load_json(args.profile)
    catalog = load_json(args.catalog)
    segments = build_segments(
        catalog,
        timing_mode=args.timing_mode,
        preview_shot_seconds=float(profile.get("preview_shot_seconds", 14.0)),
        act=args.act,
    )
    packet = prepare_review_packet(
        args.video,
        segments,
        args.output_dir,
        samples_per_shot=args.samples_per_shot,
    )
    print(f"Review packet: {packet}")
    print("Edit the scores/evidence in that JSON, then run validate-review.")
    return 0


def command_validate_review(args: argparse.Namespace) -> int:
    profile = load_json(args.profile)
    catalog = load_json(args.catalog)
    segments = build_segments(
        catalog,
        timing_mode=args.timing_mode,
        preview_shot_seconds=float(profile.get("preview_shot_seconds", 14.0)),
        act=args.act,
    )
    result = validate_review(load_json(args.review), {item["shot_id"] for item in segments})
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["status"] == "PASS" else 2


def command_doctor(args: argparse.Namespace) -> int:
    checks: dict[str, Any] = {}
    for command in ("ffmpeg", "ffprobe"):
        command_path = shutil.which(command)
        checks[command] = {
            "available": command_path is not None,
            "path": command_path,
        }
    checks["opencv"] = {"available": importlib.util.find_spec("cv2") is not None}
    checks["vbench"] = {"available": importlib.util.find_spec("vbench") is not None}
    checks["torch"] = {"available": importlib.util.find_spec("torch") is not None}
    try:
        gemini_sdk_available = importlib.util.find_spec("google.genai") is not None
    except ModuleNotFoundError:
        gemini_sdk_available = False
    profile = load_json(args.profile)
    gemini_config = profile.get("providers", {}).get("gemini_video", {})
    gemini_key_env = str(gemini_config.get("api_key_env", "GEMINI_API_KEY"))
    source_pdf_env = str(gemini_config.get("source_pdf_env", "DFT_STUDIO_SOURCE_PDF"))
    source_pdf_value = os.environ.get(source_pdf_env)
    source_pdf_path = Path(source_pdf_value).expanduser() if source_pdf_value else None
    source_record = load_json(DEFAULT_CATALOG).get("source_of_truth", {})
    expected_source_hash = source_record.get("sha256") if isinstance(source_record, dict) else None
    source_pdf_exists = bool(
        source_pdf_path
        and source_pdf_path.is_file()
        and source_pdf_path.suffix.lower() == ".pdf"
    )
    source_pdf_hash_matches = bool(
        source_pdf_exists
        and expected_source_hash
        and sha256_file(source_pdf_path) == expected_source_hash
    )
    checks["gemini_video"] = {
        "enabled": bool(gemini_config.get("enabled", False)),
        "required": bool(gemini_config.get("required", False)),
        "sdk_available": gemini_sdk_available,
        "api_key_env": gemini_key_env,
        "api_key_configured": bool(os.environ.get(gemini_key_env)),
        "source_pdf_env": source_pdf_env,
        "source_pdf_required": bool(gemini_config.get("source_pdf_required", False)),
        "source_pdf_exists": source_pdf_exists,
        "source_pdf_hash_matches_catalog": source_pdf_hash_matches,
        "model": gemini_config.get("model", "gemini-3.8-flash"),
        "media_processing": gemini_config.get("media_processing", "AGENTIC"),
        "fallback_media_processing": gemini_config.get("fallback_media_processing", "STATIC"),
    }
    for name in ("vbench", "dover"):
        provider = profile.get("providers", {}).get(name, {})
        checks[name] = {
            "enabled": bool(provider.get("enabled", False)),
            "configured": bool(
                provider.get("python") or provider.get("repo_dir") or name == "vbench"
            ),
        }
    print(json.dumps(checks, indent=2, ensure_ascii=False))
    missing = [name for name in ("ffmpeg", "ffprobe") if not checks[name]["available"]]
    gemini_missing = (
        checks["gemini_video"]["enabled"]
        and checks["gemini_video"]["required"]
        and not (
            checks["gemini_video"]["sdk_available"]
            and checks["gemini_video"]["api_key_configured"]
            and (
                not checks["gemini_video"]["source_pdf_required"]
                or checks["gemini_video"]["source_pdf_hash_matches_catalog"]
            )
        )
    )
    return 2 if missing or (args.strict and gemini_missing) else 0


def command_cleanup_videos(args: argparse.Namespace) -> int:
    report = cleanup_video_artifacts(
        args.root,
        apply=args.apply,
        manifest_path=args.manifest,
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


def command_retire_video(args: argparse.Namespace) -> int:
    entry = register_obsolete_video(
        args.root,
        args.video,
        reason=args.reason,
        approved_for_deletion=args.approve_deletion,
        manifest_path=args.manifest,
    )
    print(json.dumps(entry, indent=2, ensure_ascii=False))
    if not args.approve_deletion:
        print("Retirement is registered but not approved; no file was deleted.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dft-cinematic-qa",
        description="Per-shot media, motion, perceptual and cinematographic QA for DFT-STUDIO.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    evaluate = subparsers.add_parser(
        "evaluate",
        help="Run native QA and configured model providers.",
    )
    _add_video_arguments(evaluate)
    evaluate.add_argument("--review", type=Path, help="Completed CineTech review JSON.")
    evaluate.add_argument("--reference-video", type=Path, help="Reference video for optional VMAF.")
    evaluate.add_argument("--output-dir", type=Path)
    evaluate.set_defaults(func=command_evaluate)

    review = subparsers.add_parser(
        "prepare-review",
        help="Extract frames and build a seven-dimension review packet.",
    )
    _add_video_arguments(review)
    review.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "outputs" / "DFT_STUDIO_V3_FULL_FILM" / "qa" / "cinetech_review",
    )
    review.add_argument("--samples-per-shot", type=int, default=3)
    review.set_defaults(func=command_prepare_review)

    validate = subparsers.add_parser(
        "validate-review",
        help="Validate the completed per-shot review contract.",
    )
    validate.add_argument("--review", required=True, type=Path)
    validate.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG)
    validate.add_argument("--timing-mode", choices=("master", "preview"), default="master")
    validate.add_argument("--act", type=int, choices=range(1, 7))
    validate.add_argument("--profile", type=Path, default=DEFAULT_PREVIEW_PROFILE)
    validate.set_defaults(func=command_validate_review)

    cleanup = subparsers.add_parser(
        "cleanup-videos",
        help="Dry-run or apply hash-guarded cleanup of obsolete/duplicate generated MP4 files.",
    )
    cleanup.add_argument("--root", type=Path, default=DEFAULT_OUTPUT_ROOT)
    cleanup.add_argument("--manifest", type=Path)
    cleanup.add_argument(
        "--apply",
        action="store_true",
        help="Actually delete verified duplicates and individually approved obsolete MP4 files.",
    )
    cleanup.set_defaults(func=command_cleanup_videos)

    retire = subparsers.add_parser(
        "retire-video",
        help="Register one exact generated MP4 as obsolete; deletion approval is explicit.",
    )
    retire.add_argument("--root", type=Path, default=DEFAULT_OUTPUT_ROOT)
    retire.add_argument("--manifest", type=Path)
    retire.add_argument("--video", required=True, type=Path, help="Path relative to --root.")
    retire.add_argument("--reason", required=True)
    retire.add_argument(
        "--approve-deletion",
        action="store_true",
        help="Authorize deletion of this exact path and SHA-256, subject to revalidation.",
    )
    retire.set_defaults(func=command_retire_video)

    doctor = subparsers.add_parser("doctor", help="Inspect local and optional QA dependencies.")
    doctor.add_argument("--profile", type=Path, default=DEFAULT_PREVIEW_PROFILE)
    doctor.add_argument(
        "--strict",
        action="store_true",
        help="Return non-zero when required Gemini SDK, API key or source PDF is missing.",
    )
    doctor.set_defaults(func=command_doctor)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return int(args.func(args))
    except (OSError, ValueError, RuntimeError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
