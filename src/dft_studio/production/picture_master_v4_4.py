from __future__ import annotations

import argparse
import csv
import json
import math
import subprocess
from pathlib import Path
from typing import Any

FPS = 60
SHOT_SECONDS = 2736
DEMONSTRATION_SECONDS = 240
TRANSITION_SECONDS = 120
PROGRAMME_SECONDS = 3096
PROGRAMME_FRAMES = PROGRAMME_SECONDS * FPS
EXPECTED_SHOTS = 52

DEMO_SCENES = {
    "DEMO-01": "SC01",
    "DEMO-02": "SC06",
    "DEMO-03": "SC08",
    "DEMO-04": "SC11",
    "DEMO-05": "SC07",
}


class PictureMasterError(RuntimeError):
    """Raised when the provisional picture-only master cannot be assembled safely."""


def _read_json(path: Path, label: str) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PictureMasterError(f"Could not read {label}: {path}") from exc
    if not isinstance(value, dict):
        raise PictureMasterError(f"{label} must contain a JSON object.")
    return value


def _read_csv(path: Path, label: str) -> list[dict[str, str]]:
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))
    except OSError as exc:
        raise PictureMasterError(f"Could not read {label}: {path}") from exc
    return rows


def _unique_inventory(
    rows: list[dict[str, str]],
    *,
    id_field: str,
    label: str,
) -> dict[str, dict[str, str]]:
    result: dict[str, dict[str, str]] = {}
    for row in rows:
        key = (row.get(id_field) or "").strip()
        if not key or key in result:
            raise PictureMasterError(f"{label} IDs must be non-empty and unique.")
        if (row.get("status") or "RENDERED").strip() not in {"RENDERED", "SUCCESS"}:
            raise PictureMasterError(f"{label} {key} is not marked RENDERED.")
        result[key] = row
    return result


