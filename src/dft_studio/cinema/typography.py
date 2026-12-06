"""Reusable STIX/TeX equation panels with measured safe-area layout."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import matplotlib as mpl
import numpy as np
from matplotlib.font_manager import FontProperties, findfont
from matplotlib.mathtext import MathTextParser
from PIL import Image, ImageDraw, ImageFont

from dft_studio.cinema.models import Rect


@dataclass(frozen=True, slots=True)
class EquationSpec:
    expression: str
    preferred_size: int = 28
    color: tuple[int, int, int] = (244, 246, 250)


@dataclass(frozen=True, slots=True)
class TypographyPanelSpec:
    label: str
    equations: tuple[EquationSpec, ...]
    notes: tuple[str, ...] = ()
    width: int = 640
    height: int = 1080
    background: tuple[int, int, int, int] = (0, 0, 0, 255)
    left_padding: int = 58
    top_anchor: int = 390
    minimum_font_size: int = 15

    def __post_init__(self) -> None:
        if not self.label.strip():
            raise ValueError("Panel label cannot be empty.")
        if self.width < 200 or self.height < 300:
            raise ValueError("Typography panel dimensions are too small.")
        if self.minimum_font_size < 8:
            raise ValueError("Minimum font size must be at least 8 pt.")


class STIXMathRenderer:
    """Render TeX math to transparent RGBA tiles using Matplotlib MathText."""

    def __init__(self, dpi: int = 190, font_family: str = "STIXGeneral") -> None:
        if dpi <= 0:
            raise ValueError("dpi must be positive.")
        mpl.rcParams["mathtext.fontset"] = "stix"
        self._dpi = dpi
        self._font = FontProperties(family=font_family)
        self._parser = MathTextParser("agg")

    def render(
        self,
        expression: str,
        size: int,
        color: tuple[int, int, int],
    ) -> Image.Image:
        if not expression.strip():
            raise ValueError("Equation expression cannot be empty.")
        if size <= 0:
            raise ValueError("Equation font size must be positive.")
        parsed = self._parser.parse(
            f"${expression}$", dpi=self._dpi, prop=FontProperties(size=size)
        )
        mask = np.asarray(parsed.image, dtype=np.uint8)
        rgba = np.zeros((mask.shape[0], mask.shape[1], 4), dtype=np.uint8)
        rgba[:, :, :3] = np.asarray(color, dtype=np.uint8)
        rgba[:, :, 3] = mask
        return Image.fromarray(rgba, "RGBA")


class MathematicalGutter:
    """Build a dedicated equation column and reject any clipped placement."""

    def __init__(
        self,
        renderer: STIXMathRenderer | None = None,
        font_path: str | None = None,
    ) -> None:
        self._renderer = renderer or STIXMathRenderer()
        resolved_font = font_path or findfont(FontProperties(family="STIXGeneral"))
        self._micro = ImageFont.truetype(resolved_font, 20)

    def build(self, spec: TypographyPanelSpec) -> Image.Image:
        panel = Image.new("RGBA", (spec.width, spec.height), spec.background)
        draw = ImageDraw.Draw(panel)
        x = spec.left_padding
        accent = (70, 203, 235, 235)
        draw.rounded_rectangle((x, 290, x + 30, 294), radius=2, fill=accent)
        draw.text((x, 316), spec.label, font=self._micro, fill=(154, 179, 198, 238))

        max_width = spec.width - x - spec.left_padding
        tiles: list[Image.Image] = []
        bounds: list[Rect] = []
        y = spec.top_anchor

        for index, equation in enumerate(spec.equations):
            tile = self._fit_equation(equation, max_width, spec.minimum_font_size)
            if y + tile.height > spec.height - 70:
                raise ValueError(
                    f"Equation panel overflows vertically at equation {index + 1}; "
                    "reduce content or create a timed formula transition."
                )
            rect = Rect(x, y, tile.width, tile.height)
            if any(rect.intersects(existing, gap=20) for existing in bounds):
                raise ValueError("Equation tiles collide inside the typography gutter.")
            panel.alpha_composite(tile, (x, y))
            bounds.append(rect)
            y += tile.height + 38

        for note in spec.notes:
            note_y = y + 24
            if note_y + 28 > spec.height - 38:
                raise ValueError("Typography notes exceed the reserved gutter.")
            draw.text((x + 2, note_y), note, font=self._micro, fill=(130, 162, 184, 230))
            y += 42
        return panel

    def _fit_equation(
        self,
        equation: EquationSpec,
        max_width: int,
        minimum_font_size: int,
    ) -> Image.Image:
        for size in range(equation.preferred_size, minimum_font_size - 1, -1):
            tile = self._renderer.render(equation.expression, size, equation.color)
            if tile.width <= max_width:
                return tile
        raise ValueError(
            f"Equation cannot fit reserved gutter at {minimum_font_size} pt: "
            f"{equation.expression}"
        )


class FrameCompositor:
    """Compose an opaque mathematical gutter and telemetry into a full RGB frame."""

    def __init__(self, panel_width: int = 640, separator_width: int = 12) -> None:
        if panel_width <= 0 or separator_width < 0:
            raise ValueError("Invalid panel or separator width.")
        self.panel_width = panel_width
        self.separator_width = separator_width
        self._micro = ImageFont.truetype(
            findfont(FontProperties(family="STIXGeneral")), 20
        )

    def compose(
        self,
        frame: np.ndarray,
        panel: Image.Image,
        telemetry: str = "",
    ) -> np.ndarray:
        result = np.asarray(frame, dtype=np.uint8).copy()
        if result.ndim != 3 or result.shape[2] != 3:
            raise ValueError("Frame must have shape (height, width, 3).")
        if panel.size != (self.panel_width, result.shape[0]):
            raise ValueError("Panel dimensions must match reserved gutter and frame height.")
        if result.shape[1] < self.panel_width + self.separator_width:
            raise ValueError("Frame is too narrow for the configured typography gutter.")

        rgba = np.asarray(panel, dtype=np.uint8)
        alpha = rgba[:, :, 3:4].astype(np.float32) / 255.0
        result[:, :self.panel_width] = (
            rgba[:, :, :3].astype(np.float32) * alpha
            + result[:, :self.panel_width].astype(np.float32) * (1.0 - alpha)
        ).astype(np.uint8)
        result[:, self.panel_width:self.panel_width + self.separator_width] = 0

        if telemetry:
            gutter = Image.fromarray(result[:, :self.panel_width], "RGB")
            draw = ImageDraw.Draw(gutter)
            draw.line((58, 850, 118, 850), fill=(70, 203, 235), width=2)
            draw.text((58, 874), telemetry, font=self._micro, fill=(157, 184, 204))
            result[:, :self.panel_width] = np.asarray(gutter)
        return result
