from __future__ import annotations

import numpy as np
import matplotlib as mpl
from matplotlib.font_manager import FontProperties, findfont
from matplotlib.mathtext import MathTextParser
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 24
PANEL_W = 640
WHITE = (244, 246, 250)
MATH = MathTextParser("agg")
FONT_PATH = findfont(FontProperties(family="STIXGeneral"))
FONT_MICRO = ImageFont.truetype(FONT_PATH, 20)
mpl.rcParams["mathtext.fontset"] = "stix"


def math_tile(expr: str, size: int = 37, color=WHITE) -> Image.Image:
    parsed = MATH.parse(f"${expr}$", dpi=190, prop=FontProperties(size=size))
    mask = np.asarray(parsed.image, dtype=np.uint8)
    rgba = np.zeros((mask.shape[0], mask.shape[1], 4), dtype=np.uint8)
    rgba[:, :, :3] = np.asarray(color, dtype=np.uint8)
    rgba[:, :, 3] = mask
    return Image.fromarray(rgba, "RGBA")


def make_side_panel(label: str, equations: list[tuple[str, int]], notes: list[str] | None = None, width=PANEL_W, height=H):
    """Create a measured STIX/TeX mathematics gutter, separate from the field viewport."""
    panel = Image.new("RGBA", (width, height), (0, 0, 0, 255))
    draw = ImageDraw.Draw(panel)
    accent = (70, 203, 235, 235)
    draw.rounded_rectangle((58, 290, 88, 294), radius=2, fill=accent)
    draw.text((58, 316), label, font=FONT_MICRO, fill=(154, 179, 198, 238))
    tiles = []
    max_width = width - 110
    for expression, preferred_size in equations:
        tile = None
        for size in range(preferred_size, 15, -1):
            candidate = math_tile(expression, size, WHITE if not tiles else (194, 215, 231))
            if candidate.width <= max_width:
                tile = candidate
                break
        if tile is None:
            raise ValueError(f"Equation cannot fit reserved typography gutter: {expression}")
        tiles.append(tile)
    total_height = sum(tile.height for tile in tiles) + 44 * max(0, len(tiles) - 1)
    y = max(390, int((height - total_height) * 0.48))
    for index, tile in enumerate(tiles):
        panel.alpha_composite(tile, (58, y))
        y += tile.height + (38 if index < len(tiles) - 1 else 0)
    for note in (notes or []):
        draw.text((60, y + 24), note, font=FONT_MICRO, fill=(130, 162, 184, 230))
        y += 42
    return panel


def compose_panel(frame: np.ndarray, panel: Image.Image, telemetry: str = "") -> np.ndarray:
    """Composite the math gutter and telemetry; neither overlays the active field geometry."""
    result = frame.copy()
    rgba = np.asarray(panel, dtype=np.uint8)
    alpha = rgba[:, :, 3:4].astype(np.float32) / 255.0
    result[:, :panel.width] = (
        rgba[:, :, :3].astype(np.float32) * alpha
        + result[:, :panel.width].astype(np.float32) * (1.0 - alpha)
    ).astype(np.uint8)
    result[:, panel.width:PANEL_W + 12] = 0
    if telemetry:
        gutter = Image.fromarray(result[:, :PANEL_W], "RGB")
        draw = ImageDraw.Draw(gutter)
        draw.line((58, 850, 118, 850), fill=(70, 203, 235), width=2)
        draw.text((58, 874), telemetry, font=FONT_MICRO, fill=(157, 184, 204))
        result[:, :PANEL_W] = np.asarray(gutter)
    return result
