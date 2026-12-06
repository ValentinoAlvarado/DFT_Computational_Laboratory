"""CineTechBench-aligned shot review packet and validated human/MLLM ingest.

This implements the seven-dimension review contract. It does not claim to run
the official CineTechBench dataset benchmark or its Gemini/MonST3R pipelines.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

DIMENSIONS = (
    "shot_scale",
    "shot_angle",
    "composition",
    "camera_movement",
    "lighting",
    "color",
    "focal_length",
)

DIMENSION_GUIDANCE = {
    "shot_scale": (
        "Does the scale of the subject support the mathematical idea "
        "and change of detail?"
    ),
    "shot_angle": "Is the viewing angle deliberate and mathematically legible?",
    "composition": (
        "Is visual hierarchy clear? Are geometry and equations separated, "
        "balanced and unobstructed?"
    ),
    "camera_movement": (
        "Is camera movement motivated, smooth and synchronized with "
        "the mathematical event?"
    ),
    "lighting": "Does contrast guide attention without crushing fine vector/LaTeX details?",
    "color": "Are colors semantically consistent and restrained rather than decorative?",
    "focal_length": (
        "Does framing preserve geometric relationships without distracting "
        "distortion or excessive zoom?"
    ),
}


def prepare_review_packet(
    video: Path,
    segments: list[dict[str, Any]],
    output_dir: Path,
    *,
    samples_per_shot: int = 3,
) -> Path:
    ffmpeg = "ffmpeg"
    output_dir.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, Any]] = []
    for segment in segments:
        start = float(segment["start_seconds"])
        duration = float(segment["duration_seconds"])
        samples = []
        for sample_index in range(samples_per_shot):
            fraction = (sample_index + 1) / (samples_per_shot + 1)
            timestamp = start + duration * fraction
            shot_token = segment["shot_id"].replace(".", "_")
            image_name = f"shot_{shot_token}_{sample_index + 1}.jpg"
            image = output_dir / "frames" / image_name
            image.parent.mkdir(parents=True, exist_ok=True)
            result = subprocess.run(
                [
                    ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
                    "-ss", f"{timestamp:.3f}", "-i", str(video),
                    "-frames:v", "1", "-vf", "scale=1280:-2",
                    "-q:v", "2", str(image),
                ],
                capture_output=True, text=True, check=False,
            )
            if result.returncode or not image.is_file():
                raise RuntimeError(
                    f"Could not extract CineTech review frame at {timestamp:.3f}s: "
                    f"{result.stderr.strip()}"
                )
            samples.append(
                {
                    "timestamp_seconds": round(timestamp, 3),
                    "image": image.as_posix(),
                }
            )
        records.append(
            {
                "shot_id": segment["shot_id"],
                "act_number": segment["act_number"],
                "scene_number": segment["scene_number"],
                "time_range_seconds": [
                    segment["start_seconds"], segment["end_seconds"]
                ],
                "visual_family": segment.get("visual_family"),
                "intended_visual": segment.get("visual_direction"),
                "intended_camera": segment.get("camera_direction"),
                "frames": samples,
                "dimensions": {
                    key: {
                        "score_1_to_5": None,
                        "confidence_1_to_5": None,
                        "evidence": "",
                        "timestamp_seconds": None,
                    }
                    for key in DIMENSIONS
                },
            }
        )
    packet = {
        "schema": "dft-studio-cinetech-review-v1",
        "reference": (
            "CineTechBench seven-dimension taxonomy; project review packet, "
            "not the official benchmark result"
        ),
        "video": str(video.resolve()),
        "sampling": {"frames_per_shot": samples_per_shot},
        "scoring": {
            "scale": "1 = unacceptable, 2 = weak, 3 = adequate, 4 = strong, 5 = excellent",
            "evidence_required": True,
            "timestamp_required": True,
        },
        "dimension_guidance": DIMENSION_GUIDANCE,
        "review_instructions": (
            "Review every shot independently. Score only visible evidence in the supplied frames. "
            "Do not infer camera motion from the intended direction: compare the frames. "
            "Cite at least one frame timestamp for each dimension. Leave a dimension unscored "
            "only when the evidence is genuinely not observable and explain why."
        ),
        "reviews": records,
    }
    destination = output_dir / "CINETECH_REVIEW_PACKET.json"
    destination.write_text(
        json.dumps(packet, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    prompt = [
        "# DFT-STUDIO — revisión cinematográfica por plano",
        "",
        "Usa los fotogramas indicados en el JSON. No inventes movimiento entre fotogramas.",
        "Puntúa de 1 a 5 cada dimensión CineTechBench y cita evidencia y timecode.",
        "",
    ]
    for record in records:
        prompt.extend(
            [
                f"## Plano {record['shot_id']}",
                f"- Intención visual: {record.get('intended_visual') or 'No especificada'}",
                f"- Intención de cámara: {record.get('intended_camera') or 'No especificada'}",
            ]
        )
        for frame in record["frames"]:
            prompt.append(f"- {frame['timestamp_seconds']:.3f}s: {frame['image']}")
        for key, description in DIMENSION_GUIDANCE.items():
            prompt.append(f"- {key}: {description}")
        prompt.append("")
    (output_dir / "CINETECH_REVIEW_PROMPT.md").write_text(
        "\n".join(prompt), encoding="utf-8"
    )
    return destination


def validate_review(data: dict[str, Any], expected_shot_ids: set[str]) -> dict[str, Any]:
    if data.get("schema") != "dft-studio-cinetech-review-v1":
        raise ValueError("Unsupported CineTech review schema.")
    reviews = data.get("reviews")
    if not isinstance(reviews, list):
        raise ValueError("Review packet must contain a 'reviews' list.")
    actual_ids = [str(item.get("shot_id")) for item in reviews]
    if len(actual_ids) != len(set(actual_ids)):
        raise ValueError("Duplicate shot_id in CineTech review.")
    missing = sorted(expected_shot_ids - set(actual_ids))
    extra = sorted(set(actual_ids) - expected_shot_ids)
    scored = 0
    score_values: list[int] = []
    problems: list[str] = []

    for item in reviews:
        shot_id = str(item.get("shot_id"))
        dimensions = item.get("dimensions", {})
        if not isinstance(dimensions, dict):
            problems.append(f"{shot_id}: dimensions must be an object")
            continue
        for dimension in DIMENSIONS:
            value = dimensions.get(dimension)
            if not isinstance(value, dict):
                problems.append(f"{shot_id}: missing {dimension}")
                continue
            score = value.get("score_1_to_5")
            confidence = value.get("confidence_1_to_5")
            evidence = value.get("evidence")
            timestamp = value.get("timestamp_seconds")
            if score is None:
                continue
            if not isinstance(score, int) or not 1 <= score <= 5:
                problems.append(f"{shot_id}/{dimension}: score_1_to_5 must be an integer 1..5")
                continue
            if not isinstance(confidence, int) or not 1 <= confidence <= 5:
                problems.append(f"{shot_id}/{dimension}: confidence_1_to_5 must be an integer 1..5")
                continue
            if not isinstance(evidence, str) or len(evidence.strip()) < 8:
                problems.append(
                    f"{shot_id}/{dimension}: evidence must contain at least 8 characters"
                )
                continue
            if not isinstance(timestamp, (int, float)):
                problems.append(f"{shot_id}/{dimension}: timestamp_seconds is required")
                continue
            low, high = item.get("time_range_seconds", [0, 0])
            if not float(low) <= float(timestamp) <= float(high):
                problems.append(f"{shot_id}/{dimension}: evidence timestamp is outside this shot")
                continue
            scored += 1
             score_values.append(score)

    expected_dimensions = len(expected_shot_ids) * len(DIMENSIONS)
    is_complete = (
        not missing
        and not extra
        and not problems
        and scored == expected_dimensions
    )
    mean_score = (
        round(sum(score_values) / len(score_values), 3) if score_values else None
    )
    return {
        "status": "PASS" if is_complete else "INCOMPLETE",
        "expected_shots": len(expected_shot_ids),
        "reviewed_shots": len(actual_ids) - len(missing),
        "missing_shot_ids": missing,
        "unexpected_shot_ids": extra,
        "scored_dimensions": scored,
        "expected_dimensions": expected_dimensions,
        "completion_ratio": round(scored / expected_dimensions, 4) if expected_dimensions else 1.0,
        "mean_score_1_to_5": mean_score,
        "problems": problems,
    }
