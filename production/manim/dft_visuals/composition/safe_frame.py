"""Geometry-based frame containment checks for Manim mobjects."""

from __future__ import annotations

import numpy as np
from manim import Mobject


def assert_within_frame(
    mobject: Mobject,
    *,
    frame_width: float,
    frame_height: float,
    margin: float = 0.25,
    name: str = "mobject",
) -> None:
    """Raise when a mobject's current scene-space geometry leaves a safe frame."""
    if margin < 0 or 2 * margin >= min(frame_width, frame_height):
        raise ValueError("margin must be non-negative and smaller than half the frame.")
    points = mobject.get_all_points()
    if points.size == 0:
        return

    low = np.min(points, axis=0)
    high = np.max(points, axis=0)
    limits = (
        ("left", low[0], -frame_width / 2 + margin),
        ("right", high[0], frame_width / 2 - margin),
        ("bottom", low[1], -frame_height / 2 + margin),
        ("top", high[1], frame_height / 2 - margin),
    )
    violations = []
    for edge, value, limit in limits:
        outside = value < limit if edge in {"left", "bottom"} else value > limit
        if outside:
            violations.append(f"{edge}: coordinate={value:.3f}, limit={limit:.3f}")
    if violations:
        raise ValueError(f"{name} exceeds the safe frame: " + "; ".join(violations))


def fit_to_safe_frame(
    mobject: Mobject,
    *,
    frame_width: float,
    frame_height: float,
    margin: float = 0.35,
) -> Mobject:
    """Scale a group down, when necessary, and center it within the safe frame."""
    if margin < 0 or 2 * margin >= min(frame_width, frame_height):
        raise ValueError("margin must be non-negative and smaller than half the frame.")
    points = mobject.get_all_points()
    if points.size == 0:
        return mobject

    low = np.min(points, axis=0)
    high = np.max(points, axis=0)
    width = max(float(high[0] - low[0]), 1e-9)
    height = max(float(high[1] - low[1]), 1e-9)
    available_width = frame_width - 2 * margin
    available_height = frame_height - 2 * margin
    factor = min(1.0, available_width / width, available_height / height)
    if factor < 1.0:
        mobject.scale(factor)
    mobject.move_to(np.zeros(3))
    return mobject