def build_picture_edl(
    timing_manifest: dict[str, Any],
    timeline: dict[str, Any],
    interlude_manifest: dict[str, Any],
    shot_inventory: dict[str, dict[str, str]],
    interlude_inventory: dict[str, dict[str, str]],
) -> dict[str, Any]:
    """Build a frame-exact provisional 51:36 picture EDL without implying audio approval."""
    if timing_manifest.get("fps") != FPS:
        raise PictureMasterError("Shot timing manifest must use 60 fps.")
    if timing_manifest.get("approval_status") != (
        "NOT_APPROVED_REQUIRES_RECORDED_AUDIO_AND_EDL"
    ):
        raise PictureMasterError("Shot timing manifest is missing its provisional status.")
    if timing_manifest.get("target_shot_duration_seconds") != SHOT_SECONDS:
        raise PictureMasterError("Shot timing must allocate 45:36.")
    if timing_manifest.get("target_shot_frames") != SHOT_SECONDS * FPS:
        raise PictureMasterError("Shot timing must allocate exactly 164,160 frames.")

    timeline_shots = timeline.get("shots")
    timed_shots = timing_manifest.get("shots")
    if (
        not isinstance(timeline_shots, list)
        or len(timeline_shots) != EXPECTED_SHOTS
        or not isinstance(timed_shots, list)
        or len(timed_shots) != EXPECTED_SHOTS
    ):
        raise PictureMasterError("The picture EDL requires exactly 52 canonical shots.")

    timeline_ids = [item.get("shot_id") for item in timeline_shots]
    timing_ids = [item.get("shot_id") for item in timed_shots]
    if timeline_ids != timing_ids or len(set(timeline_ids)) != EXPECTED_SHOTS:
        raise PictureMasterError("Timeline and render timing shot order do not match.")

    shot_by_id = {item["shot_id"]: item for item in timed_shots}
    if set(shot_inventory) != set(timeline_ids):
        missing = sorted(set(timeline_ids) - set(shot_inventory))
        extra = sorted(set(shot_inventory) - set(timeline_ids))
        raise PictureMasterError(
            f"Shot inventory coverage mismatch. Missing={missing}; extra={extra}."
        )

    assets = interlude_manifest.get("assets")
    if not isinstance(assets, list) or len(assets) != 17:
        raise PictureMasterError("The interlude manifest must contain 17 assets.")
    interlude_by_id = {item.get("segment_id"): item for item in assets}
    if len(interlude_by_id) != 17 or None in interlude_by_id:
        raise PictureMasterError("Interlude segment IDs must be unique and non-empty.")
    if set(interlude_inventory) != set(interlude_by_id):
        missing = sorted(set(interlude_by_id) - set(interlude_inventory))
        extra = sorted(set(interlude_inventory) - set(interlude_by_id))
        raise PictureMasterError(
            f"Interlude inventory coverage mismatch. Missing={missing}; extra={extra}."
        )

    demos = {
        key: value
        for key, value in interlude_by_id.items()
        if value.get("kind") == "demonstration"
    }
    transitions = {
        key: value
        for key, value in interlude_by_id.items()
        if value.get("kind") == "transition"
    }
    if len(demos) != 5 or len(transitions) != 12:
        raise PictureMasterError("The interlude budget must be five demos and twelve transitions.")
    if set(demos) != set(DEMO_SCENES):
        raise PictureMasterError("Demonstration IDs do not match the approved design manifest.")
    if set(transitions) != {f"TRANSITION-{i:02d}" for i in range(1, 13)}:
        raise PictureMasterError("Transition IDs must cover TRANSITION-01 through -12.")

    for segment_id, expected in demos.items():
        if not math.isclose(float(expected["duration_seconds"]), 48.0, abs_tol=1e-9):
            raise PictureMasterError(f"{segment_id} must be 48 seconds.")
    for segment_id, expected in transitions.items():
        if not math.isclose(float(expected["duration_seconds"]), 10.0, abs_tol=1e-9):
            raise PictureMasterError(f"{segment_id} must be 10 seconds.")

    demos_by_scene: dict[str, list[str]] = {}
    for demo_id, scene_id in DEMO_SCENES.items():
        demos_by_scene.setdefault(scene_id, []).append(demo_id)

    transition_for_scene = {
        f"SC{i:02d}": f"TRANSITION-{i:02d}" for i in range(1, 13)
    }
    timing_factor = float(timing_manifest.get("normalization_factor", 0.0))
    if not math.isfinite(timing_factor) or timing_factor <= 0:
        raise PictureMasterError("The shot normalization factor is invalid.")

    segments: list[dict[str, Any]] = []
    cursor_frames = 0
    shot_frames = 0
    demo_frames = 0
    transition_frames = 0

    def append_segment(
        *,
        segment_id: str,
        kind: str,
        scene_id: str,
        duration_frames: int,
        picture_file: str,
        timing_source: str,
        shot_id: str | None = None,
        manim_class: str | None = None,
    ) -> None:
        nonlocal cursor_frames, shot_frames, demo_frames, transition_frames
        if duration_frames <= 0:
            raise PictureMasterError(f"{segment_id} has a non-positive frame budget.")
        duration_seconds = duration_frames / FPS
        item: dict[str, Any] = {
            "segment_id": segment_id,
            "kind": kind,
            "scene_id": scene_id,
            "start_frame": cursor_frames,
            "start_seconds": cursor_frames / FPS,
            "duration_frames": duration_frames,
            "duration_seconds": duration_seconds,
            "picture_in_seconds": 0.0,
            "picture_file": picture_file,
            "picture_fit_mode": "strict",
            "timing_source": timing_source,
        }
        if shot_id:
            item["shot_id"] = shot_id
        if manim_class:
            item["manim_class"] = manim_class
        segments.append(item)
        cursor_frames += duration_frames
        if kind == "shot":
            shot_frames += duration_frames
        elif kind == "demonstration":
            demo_frames += duration_frames
        elif kind == "transition":
            transition_frames += duration_frames

    for scene_index in range(1, 13):
        scene_id = f"SC{scene_index:02d}"
        scene_shots = [item for item in timeline_shots if item.get("scene_id") == scene_id]
        for shot in scene_shots:
            shot_id = str(shot["shot_id"])
            timing = shot_by_id[shot_id]
            inventory = shot_inventory[shot_id]
            try:
                frames = int(timing["target_frames"])
            except (KeyError, TypeError, ValueError) as exc:
                raise PictureMasterError(f"Invalid target frame count for {shot_id}.") from exc
            if frames <= 0:
                raise PictureMasterError(f"{shot_id} has a non-positive frame budget.")
            append_segment(
                segment_id=f"SHOT-{shot_id}",
                kind="shot",
                scene_id=scene_id,
                duration_frames=frames,
                picture_file=inventory.get("path", ""),
                timing_source="PROVISIONAL_NORMALIZED_TEXT_ESTIMATES",
                shot_id=shot_id,
                manim_class=str(shot.get("manim_class", "")),
            )

        for demo_id in demos_by_scene.get(scene_id, []):
            spec = demos[demo_id]
            inventory = interlude_inventory[demo_id]
            append_segment(
                segment_id=demo_id,
                kind="demonstration",
                scene_id=scene_id,
                duration_frames=round(float(spec["duration_seconds"]) * FPS),
                picture_file=inventory.get("path", ""),
                timing_source="PROVISIONAL_DESIGN_BUDGET",
                manim_class=str(spec.get("class_name", "")),
            )

        transition_id = transition_for_scene[scene_id]
        transition_spec = transitions[transition_id]
        transition_inventory = interlude_inventory[transition_id]
        append_segment(
            segment_id=transition_id,
            kind="transition",
            scene_id=scene_id,
            duration_frames=round(float(transition_spec["duration_seconds"]) * FPS),
            picture_file=transition_inventory.get("path", ""),
            timing_source="PROVISIONAL_TRANSITION_BUDGET",
            manim_class=str(transition_spec.get("class_name", "")),
        )

    if shot_frames != SHOT_SECONDS * FPS:
        raise PictureMasterError("Shot frames do not conserve 45:36.")
    if demo_frames != DEMONSTRATION_SECONDS * FPS:
        raise PictureMasterError("Demonstration frames do not conserve 04:00.")
    if transition_frames != TRANSITION_SECONDS * FPS:
        raise PictureMasterError("Transition frames do not conserve 02:00.")
    if cursor_frames != PROGRAMME_FRAMES or len(segments) != 69:
        raise PictureMasterError("The picture EDL does not conserve the 51:36 / 69-segment budget.")

    return {
        "schema_version": "1.0.0-provisional-picture",
        "project": "DFT-STUDIO V4.4 — EL ESPECTRO Y EL PLANO COMPLEJO",
        "status": "PROVISIONAL_PICTURE_MASTER_NOT_AUDIO_LOCKED",
        "approved": False,
        "programme_target_seconds": PROGRAMME_SECONDS,
        "programme_target_frames": PROGRAMME_FRAMES,
        "programme_target_timecode": "51:36",
        "frame_rate": FPS,
        "resolution": {"width": 1920, "height": 1080},
        "timing_basis": {
            "shot_timing": timing_manifest["timing_basis"],
            "shot_normalization_factor": timing_factor,
            "voiceover_measurements_available": False,
            "official_script_words": 6384,
            "extracted_per_shot_words": 6414,
            "word_count_discrepancy": 30,
            "demonstration_placement_status": "PROVISIONAL_DESIGN",
            "transition_placement_status": "PROVISIONAL_DESIGN",
            "note": (
                "This EDL assembles a frame-exact picture-only programme. "
                "It does not approve the narration timing, resolve the 30-word source "
                "discrepancy, or certify the final audio mix."
            ),
        },
        "totals": {
            "shot_frames": shot_frames,
            "shot_seconds": shot_frames / FPS,
            "demonstration_frames": demo_frames,
            "demonstration_seconds": demo_frames / FPS,
            "transition_frames": transition_frames,
            "transition_seconds": transition_frames / FPS,
            "programme_frames": cursor_frames,
            "programme_seconds": cursor_frames / FPS,
            "segment_count": len(segments),
        },
        "voiceover_included": False,
        "audio_included": False,
        "programme_segments": segments,
    }



