"""Compatibility adapter delegating legacy V3 panel calls to the V5 cinema engine.

The old function names remain temporarily so already approved shot scripts keep
working while their composition code is migrated incrementally.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

_REPOSITORY_ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(_REPOSITORY_ROOT / "src"))

from dft_studio.cinema.typography import (
    EquationSpec,
    FrameCompositor,
    MathematicalGutter,
    STIXMathRenderer,
    TypographyPanelSpec,
)

W, H, FPS = 1920, 1080, 24
PANEL_W = 640
WHITE = (244, 246, 250)


def math_tile(expr: str, size: int = 37, color=WHITE) -> Image.Image:
    """Legacy wrapper over the shared STIX/TeX renderer."""
    return STIXMathRenderer().render(expr, size, color)


def make_side_panel(
    label: str,
    equations: list[tuple[str, int]],
    notes: list[str] | None = None,
    width: int = PANEL_W,
    height: int = H,
) -> Image.Image:
    """Build a safe-area typography panel using the reusable cinema engine."""
    equation_specs = tuple(
        EquationSpec(
            expression=expression,
            preferred_size=preferred_size,
            color=WHITE if index == 0 else (194, 215, 231),
        )
        for index, (expression, preferred_size) in enumerate(equations)
    )
    spec = TypographyPanelSpec(
        label=label,
        equations=equation_specs,
        notes=tuple(notes or ()),
        width=width,
        height=height,
        top_anchor=390,
    )
    return MathematicalGutter().build(spec)


def compose_panel(
    frame: np.ndarray,
    panel: Image.Image,
    telemetry: str = "",
) -> np.ndarray:
    """Legacy wrapper over the shared frame compositor."""
    return FrameCompositor(panel_width=PANEL_W, separator_width=12).compose(
        frame,
        panel,
        telemetry,
    )
