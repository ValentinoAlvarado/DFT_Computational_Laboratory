from __future__ import annotations

import os
from functools import wraps
from typing import Any

from manim import Dot, MoveAlongPath, MovingCameraScene, TracedPath, linear

FPS = 60
ACCENT = "#45C8DF"
MAX_DATA_PATHS = 4
MIN_PATH_LENGTH = 2.2


def _collect_paths(scene: MovingCameraScene) -> list[Any]:
    """Collect actual plotted VMobjects, excluding text and layout axes."""
    candidates: list[Any] = []
    seen: set[int] = set()

    def visit(mobject: Any) -> None:
        if id(mobject) in seen:
            return
        seen.add(id(mobject))
        name = type(mobject).__name__
        if name in {"VMobject", "ParametricFunction", "FunctionGraph", "Circle", "Arc"}:
            try:
                width = float(mobject.get_width())
                height = float(mobject.get_height())
                length = float(mobject.get_arc_length())
                if width >= 0.7 and height >= 0.12 and length >= MIN_PATH_LENGTH:
                    candidates.append(mobject)
            except Exception:
                pass
        for child in getattr(mobject, "submobjects", ()):
            visit(child)

    for root in list(scene.mobjects):
        visit(root)
    candidates.sort(
        key=lambda item: (
            round(float(item.get_center()[0]), 3),
            -round(float(item.get_center()[1]), 3),
        )
    )
    return candidates[:MAX_DATA_PATHS]


def _collect_structural_paths(scene: MovingCameraScene) -> list[Any]:
    """Trace edges and closed boundaries when a scene is a diagram, not a plot."""
    candidates: list[Any] = []
    seen: set[int] = set()

    def visit(mobject: Any) -> None:
        if id(mobject) in seen:
            return
        seen.add(id(mobject))
        if type(mobject).__name__ in {"Arrow", "Circle", "Polygon"}:
            try:
                if float(mobject.get_arc_length()) >= MIN_PATH_LENGTH:
                    candidates.append(mobject)
            except Exception:
                pass
        for child in getattr(mobject, "submobjects", ()):
            visit(child)

    for root in list(scene.mobjects):
        visit(root)
    return candidates[:MAX_DATA_PATHS]


def _extend_scene_to_target(scene: MovingCameraScene, class_name: str) -> None:
    raw_target = os.environ.get("DFT_STUDIO_TARGET_DURATION_SECONDS")
    if not raw_target:
        return
    shot_id = os.environ.get("DFT_STUDIO_SHOT_ID", class_name)
    try:
        target_seconds = float(raw_target)
    except ValueError as exc:
        raise RuntimeError(f"Invalid target duration for {shot_id}.") from exc
    if target_seconds <= 0:
        raise RuntimeError(f"Non-positive target duration for {shot_id}.")

    target_frames = round(target_seconds * FPS)
    remaining = target_frames - round(float(scene.time) * FPS)
    if remaining < 0:
        raise RuntimeError(
            f"{shot_id} native choreography exceeds its allocation by {-remaining} frames."
        )
    if remaining == 0:
        return

    paths = _collect_paths(scene) or _collect_structural_paths(scene)
    if not paths:
        raise RuntimeError(
            f"{shot_id} has {remaining} frames unanimated and no traceable mathematical "
            "path. A scene-specific animation is required; frozen frames are prohibited."
        )

    each, extra = divmod(remaining, len(paths))
    for index, path in enumerate(paths):
        frames = each + (1 if index < extra else 0)
        if frames <= 0:
            continue
        try:
            marker = Dot(path.point_from_proportion(0.0), radius=0.06, color=ACCENT)
            trail = TracedPath(
                marker.get_center,
                dissipating_time=2.2,
                stroke_color=ACCENT,
                stroke_width=2.6,
            )
            scene.add(trail, marker)
            scene.play(
                MoveAlongPath(marker, path, rate_func=linear),
                run_time=frames / FPS,
                rate_func=linear,
            )
            scene.remove(marker, trail)
        except Exception as exc:
            raise RuntimeError(f"{shot_id} failed data-path traversal {index + 1}.") from exc

    actual = round(float(scene.time) * FPS)
    if actual != target_frames:
        raise RuntimeError(f"{shot_id} ended at {actual} frames; expected {target_frames}.")


def install_timed_scene_pacing(namespace: dict[str, Any]) -> None:
    """Extend only by traversing scene data; reject static-frame padding."""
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

        timed_construct._v44_timed_pacing = True
        candidate.construct = timed_construct
