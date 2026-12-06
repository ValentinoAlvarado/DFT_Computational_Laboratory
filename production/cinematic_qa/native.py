"""Reference-free media integrity and optical-flow diagnostics."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any


class QAExecutionError(RuntimeError):
    """A required native QA operation could not be completed."""


def probe_video(video: Path) -> dict[str, Any]:
    executable = shutil.which("ffprobe")
    if not executable:
        raise QAExecutionError("ffprobe is required; add FFmpeg to PATH.")
    result = subprocess.run(
        [
            executable, "-v", "error", "-count_frames",
            "-select_streams", "v:0",
            "-show_entries",
            "stream=codec_name,width,height,avg_frame_rate,nb_read_frames,pix_fmt",
            "-show_entries", "format=duration,size",
            "-of", "json", str(video),
        ],
        capture_output=True, text=True, check=False,
    )
    if result.returncode:
        raise QAExecutionError(result.stderr.strip() or "ffprobe could not inspect the video.")
    try:
        data = json.loads(result.stdout)
        stream = data["streams"][0]
        return {
            "codec": stream.get("codec_name"),
            "width": int(stream["width"]),
            "height": int(stream["height"]),
            "fps": str(stream["avg_frame_rate"]),
            "frames": int(stream.get("nb_read_frames") or 0),
            "pixel_format": stream.get("pix_fmt"),
            "duration_seconds": float(data["format"]["duration"]),
            "size_bytes": int(data["format"]["size"]),
        }
    except (KeyError, IndexError, TypeError, ValueError, json.JSONDecodeError) as exc:
        raise QAExecutionError(f"Unexpected ffprobe response: {exc}") from exc


def decode_video(video: Path) -> dict[str, Any]:
    executable = shutil.which("ffmpeg")
    if not executable:
        raise QAExecutionError("ffmpeg is required; add FFmpeg to PATH.")
    result = subprocess.run(
        [executable, "-hide_banner", "-v", "error", "-i", str(video), "-f", "null", "-"],
        capture_output=True, text=True, check=False,
    )
    errors = [line.strip() for line in result.stderr.splitlines() if line.strip()]
    return {
        "status": "PASS" if result.returncode == 0 and not errors else "FAIL",
        "return_code": result.returncode,
        "errors": errors[:30],
    }


def _longest_run(flags: list[bool], interval_seconds: float) -> float:
    longest = current = 0
    for flag in flags:
        if flag:
            current += 1
            longest = max(longest, current)
        else:
            current = 0
    return round(longest * interval_seconds, 3)


def analyze_motion(
    video: Path,
    segments: list[dict[str, Any]],
    *,
    interval_seconds: float = 0.5,
    resize_width: int = 384,
    motion_pixel_threshold: float = 0.10,
    moving_pixel_ratio_threshold: float = 0.0004,
) -> dict[str, Any]:
    """Measure actual pixel motion per screenplay shot using dense optical flow.

    Metrics are diagnostic, not a universal aesthetic score. The frame is
    downscaled before analysis to keep the cost bounded on desktop CPUs.
    """
    try:
        import cv2
        import numpy as np
    except ImportError as exc:
        raise QAExecutionError(
            "OpenCV is required for motion QA. Install requirements/visual-engineering.txt "
            "into the existing project .venv."
        ) from exc

    capture = cv2.VideoCapture(str(video))
    if not capture.isOpened():
        raise QAExecutionError(f"OpenCV could not open {video}.")
    results: list[dict[str, Any]] = []
    try:
        for segment in segments:
            start = float(segment["start_seconds"])
            end = float(segment["end_seconds"])
            sample_times = []
            timestamp = start
            while timestamp < end - 0.025:
                sample_times.append(timestamp)
                timestamp += interval_seconds
            if not sample_times or sample_times[-1] < end - 0.025:
                sample_times.append(max(start, end - 0.025))

            previous = None
            static_flags: list[bool] = []
            active_ratios: list[float] = []
            p98_motion: list[float] = []
            frame_deltas: list[float] = []
            dark_frames = 0
            sharpness: list[float] = []
            sampled = 0

            for sample_time in sample_times:
                capture.set(cv2.CAP_PROP_POS_MSEC, sample_time * 1000.0)
                ok, frame = capture.read()
                if not ok or frame is None:
                    continue
                height, width = frame.shape[:2]
                target_height = max(1, round(height * resize_width / max(width, 1)))
                frame = cv2.resize(
                    frame,
                    (resize_width, target_height),
                    interpolation=cv2.INTER_AREA,
                )
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                sampled += 1

                # A truly blank frame has no bright foreground even at the 99.9th percentile.
                if float(np.percentile(gray, 99.9)) < 5.0:
                    dark_frames += 1
                sharpness.append(float(cv2.Laplacian(gray, cv2.CV_64F).var()))

                if previous is not None:
                    flow = cv2.calcOpticalFlowFarneback(
                        previous, gray, None, 0.5, 2, 15, 2, 5, 1.1, 0
                    )
                    magnitude = cv2.magnitude(flow[..., 0], flow[..., 1])
                    moving_ratio = float(np.mean(magnitude >= motion_pixel_threshold))
                    p98 = float(np.percentile(magnitude, 98.0))
                    delta = float(cv2.absdiff(previous, gray).mean())
                    is_static = (
                        moving_ratio < moving_pixel_ratio_threshold
                        and p98 < motion_pixel_threshold
                        and delta < 0.20
                    )
                    active_ratios.append(moving_ratio)
                    p98_motion.append(p98)
                    frame_deltas.append(delta)
                    static_flags.append(is_static)
                previous = gray

            pair_count = len(static_flags)
            active_count = sum(not flag for flag in static_flags)
            active_ratio = active_count / pair_count if pair_count else 0.0
            results.append(
                {
                    "shot_id": segment["shot_id"],
                    "start_seconds": start,
                    "end_seconds": end,
                    "sampled_frames": sampled,
                    "sampled_pairs": pair_count,
                    "active_interval_ratio": round(active_ratio, 5),
                    "static_interval_ratio": round(1.0 - active_ratio, 5) if pair_count else 1.0,
                    "longest_static_run_seconds": _longest_run(static_flags, interval_seconds),
                    "moving_pixel_ratio_mean": round(
                        float(np.mean(active_ratios)) if active_ratios else 0.0, 6
                    ),
                    "optical_flow_p98_mean_px": round(
                        float(np.mean(p98_motion)) if p98_motion else 0.0, 4
                    ),
                    "mean_frame_difference_luma": round(
                        float(np.mean(frame_deltas)) if frame_deltas else 0.0, 4
                    ),
                    "dark_frame_ratio": round(dark_frames / sampled, 5) if sampled else 1.0,
                    "laplacian_variance_mean": round(
                        float(np.mean(sharpness)) if sharpness else 0.0, 4
                    ),
                    "expected_motion": bool(segment.get("expected_motion", True)),
                }
            )
    finally:
        capture.release()

    status = (
        "PASS"
        if results and all(row["sampled_frames"] >= 2 for row in results)
        else "FAIL"
    )
    return {
        "status": status,
        "method": "OpenCV Farneback dense optical flow on downscaled grayscale samples",
        "sampling_interval_seconds": interval_seconds,
        "resize_width": resize_width,
        "shots": results,
    }


def evaluate_native_gate(
    media: dict[str, Any],
    decode: dict[str, Any],
    motion: dict[str, Any],
    thresholds: dict[str, Any],
) -> list[dict[str, Any]]:
    """Return hard-gate findings. Each finding has severity, code and evidence."""
    findings: list[dict[str, Any]] = []
    expected_width = int(thresholds.get("width", 1920))
    expected_height = int(thresholds.get("height", 1080))
    expected_fps = float(thresholds.get("fps", 60.0))
    try:
        measured_fps = float(media["fps"].split("/")[0]) / float(media["fps"].split("/")[1])
    except (ValueError, ZeroDivisionError, IndexError):
        measured_fps = 0.0

    if (media.get("width"), media.get("height")) != (expected_width, expected_height):
        findings.append({"severity": "ERROR", "code": "RESOLUTION_MISMATCH", "evidence": media})
    if abs(measured_fps - expected_fps) > float(thresholds.get("fps_tolerance", 0.01)):
        findings.append({"severity": "ERROR", "code": "FPS_MISMATCH", "evidence": media})
    if decode.get("status") != "PASS":
        findings.append({"severity": "ERROR", "code": "DECODE_FAILED", "evidence": decode})
    if motion.get("status") != "PASS":
        findings.append({"severity": "ERROR", "code": "MOTION_ANALYSIS_FAILED", "evidence": motion})

    min_active = float(thresholds.get("minimum_active_interval_ratio", 0.30))
    max_freeze = float(thresholds.get("maximum_static_run_seconds", 2.0))
    max_dark = float(thresholds.get("maximum_dark_frame_ratio", 0.05))
    for row in motion.get("shots", []):
        shot_id = row["shot_id"]
        if row.get("expected_motion", True):
            if row["active_interval_ratio"] < min_active:
                findings.append(
                    {
                        "severity": "ERROR",
                        "code": "INSUFFICIENT_MOTION",
                        "shot_id": shot_id,
                        "evidence": {
                            "active_interval_ratio": row["active_interval_ratio"],
                            "required": min_active,
                        },
                    }
                )
            if row["longest_static_run_seconds"] > max_freeze:
                findings.append(
                    {
                        "severity": "ERROR",
                        "code": "LONG_STATIC_HOLD",
                        "shot_id": shot_id,
                        "evidence": {
                            "longest_static_run_seconds": row["longest_static_run_seconds"],
                            "maximum": max_freeze,
                        },
                    }
                )
        if row["dark_frame_ratio"] > max_dark:
            findings.append(
                {
                    "severity": "WARNING",
                    "code": "DARK_OR_BLANK_FRAMES",
                    "shot_id": shot_id,
                    "evidence": {
                        "dark_frame_ratio": row["dark_frame_ratio"],
                        "maximum": max_dark,
                    },
                }
            )
    return findings
