from __future__ import annotations

import json

from dft_studio.production.picture_master_v4_4 import (
    PROGRAMME_FRAMES,
    PictureMasterError,
    build_picture_edl,
    load_provisional_picture_scene_durations,
)


def _fixtures() -> tuple[dict, dict, dict, dict, dict]:
    timeline_shots = []
    timed_shots = []
    shot_inventory = {}
    per_scene = 164_160 // 52
    remainder = 164_160 - per_scene * 52
    shot_index = 0
    for scene_number, count in enumerate((4, 5, 4, 3, 3, 6, 4, 4, 6, 6, 4, 3), start=1):
        for local_index in range(count):
            index = shot_index
            shot_index += 1
            shot_id = f"M{scene_number}.{local_index + 1}"
            scene_id = f"SC{scene_number:02d}"
            timeline_shots.append(
                {"shot_id": shot_id, "scene_id": scene_id, "manim_class": f"Scene{index}"}
            )
            frames = per_scene + (1 if index < remainder else 0)
            timed_shots.append(
                {
                    "shot_id": shot_id,
                    "scene_id": scene_id,
                    "manim_class": f"Scene{index}",
                    "target_frames": frames,
                    "target_duration_seconds": frames / 60,
                }
            )
            shot_inventory[shot_id] = {
                "path": f"shots/{shot_id}.mp4",
                "status": "RENDERED",
            }

    interlude_assets = []
    interlude_inventory = {}
    demos = [
        ("DEMO-01", "D01FourierPartialSums", "demonstration", 48.0),
        ("DEMO-02", "D02FftButterfly", "demonstration", 48.0),
        ("DEMO-03", "D03PoleCrossing", "demonstration", 48.0),
        ("DEMO-04", "D04DispersiveWavePacket", "demonstration", 48.0),
        ("DEMO-05", "D05ProgressiveReconstruction", "demonstration", 48.0),
    ]
    transitions = [
        (f"TRANSITION-{index:02d}", f"T{index:02d}Bridge", "transition", 10.0)
        for index in range(1, 13)
    ]
    for segment_id, class_name, kind, duration in demos + transitions:
        interlude_assets.append(
            {
                "segment_id": segment_id,
                "class_name": class_name,
                "kind": kind,
                "duration_seconds": duration,
            }
        )
        interlude_inventory[segment_id] = {
            "path": f"interludes/{segment_id}.mp4",
            "status": "RENDERED",
        }

    timing = {
        "fps": 60,
        "target_shot_duration_seconds": 2736,
        "target_shot_frames": 164_160,
        "normalization_factor": 0.995,
        "timing_basis": "PROVISIONAL_NORMALIZED_TEXT_ESTIMATES",
        "approval_status": "NOT_APPROVED_REQUIRES_RECORDED_AUDIO_AND_EDL",
        "shots": timed_shots,
    }
    return (
        timing,
        {"shots": timeline_shots},
        {"assets": interlude_assets},
        shot_inventory,
        interlude_inventory,
    )


def test_picture_edl_conserves_the_full_51_36_frame_budget() -> None:
    timing, timeline, interludes, shot_inventory, interlude_inventory = _fixtures()
    edl = build_picture_edl(
        timing, timeline, interludes, shot_inventory, interlude_inventory
    )

    assert edl["approved"] is False
    assert edl["status"] == "PROVISIONAL_PICTURE_MASTER_NOT_AUDIO_LOCKED"
    assert edl["programme_target_frames"] == PROGRAMME_FRAMES == 185_760
    assert edl["totals"] == {
        "shot_frames": 164_160,
        "shot_seconds": 2736,
        "demonstration_frames": 14_400,
        "demonstration_seconds": 240,
        "transition_frames": 7_200,
        "transition_seconds": 120,
        "programme_frames": 185_760,
        "programme_seconds": 3096,
        "segment_count": 69,
    }
    assert len(edl["programme_segments"]) == 69
    assert edl["programme_segments"][0]["start_frame"] == 0
    assert edl["programme_segments"][-1]["start_frame"] + (
        edl["programme_segments"][-1]["duration_frames"]
    ) == PROGRAMME_FRAMES


def test_picture_edl_places_demos_before_each_scene_transition() -> None:
    timing, timeline, interludes, shot_inventory, interlude_inventory = _fixtures()
    edl = build_picture_edl(
        timing, timeline, interludes, shot_inventory, interlude_inventory
    )
    segments = edl["programme_segments"]
    for index in range(1, 13):
        scene_id = f"SC{index:02d}"
        scene = [segment for segment in segments if segment["scene_id"] == scene_id]
        assert scene[-1]["kind"] == "transition"
        assert len([x for x in scene if x["kind"] == "transition"]) == 1
        kinds = [x["kind"] for x in scene]
        assert kinds == sorted(kinds, key={"shot": 0, "demonstration": 1, "transition": 2}.get)


def test_picture_edl_rejects_missing_render_inventory() -> None:
    timing, timeline, interludes, shot_inventory, interlude_inventory = _fixtures()
    del shot_inventory["M1.1"]
    try:
        build_picture_edl(
            timing, timeline, interludes, shot_inventory, interlude_inventory
        )
    except PictureMasterError as exc:
        assert "inventory coverage mismatch" in str(exc).lower()
    else:
        raise AssertionError("Missing shot render must be rejected.")



def test_provisional_picture_edl_provides_twelve_scene_audio_budgets(tmp_path) -> None:
    timing, timeline, interludes, shot_inventory, interlude_inventory = _fixtures()
    edl = build_picture_edl(
        timing, timeline, interludes, shot_inventory, interlude_inventory
    )
    edl_path = tmp_path / "provisional_picture_edl.json"
    timeline_path = tmp_path / "timeline.json"
    edl_path.write_text(json.dumps(edl), encoding="utf-8")
    timeline_path.write_text(json.dumps(timeline), encoding="utf-8")

    durations = load_provisional_picture_scene_durations(
        edl_path,
        timeline_path=timeline_path,
    )

    assert tuple(durations) == tuple(f"SC{i:02d}" for i in range(1, 13))
    assert sum(durations.values()) == 3096.0
    assert all(duration > 0 for duration in durations.values())


def test_provisional_picture_edl_cannot_be_marked_approved(tmp_path) -> None:
    timing, timeline, interludes, shot_inventory, interlude_inventory = _fixtures()
    edl = build_picture_edl(
        timing, timeline, interludes, shot_inventory, interlude_inventory
    )
    edl["approved"] = True
    edl_path = tmp_path / "invalid_picture_edl.json"
    timeline_path = tmp_path / "timeline.json"
    edl_path.write_text(json.dumps(edl), encoding="utf-8")
    timeline_path.write_text(json.dumps(timeline), encoding="utf-8")

    try:
        load_provisional_picture_scene_durations(edl_path, timeline_path=timeline_path)
    except PictureMasterError as exc:
        assert "approved=false" in str(exc)
    else:
        raise AssertionError("A provisional EDL must never enter the approved path.")
