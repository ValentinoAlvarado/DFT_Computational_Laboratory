from __future__ import annotations

import os
from collections.abc import Iterable
from typing import Any

import numpy as np
from manim import (
    Circumscribe,
    Create,
    Dot,
    FadeIn,
    LaggedStart,
    MoveAlongPath,
    TracedPath,
    Write,
    linear,
    smooth,
)

FPS = 60
ACCENT = "#45C8DF"


def _play(scene: Any, frames: int, *animations: Any) -> None:
    if frames > 0 and animations:
        scene.play(*animations, run_time=frames / FPS, rate_func=smooth)


def perform_analytic_scene(
    scene: Any,
    shot_id: str,
    *,
    title: Any,
    axes: Iterable[Any] = (),
    paths: Iterable[Any] = (),
    visuals: Iterable[Any] = (),
    equations: Iterable[Any] = (),
    labels: Iterable[Any] = (),
    notes: Iterable[Any] = (),
    focus_targets: Iterable[Any] = (),
    accent: str = ACCENT,
) -> None:
    """Build a shot from its own axes, data trajectories, evidence, and equations.

    All frames are spent on scene-specific reveals, data-path traversal, or camera
    work. There is no looped clip, frozen-frame padding, progress bar, or generic
    highlight cycle.
    """
    raw_target = os.environ.get("DFT_STUDIO_TARGET_DURATION_SECONDS")
    target_seconds = float(raw_target) if raw_target else 14.0
    if not np.isfinite(target_seconds) or target_seconds <= 0:
        raise RuntimeError(f"Invalid target duration for {shot_id}: {target_seconds!r}.")
    target_frames = int(round(target_seconds * FPS))
    elapsed_frames = int(round(float(scene.time) * FPS))
    remaining = target_frames - elapsed_frames
    if remaining < 1:
        raise RuntimeError(
            f"{shot_id} native scene already used {elapsed_frames} frames; "
            f"target is {target_frames}."
        )

    axes = tuple(x for x in axes if x is not None)
    paths = tuple(x for x in paths if x is not None)
    visuals = tuple(x for x in visuals if x is not None)
    equations = tuple(x for x in equations if x is not None)
    labels = tuple(x for x in labels if x is not None)
    notes = tuple(x for x in notes if x is not None)
    focus_targets = tuple(x for x in focus_targets if x is not None)
    if not paths and not focus_targets:
        raise RuntimeError(f"{shot_id} lacks traceable data paths or declared camera targets.")

    scene.remove(*list(scene.mobjects))
    _play(scene, min(round(2.2 * FPS), max(1, remaining // 12)), Write(title))

    def remaining_frames() -> int:
        return target_frames - int(round(float(scene.time) * FPS))

    left = remaining_frames()
    if axes and left > 0:
        _play(scene, min(round(2.6 * FPS), max(1, left // 10)), *(Create(x) for x in axes))

    left = remaining_frames()
    if visuals and left > 0:
        _play(
            scene,
            min(round(3.2 * FPS), max(1, left // 9)),
            LaggedStart(*(FadeIn(x) for x in visuals), lag_ratio=0.14),
        )

    left = remaining_frames()
    if paths and left > 0:
        _play(
            scene,
            min(round(5.0 * FPS), max(1, left // 5)),
            LaggedStart(*(Create(x) for x in paths), lag_ratio=0.18),
        )

    left = remaining_frames()
    if equations and left > 0:
        _play(
            scene,
            min(round(5.0 * FPS), max(1, left // 5)),
            LaggedStart(*(FadeIn(x) for x in equations), lag_ratio=0.16),
        )

    left = remaining_frames()
    if labels and left > 0:
        _play(
            scene,
            min(round(2.0 * FPS), max(1, left // 12)),
            LaggedStart(*(FadeIn(x) for x in labels), lag_ratio=0.12),
        )

    left = remaining_frames()
    if notes and left > 0:
        _play(
            scene,
            min(round(1.2 * FPS), max(1, left // 20)),
            LaggedStart(*(FadeIn(x) for x in notes), lag_ratio=0.10),
        )

    left = remaining_frames()
    if paths and left > 0:
        each, extra = divmod(left, len(paths))
        for index, path in enumerate(paths):
            frames = each + (1 if index < extra else 0)
            if frames <= 0:
                continue
            try:
                marker = Dot(path.point_from_proportion(0.0), radius=0.065, color=accent)
                trail = TracedPath(
                    marker.get_center,
                    dissipating_time=2.4,
                    stroke_color=accent,
                    stroke_width=2.7,
                )
                scene.add(trail, marker)
                # Manim's per-play frame accounting includes the terminal frame.
                # Reserve it here so multiple independent traversals still sum to
                # the exact shot allocation rather than accumulating +1 frame each.
                scene.play(
                    MoveAlongPath(marker, path, rate_func=linear),
                    run_time=max(1, frames - 1) / FPS,
                    rate_func=linear,
                )
                scene.remove(marker, trail)
            except Exception as exc:
                raise RuntimeError(
                    f"{shot_id} could not traverse mathematical path {index + 1}."
                ) from exc
    elif focus_targets and left > 0:
        circumscribe_frames = round(1.0 * FPS)
        camera_budget = max(0, left - circumscribe_frames * len(focus_targets))
        each, extra = divmod(camera_budget, len(focus_targets))
        frame = scene.camera.frame
        for index, target in enumerate(focus_targets):
            frames = each + (1 if index < extra else 0)
            if frames > 0:
                scene.play(
                    frame.animate.move_to(target.get_center()).scale(0.96),
                    run_time=max(1, frames - 1) / FPS,
                    rate_func=smooth,
                )
            scene.play(
                Circumscribe(target, color=accent, fade_out=True),
                run_time=max(1, circumscribe_frames - 1) / FPS,
            )

    final_frames = int(round(float(scene.time) * FPS))
    if final_frames != target_frames:
        raise RuntimeError(f"{shot_id} ended at {final_frames} frames; expected {target_frames}.")
