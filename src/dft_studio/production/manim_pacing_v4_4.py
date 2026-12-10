from __future__ import annotations

import os
from functools import wraps
from typing import Any

from manim import (
    Dot,
    Indicate,
    Line,
    MovingCameraScene,
    ValueTracker,
    always_redraw,
    linear,
)

FPS = 60
FOCUS_COLOR = "#45C8DF"
FOCUS_LIMIT = 7
MIN_FOCUS_WIDTH = 0.45
MIN_FOCUS_HEIGHT = 0.18


def _focus_targets(scene: MovingCameraScene) -> list[Any]:
    """Collect visible mathematical groups in the order they appear on screen."""
    camera_frame = scene.camera.frame
    frame_center = camera_frame.get_center()
    half_width = camera_frame.width / 2
    half_height = camera_frame.height / 2
    candidates: list[Any] = []
    seen: set[int] = set()

    def visit(mobject: Any, depth: int) -> None:
        identity = id(mobject)
        if identity in seen:
            return
        seen.add(identity)
        children = getattr(mobject, "submobjects", ())
        if children and depth < 2 and len(children) <= 80:
            for child in children:
                visit(child, depth + 1)
            return
        try:
            width = float(mobject.get_width())
            height = float(mobject.get_height())
            center = mobject.get_center()
        except Exception:
            return
        if width < MIN_FOCUS_WIDTH or height < MIN_FOCUS_HEIGHT:
            return
        if abs(float(center[0] - frame_center[0])) > half_width * 0.96:
            return
        if abs(float(center[1] - frame_center[1])) > half_height * 0.88:
            return
        candidates.append(mobject)

    for item in list(scene.mobjects):
        visit(item, 0)
    if len(candidates) <= FOCUS_LIMIT:
        return candidates
    indices = [
        round(index * (len(candidates) - 1) / (FOCUS_LIMIT - 1))
        for index in range(FOCUS_LIMIT)
    ]
    return [candidates[index] for index in indices]


def _extend_scene_to_target(scene: MovingCameraScene, class_name: str) -> None:
    raw_target = os.environ.get("DFT_STUDIO_TARGET_DURATION_SECONDS")
    if not raw_target:
        return
    shot_id = os.environ.get("DFT_STUDIO_SHOT_ID", class_name)
    try:
        target_seconds = float(raw_target)
    except ValueError as exc:
        raise RuntimeError(
            f"Invalid DFT_STUDIO_TARGET_DURATION_SECONDS={raw_target!r} for {shot_id}."
        ) from exc
    if target_seconds <= 0:
        raise RuntimeError(f"Non-positive target duration for {shot_id}: {target_seconds}.")

    target_frames = round(target_seconds * FPS)
    elapsed_frames = round(float(scene.time) * FPS)
    remaining_frames = target_frames - elapsed_frames
    if remaining_frames < 0:
        raise RuntimeError(
            f"{shot_id} native animation already exceeds its allocated duration: "
            f"{elapsed_frames} frames > {target_frames} frames. "
            "Rebalance the approved timeline; the render will not be truncated."
        )
    if remaining_frames == 0:
        return

    # No clip is looped or frozen. The scene continues through a frame-exact
    # sequence of analytical focus beats on the objects already on screen.
    frame = scene.camera.frame
    frame_center = frame.get_center()
    track_y = frame_center[1] - frame.height * 0.44
    start = (frame_center[0] - frame.width * 0.44, track_y, 0.0)
    end = (frame_center[0] + frame.width * 0.44, track_y, 0.0)
    progress = ValueTracker(0.0)
    progress_track = Line(start, end, stroke_width=1.4, color="#26384B")
    progress_cursor = always_redraw(
        lambda: Dot(
            [
                start[0] + (end[0] - start[0]) * progress.get_value(),
                start[1],
                0.0,
            ],
            radius=0.045,
            color=FOCUS_COLOR,
        )
    )
    scene.add(progress_track, progress_cursor)
    targets = _focus_targets(scene)
    beat_count = max(1, len(targets))
    base_frames, extra_frames = divmod(remaining_frames, beat_count)

    for index in range(beat_count):
        frame_count = base_frames + (1 if index < extra_frames else 0)
        if frame_count <= 0:
            continue

        # Highlight the active mathematical object briefly; let the marker
        # travel for the rest of this beat instead of stretching a pulse out.
        pulse_frames = min(round(0.85 * FPS), max(1, frame_count // 4))
        if targets:
            scene.play(
                Indicate(
                    targets[index],
                    color=FOCUS_COLOR,
                    scale_factor=1.035,
                ),
                run_time=pulse_frames / FPS,
            )

        travel_frames = frame_count - pulse_frames
        if travel_frames > 0:
            scene.play(
                progress.animate.set_value((index + 1) / beat_count).set_rate_func(linear),
                run_time=travel_frames / FPS,
            )

    final_frames = round(float(scene.time) * FPS)
    if final_frames < target_frames:
        scene.wait((target_frames - final_frames) / FPS)
        final_frames = round(float(scene.time) * FPS)
    if final_frames != target_frames:
        raise RuntimeError(
            f"{shot_id} pacing ended at {final_frames} frames; "
            f"expected exactly {target_frames}."
        )


def install_timed_scene_pacing(namespace: dict[str, Any]) -> None:
    """Wrap every Manim scene class with its environment-driven target duration."""
    for class_name, candidate in list(namespace.items()):
        if (
            not isinstance(candidate, type)
            or candidate is MovingCameraScene
            or not issubclass(candidate, MovingCameraScene)
            or "construct" not in candidate.__dict__
        ):
            continue
        original_construct = candidate.construct
        if getattr(original_construct, "_v44_timed_pacing", False):
            continue

        @wraps(original_construct)
        def timed_construct(
            self: MovingCameraScene,
            *args: Any,
            _original: Any = original_construct,
            _class_name: str = class_name,
            **kwargs: Any,
        ) -> None:
            _original(self, *args, **kwargs)
            _extend_scene_to_target(self, _class_name)

        setattr(timed_construct, "_v44_timed_pacing", True)
        candidate.construct = timed_construct
