from __future__ import annotations

import pytest

from dft_studio.visualization.visual_design import (
    CINEMATIC_FRAME,
    DEFAULT_DESIGN_SYSTEM,
    ENGINEERING_SHEET,
    SCIENTIFIC_FIGURE,
    ColorRole,
    LayoutGrid,
    SemanticPalette,
    StrokeHierarchy,
    TypographyScale,
)


def test_palette_exposes_semantic_roles():
    palette = SemanticPalette()
    assert palette.color(ColorRole.ORIGINAL) == "#D9E2EA"
    assert palette.color("reconstruction") == "#39B99A"


def test_stroke_and_type_scales_follow_output_height():
    strokes = StrokeHierarchy().scaled(540)
    typography = TypographyScale().scaled(540)
    assert strokes.primary_px == pytest.approx(1.6)
    assert typography.title_px == pytest.approx(19.0)


def test_profile_grids_respect_safe_margins():
    cinema = DEFAULT_DESIGN_SYSTEM.grid(CINEMATIC_FRAME)
    sheet = DEFAULT_DESIGN_SYSTEM.grid(ENGINEERING_SHEET)
    figure = DEFAULT_DESIGN_SYSTEM.grid(SCIENTIFIC_FIGURE)
    assert cinema.safe_bounds[0] == pytest.approx(48.6)
    assert sheet.safe_bounds[0] == pytest.approx(103.95)
    assert figure.safe_bounds[0] == pytest.approx(48.0)


def test_grid_rejects_invalid_spans():
    grid = LayoutGrid(1920, 1080)
    with pytest.raises(ValueError):
        grid.column_bounds(11, 2)