def load_provisional_picture_scene_durations(
    edl_path: Path,
    *,
    timeline_path: Path = Path("production/manifests/timeline_v4_4_draft.json"),
) -> dict[str, float]:
    """Load only the explicitly provisional 51:36 picture schedule for sound design.

    This loader is deliberately separate from load_approved_scene_durations:
    a picture-only schedule must never be mistaken for measured narration timing.
    """
    edl = _read_json(edl_path, "provisional picture EDL")
    if edl.get("approved") is not False:
        raise PictureMasterError("A provisional picture EDL must remain approved=false.")
    if edl.get("status") != "PROVISIONAL_PICTURE_MASTER_NOT_AUDIO_LOCKED":
        raise PictureMasterError("The EDL is not the expected provisional picture schedule.")
    if (
        edl.get("programme_target_seconds") != PROGRAMME_SECONDS
        or edl.get("programme_target_frames") != PROGRAMME_FRAMES
        or edl.get("frame_rate") != FPS
    ):
        raise PictureMasterError("The provisional picture EDL must target 51:36 at 60 fps.")

    timeline = _read_json(timeline_path, "canonical V4.4 timeline")
    expected_shots = [
        (item.get("shot_id"), item.get("scene_id"))
        for item in timeline.get("shots", [])
    ]
    if len(expected_shots) != EXPECTED_SHOTS:
        raise PictureMasterError("The canonical timeline must contain exactly 52 shots.")

    segments = edl.get("programme_segments")
    if not isinstance(segments, list) or len(segments) != 69:
        raise PictureMasterError("The provisional picture EDL must contain 69 segments.")

    actual_shots = [
        (item.get("shot_id"), item.get("scene_id"))
        for item in segments
        if item.get("kind") == "shot"
    ]
    if actual_shots != expected_shots:
        raise PictureMasterError("Picture EDL shots do not match the canonical 52-shot order.")

    scene_ids = tuple(f"SC{index:02d}" for index in range(1, 13))
    scene_frames = {scene_id: 0 for scene_id in scene_ids}
    totals = {"shot": 0, "demonstration": 0, "transition": 0}
    transition_scenes: set[str] = set()
    segment_ids: set[str] = set()
    cursor_frames = 0
    last_scene_order = 0
    last_kind_rank = -1

    for segment in segments:
        segment_id = segment.get("segment_id")
        kind = segment.get("kind")
        scene_id = segment.get("scene_id")
        start_frame = segment.get("start_frame")
        duration_frames = segment.get("duration_frames")
        start_seconds = segment.get("start_seconds")
        duration_seconds = segment.get("duration_seconds")

        if not isinstance(segment_id, str) or not segment_id or segment_id in segment_ids:
            raise PictureMasterError("Picture EDL segment IDs must be unique and non-empty.")
        segment_ids.add(segment_id)
        if kind not in totals or scene_id not in scene_frames:
            raise PictureMasterError(f"{segment_id} has an unsupported kind or scene.")
        if (
            not isinstance(start_frame, int)
            or isinstance(start_frame, bool)
            or not isinstance(duration_frames, int)
            or isinstance(duration_frames, bool)
            or duration_frames <= 0
        ):
            raise PictureMasterError(f"{segment_id} must use positive integer frame values.")
        if start_frame != cursor_frames:
            raise PictureMasterError(
                f"{segment_id} has a frame gap/overlap at {start_frame}; expected {cursor_frames}."
            )
        if (
            not isinstance(start_seconds, (int, float))
            or isinstance(start_seconds, bool)
            or not math.isclose(float(start_seconds), cursor_frames / FPS, abs_tol=1e-9)
            or not isinstance(duration_seconds, (int, float))
            or isinstance(duration_seconds, bool)
            or not math.isclose(
                float(duration_seconds), duration_frames / FPS, abs_tol=1e-9
            )
        ):
            raise PictureMasterError(f"{segment_id} seconds and frame timing disagree.")

        scene_order = int(scene_id[2:])
        if scene_order < last_scene_order or scene_order > last_scene_order + 1:
            raise PictureMasterError("Picture EDL scenes must be contiguous and in order.")
        if scene_order != last_scene_order:
            last_scene_order = scene_order
            last_kind_rank = -1
        kind_rank = {"shot": 0, "demonstration": 1, "transition": 2}[kind]
        if kind_rank < last_kind_rank:
            raise PictureMasterError(
                f"{segment_id} is out of order; transitions must close each scene."
            )
        last_kind_rank = kind_rank

        if kind == "transition":
            if scene_id in transition_scenes:
                raise PictureMasterError(f"{scene_id} has duplicate transitions.")
            if duration_frames != 10 * FPS:
                raise PictureMasterError(f"{segment_id} must have a 10-second budget.")
            transition_scenes.add(scene_id)
        elif kind == "demonstration":
            if duration_frames != 48 * FPS:
                raise PictureMasterError(f"{segment_id} must have a 48-second budget.")

        scene_frames[scene_id] += duration_frames
        totals[kind] += duration_frames
        cursor_frames += duration_frames

    if transition_scenes != set(scene_ids):
        raise PictureMasterError("Every scene must close with exactly one transition.")
    if (
        sum(1 for item in segments if item["kind"] == "demonstration") != 5
        or sum(1 for item in segments if item["kind"] == "transition") != 12
    ):
        raise PictureMasterError("The picture EDL must contain five demos and twelve transitions.")
    if totals != {
        "shot": SHOT_SECONDS * FPS,
        "demonstration": DEMONSTRATION_SECONDS * FPS,
        "transition": TRANSITION_SECONDS * FPS,
    }:
        raise PictureMasterError("Provisional picture EDL budgets do not conserve 51:36.")
    if cursor_frames != PROGRAMME_FRAMES:
        raise PictureMasterError("Provisional picture EDL does not total 185,760 frames.")

    return {
        scene_id: scene_frames[scene_id] / FPS
        for scene_id in scene_ids
    }


