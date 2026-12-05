from __future__ import annotations

import numpy as np
import pytest

from dft_studio.visualization.layout_validation import (
    LabelRequest,
    LayoutValidator,
    ScreenRect,
    Severity,
    camera_frame_projector,
    screen_rect_from_points,
    solve_label_positions,
)


def test_text_collision_is_critical():
    report = LayoutValidator(width_px=1920, height_px=1080).validate(
        [
            ScreenRect("title", 200, 100, 900, 180, "title"),
            ScreenRect("equation", 650, 140, 1100, 220, "equation"),
        ]
    )
    assert not report.passed
    assert any(issue.severity == Severity.CRITICAL for issue in report.issues)


def test_outside_canvas_is_not_clipped_before_validation():
    projector = camera_frame_projector(
        frame_left=-5,
        frame_top=3,
        frame_width=10,
        frame_height=6,
        width_px=1000,
        height_px=600,
    )
    rect = screen_rect_from_points(
        "eq",
        np.array([[-5.2, 1, 0], [-4, 0.5, 0]]),
        project_to_screen=projector,
        kind="equation",
    )
    assert rect.x0 < 0
    report = LayoutValidator(width_px=1000, height_px=600).validate([rect])
    assert report.issues[0].code == "OUTSIDE_CANVAS"


def test_intentional_overlay_suppresses_only_declared_pair():
    report = LayoutValidator(width_px=1920, height_px=1080).validate(
        [
            ScreenRect(
                "source",
                300,
                300,
                700,
                700,
                intentional_group="overlay",
            ),
            ScreenRect(
                "active",
                300,
                300,
                700,
                700,
                intentional_group="overlay",
            ),
            ScreenRect("caption", 400, 410, 500, 460, "text"),
        ]
    )
    assert any(issue.other_element_id == "caption" for issue in report.issues)
    assert not any(
        issue.other_element_id == "active"
        for issue in report.issues
    )


def test_label_solver_places_noncolliding_labels():
    placed, rejected = solve_label_positions(
        [
            LabelRequest("c", 170, 54, 500, 500, priority=10),
            LabelRequest("p", 170, 54, 500, 500, priority=5),
        ],
        width_px=1200,
        height_px=800,
        safe_margin_px=40,
    )
    assert not rejected
    assert len(placed) == 2