def probe_video(
    path: Path,
    *,
    ffprobe: str = "ffprobe",
) -> dict[str, Any]:
    if not path.is_file():
        raise PictureMasterError(f"Picture asset does not exist: {path}")
    command = [
        ffprobe,
        "-v",
        "error",
        "-show_entries",
        "stream=codec_type,width,height,r_frame_rate:format=duration",
        "-of",
        "json",
        str(path),
    ]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode:
        raise PictureMasterError(
            f"ffprobe failed for {path}: {result.stderr.strip()}"
        )
    try:
        payload = json.loads(result.stdout)
        duration = float(payload["format"]["duration"])
        video = next(
            stream
            for stream in payload["streams"]
            if stream.get("codec_type") == "video"
        )
    except (KeyError, TypeError, ValueError, StopIteration, json.JSONDecodeError) as exc:
        raise PictureMasterError(f"Could not parse video metadata: {path}") from exc
    return {"duration_seconds": duration, "video": video}


def validate_picture_assets(
    edl: dict[str, Any],
    *,
    ffprobe: str = "ffprobe",
) -> None:
    for segment in edl["programme_segments"]:
        path = Path(segment["picture_file"])
        probe = probe_video(path, ffprobe=ffprobe)
        video = probe["video"]
        if (video.get("width"), video.get("height")) != (1920, 1080):
            raise PictureMasterError(f"{segment['segment_id']} is not 1920x1080.")
        if video.get("r_frame_rate") != "60/1":
            raise PictureMasterError(f"{segment['segment_id']} is not 60 fps.")
        target = float(segment["duration_seconds"])
        if abs(probe["duration_seconds"] - target) > (1.0 / FPS) + 0.001:
            raise PictureMasterError(
                f"{segment['segment_id']} renders {probe['duration_seconds']:.3f}s; "
                f"target is {target:.3f}s. Short clips are never looped or frozen."
            )


def assemble_picture_master(
    edl: dict[str, Any],
    *,
    output_dir: Path,
    ffmpeg: str = "ffmpeg",
    ffprobe: str = "ffprobe",
) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    validate_picture_assets(edl, ffprobe=ffprobe)

    edl_path = output_dir / "provisional_picture_edl.json"
    edl_path.write_text(
        json.dumps(edl, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    concat_path = output_dir / "picture_concat.txt"
    concat_lines = []
    for segment in edl["programme_segments"]:
        path = str(Path(segment["picture_file"]).resolve()).replace("\\", "/")
        escaped = path.replace("'", "'\\''")
        concat_lines.append(f"file '{escaped}'")
    concat_path.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")

    output_path = output_dir / "DFT_STUDIO_V4_4_PICTURE_MASTER.mp4"
    command = [
        ffmpeg,
        "-hide_banner",
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(concat_path),
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        "slow",
        "-crf",
        "18",
        "-pix_fmt",
        "yuv420p",
        "-r",
        str(FPS),
        "-video_track_timescale",
        "60000",
        "-movflags",
        "+faststart",
        "-t",
        str(PROGRAMME_SECONDS),
        str(output_path),
    ]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode:
        raise PictureMasterError(
            f"FFmpeg picture assembly failed: {result.stderr.strip()}"
        )

    master_probe = probe_video(output_path, ffprobe=ffprobe)
    if (
        (master_probe["video"].get("width"), master_probe["video"].get("height"))
        != (1920, 1080)
        or master_probe["video"].get("r_frame_rate") != "60/1"
        or abs(master_probe["duration_seconds"] - PROGRAMME_SECONDS) > (1.0 / FPS) + 0.001
    ):
        raise PictureMasterError(
            "Picture master failed the 51:36, 1920x1080, 60 fps acceptance gate."
        )

    manifest = {
        "schema_version": "1.0.0-provisional-picture",
        "project": "DFT-STUDIO V4.4",
        "status": "PICTURE_MASTER_COMPLETE_AUDIO_NOT_INCLUDED",
        "output_file": str(output_path.resolve()),
        "programme_duration_seconds": master_probe["duration_seconds"],
        "programme_duration_timecode": "00:51:36",
        "frame_rate": FPS,
        "resolution": "1920x1080",
        "segments": edl["totals"]["segment_count"],
        "voiceover_included": False,
        "soundtrack_included": False,
        "source_timing_status": "PROVISIONAL_UNTIL_RECORDED_VOICEOVERS_AND_APPROVED_EDL",
        "notes": [
            (
                "All 52 shots, five 48-second demonstrations, and twelve 10-second "
                "transitions are present."
            ),
            "No clip is looped, frozen, or stretched to fill a short source.",
            "The EDL is a provisional picture schedule, not final audio approval.",
        ],
    }
    (output_dir / "picture_master_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Assemble the complete frame-exact V4.4 picture-only feature master."
    )
    parser.add_argument(
        "--timing-manifest",
        type=Path,
        default=Path("outputs/v4_4_full_production/shot_timing_manifest.json"),
    )
    parser.add_argument(
        "--timeline",
        type=Path,
        default=Path("production/manifests/timeline_v4_4_draft.json"),
    )
    parser.add_argument(
        "--interlude-manifest",
        type=Path,
        default=Path("production/manifests/interlude_manifest_v4_4.json"),
    )
    parser.add_argument(
        "--shot-inventory",
        type=Path,
        default=Path("outputs/v4_4_full_production/render_inventory.csv"),
    )
    parser.add_argument(
        "--interlude-inventory",
        type=Path,
        default=Path("outputs/v4_4_full_production/interludes/interlude_inventory.csv"),
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs/v4_4_full_production/picture_master"),
    )
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--ffprobe", default="ffprobe")
    args = parser.parse_args()

    shot_inventory = _unique_inventory(
        _read_csv(args.shot_inventory, "shot render inventory"),
        id_field="shot_id",
        label="Shot inventory",
    )
    interlude_inventory = _unique_inventory(
        _read_csv(args.interlude_inventory, "interlude render inventory"),
        id_field="segment_id",
        label="Interlude inventory",
    )
    edl = build_picture_edl(
        _read_json(args.timing_manifest, "shot timing manifest"),
        _read_json(args.timeline, "V4.4 timeline"),
        _read_json(args.interlude_manifest, "interlude manifest"),
        shot_inventory,
        interlude_inventory,
    )
    manifest = assemble_picture_master(
        edl,
        output_dir=args.output_dir,
        ffmpeg=args.ffmpeg,
        ffprobe=args.ffprobe,
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
