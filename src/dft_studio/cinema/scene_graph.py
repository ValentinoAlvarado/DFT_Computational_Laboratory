"""Multi-viewport scene graph with independently layered scientific panels."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Protocol

import numpy as np
from numpy.typing import NDArray
from PIL import Image, ImageDraw, ImageFont

from dft_studio.cinema.interfaces import CameraRig, VisualizationLayer
from dft_studio.cinema.layouts import LayoutStrategy, NormalizedRect, ViewportPlacement
from dft_studio.cinema.models import FrameContext

RGBA = tuple[int, int, int, int]
RGB = tuple[int, int, int]


@dataclass(frozen=True, slots=True)
class ViewportContext:
    frame: FrameContext
    viewport_id: str
    size: tuple[int, int]
    camera_state: Mapping[str, object] = field(default_factory=dict)

    @property
    def time_seconds(self) -> float:
        return self.frame.time_seconds

    @property
    def frame_index(self) -> int:
        return self.frame.frame_index


class SceneNode(Protocol):
    """A visual object rendered into one viewport, independent of canvas position."""

    def render(self, context: ViewportContext) -> NDArray[np.uint8]:
        ...


@dataclass(frozen=True, slots=True)
class PlotSeries:
    name: str
    x: NDArray[np.float64]
    y: NDArray[np.float64]
    color: RGB = (102, 206, 242)
    width: int = 2

    def __post_init__(self) -> None:
        x = np.asarray(self.x, dtype=np.float64).reshape(-1).copy()
        y = np.asarray(self.y, dtype=np.float64).reshape(-1).copy()
        if x.size < 2 or x.size != y.size:
            raise ValueError("Plot series require at least two paired samples.")
        if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
            raise ValueError("Plot series contain non-finite coordinates.")
        if self.width < 1 or not self.name.strip():
            raise ValueError("Plot series need a name and positive line width.")
        x.setflags(write=False)
        y.setflags(write=False)
        object.__setattr__(self, "x", x)
        object.__setattr__(self, "y", y)


@dataclass(frozen=True, slots=True)
class PlotNode:
    """Fast Pillow-native chart; data limits and arrays are prepared once."""

    node_id: str
    series: tuple[PlotSeries, ...]
    title: str = ""
    x_label: str = ""
    y_label: str = ""
    x_limits: tuple[float, float] | None = None
    y_limits: tuple[float, float] | None = None
    show_grid: bool = True
    reveal_start_seconds: float | None = None
    reveal_end_seconds: float | None = None
    background: RGBA | None = None

    _prepared_limits: tuple[float, float, float, float] = field(
        init=False, repr=False, compare=False
    )

    def __post_init__(self) -> None:
        if not self.node_id.strip() or not self.series:
            raise ValueError("PlotNode requires an id and at least one series.")
        if (self.reveal_start_seconds is None) != (self.reveal_end_seconds is None):
            raise ValueError("Reveal start and end must be configured together.")
        if self.reveal_start_seconds is not None and self.reveal_end_seconds <= self.reveal_start_seconds:
            raise ValueError("Plot reveal end must be after reveal start.")
        all_x = np.concatenate([item.x for item in self.series])
        all_y = np.concatenate([item.y for item in self.series])
        x0, x1 = self.x_limits or (float(np.min(all_x)), float(np.max(all_x)))
        y0, y1 = self.y_limits or (float(np.min(all_y)), float(np.max(all_y)))
        if x1 <= x0 or y1 <= y0:
            raise ValueError("Plot data must span non-zero x and y ranges.")
        object.__setattr__(self, "_prepared_limits", (x0, x1, y0, y1))

    def render(self, context: ViewportContext) -> NDArray[np.uint8]:
        width, height = context.size
        image = Image.new("RGBA", (width, height), self.background or (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        font = ImageFont.load_default()
        left, top, right, bottom = 48, 38, max(50, width - 20), max(50, height - 44)
        if right - left < 20 or bottom - top < 20:
            raise ValueError(f"Viewport too small for plot {self.node_id!r}.")
        x0, x1, y0, y1 = self._prepared_limits
        if x1 <= x0 or y1 <= y0:
            raise ValueError("Plot data must span non-zero x and y ranges.")

        if self.title:
            draw.text((left, 7), self.title, font=font, fill=(225, 235, 244, 245))
        axis = (145, 169, 189, 210)
        draw.line((left, top, left, bottom), fill=axis, width=1)
        draw.line((left, bottom, right, bottom), fill=axis, width=1)
        if self.show_grid:
            for fraction in (0.25, 0.5, 0.75):
                gx = left + fraction * (right - left)
                gy = top + fraction * (bottom - top)
                draw.line((gx, top, gx, bottom), fill=(85, 108, 128, 64), width=1)
                draw.line((left, gy, right, gy), fill=(85, 108, 128, 64), width=1)
        if self.x_label:
            draw.text((max(left, (left + right) // 2 - 30), height - 19), self.x_label,
                      font=font, fill=(150, 174, 194, 230))
        if self.y_label:
            draw.text((3, top), self.y_label, font=font, fill=(150, 174, 194, 230))

        progress = 1.0
        if self.reveal_start_seconds is not None:
            progress = float(np.clip(
                (context.time_seconds - self.reveal_start_seconds)
                / (self.reveal_end_seconds - self.reveal_start_seconds),
                0.0, 1.0,
            ))
        for item in self.series:
            count = max(2, min(item.x.size, int(np.ceil(item.x.size * progress))))
            x = item.x[:count]
            y = item.y[:count]
            px = left + (x - x0) / (x1 - x0) * (right - left)
            py = bottom - (y - y0) / (y1 - y0) * (bottom - top)
            points = [(round(float(a)), round(float(b))) for a, b in zip(px, py, strict=True)]
            draw.line(points, fill=(*item.color, 245), width=item.width, joint="curve")
        return np.asarray(image, dtype=np.uint8)


@dataclass(frozen=True, slots=True)
class TextNode:
    node_id: str
    text: str
    anchor: tuple[float, float] = (0.05, 0.06)
    color: RGBA = (224, 232, 240, 245)
    font_size: int = 18
    background: RGBA | None = None

    def __post_init__(self) -> None:
        if not self.node_id.strip() or not self.text:
            raise ValueError("TextNode requires an id and text.")
        if not (0 <= self.anchor[0] <= 1 and 0 <= self.anchor[1] <= 1):
            raise ValueError("Text anchor must be normalized.")
        if self.font_size < 1:
            raise ValueError("font_size must be positive.")

    def render(self, context: ViewportContext) -> NDArray[np.uint8]:
        width, height = context.size
        image = Image.new("RGBA", (width, height), self.background or (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        try:
            font = ImageFont.load_default(size=self.font_size)
        except TypeError:
            font = ImageFont.load_default()
        x, y = round(self.anchor[0] * width), round(self.anchor[1] * height)
        draw.text((x, y), self.text, font=font, fill=self.color)
        return np.asarray(image, dtype=np.uint8)


@dataclass(frozen=True, slots=True)
class PolylineNode:
    node_id: str
    points: NDArray[np.float64]
    color: RGBA = (245, 205, 122, 245)
    width: int = 2
    reveal_start_seconds: float | None = None
    reveal_end_seconds: float | None = None

    def __post_init__(self) -> None:
        points = np.asarray(self.points, dtype=np.float64).copy()
        if points.ndim != 2 or points.shape[1] != 2 or len(points) < 2:
            raise ValueError("Polyline points must have shape (N>=2, 2).")
        if not np.all(np.isfinite(points)) or np.any(points < 0) or np.any(points > 1):
            raise ValueError("Polyline coordinates must be finite and normalized.")
        if self.width < 1:
            raise ValueError("Polyline width must be positive.")
        points.setflags(write=False)
        object.__setattr__(self, "points", points)

    def render(self, context: ViewportContext) -> NDArray[np.uint8]:
        width, height = context.size
        image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        progress = 1.0
        if self.reveal_start_seconds is not None and self.reveal_end_seconds is not None:
            if self.reveal_end_seconds <= self.reveal_start_seconds:
                raise ValueError("Invalid polyline reveal interval.")
            progress = float(np.clip(
                (context.time_seconds - self.reveal_start_seconds)
                / (self.reveal_end_seconds - self.reveal_start_seconds), 0.0, 1.0
            ))
        count = max(2, min(len(self.points), int(np.ceil(len(self.points) * progress))))
        points = self.points[:count]
        pixels = [(round(float(x) * (width - 1)), round(float(y) * (height - 1)))
                  for x, y in points]
        ImageDraw.Draw(image).line(pixels, fill=self.color, width=self.width, joint="curve")
        return np.asarray(image, dtype=np.uint8)


@dataclass(frozen=True, slots=True)
class LegacyLayerNode:
    """Adapt an existing VisualizationLayer into a viewport node without rewriting it."""

    node_id: str
    layer: VisualizationLayer
    preserve_global_resolution: bool = True

    def render(self, context: ViewportContext) -> NDArray[np.uint8]:
        source_context = context.frame
        if not self.preserve_global_resolution:
            source_context = FrameContext(
                frame_index=source_context.frame_index,
                time_seconds=source_context.time_seconds,
                fps=source_context.fps,
                resolution=context.size,
                camera_state=context.camera_state,
                random_seed=source_context.random_seed,
            )
        return np.asarray(self.layer.render(source_context), dtype=np.uint8)


@dataclass(frozen=True, slots=True)
class ViewportSpec:
    viewport_id: str
    rect: NormalizedRect
    nodes: tuple[SceneNode, ...]
    z_index: int = 0
    camera_id: str | None = None
    background: RGBA | None = None
    opacity: float = 1.0

    def __post_init__(self) -> None:
        if not self.viewport_id.strip() or not self.nodes:
            raise ValueError("Viewport requires an id and at least one node.")
        if not 0.0 <= self.opacity <= 1.0:
            raise ValueError("Viewport opacity must lie in [0, 1].")


class SceneGraph:
    """Render a freeform, multi-plot scene with independent viewport cameras.

    A scene may contain a single full-frame view, a grid of many plots, a hero
    view with insets, or any art-directed mosaic. Overlap is allowed deliberately
    and resolved by viewport z-order. Nodes inside a viewport are alpha-composited
    in declaration order.
    """

    def __init__(
        self,
        resolution: tuple[int, int],
        viewports: Sequence[ViewportSpec],
        background: RGB = (0, 0, 0),
        camera_rigs: Mapping[str, CameraRig] | None = None,
    ) -> None:
        width, height = resolution
        if width <= 0 or height <= 0:
            raise ValueError("Scene graph resolution must be positive.")
        if not viewports:
            raise ValueError("Scene graph requires at least one viewport.")
        identifiers = [item.viewport_id for item in viewports]
        if len(set(identifiers)) != len(identifiers):
            raise ValueError("Viewport identifiers must be unique.")
        if any(len(background_value) != 3 for background_value in (background,)):
            raise ValueError("Scene graph background must be RGB.")
        self.resolution = resolution
        self.viewports = tuple(sorted(viewports, key=lambda item: item.z_index))
        self.background = background
        self.camera_rigs = dict(camera_rigs or {})

    @classmethod
    def from_layout(
        cls,
        resolution: tuple[int, int],
        layout: LayoutStrategy,
        content: Mapping[str, Sequence[SceneNode]],
        background: RGB = (0, 0, 0),
        camera_rigs: Mapping[str, CameraRig] | None = None,
        camera_ids: Mapping[str, str] | None = None,
    ) -> SceneGraph:
        placements = layout.resolve(content.keys())
        viewports = tuple(
            ViewportSpec(
                viewport_id=placement.viewport_id,
                rect=placement.rect,
                nodes=tuple(content[placement.viewport_id]),
                z_index=placement.z_index,
                camera_id=(camera_ids or {}).get(placement.viewport_id),
            )
            for placement in placements
        )
        return cls(resolution, viewports, background, camera_rigs)

    def render(self, frame: FrameContext) -> NDArray[np.uint8]:
        width, height = self.resolution
        if frame.resolution != self.resolution:
            raise ValueError("FrameContext resolution does not match SceneGraph resolution.")
        canvas = Image.new("RGBA", (width, height), (*self.background, 255))
        for viewport in self.viewports:
            x, y, panel_width, panel_height = viewport.rect.to_pixels(width, height)
            camera_state: Mapping[str, object] = frame.camera_state
            if viewport.camera_id is not None:
                if viewport.camera_id not in self.camera_rigs:
                    raise KeyError(f"Missing camera rig {viewport.camera_id!r}.")
                camera_state = self.camera_rigs[viewport.camera_id].sample(frame.time_seconds)
            panel_context = ViewportContext(frame, viewport.viewport_id, (panel_width, panel_height), camera_state)
            panel = Image.new("RGBA", (panel_width, panel_height), viewport.background or (0, 0, 0, 0))
            for node in viewport.nodes:
                pixels = np.asarray(node.render(panel_context), dtype=np.uint8)
                if pixels.ndim != 3 or pixels.shape[2] not in (3, 4):
                    raise ValueError(f"Node {getattr(node, 'node_id', type(node).__name__)} returned invalid image shape.")
                tile = Image.fromarray(pixels, "RGB" if pixels.shape[2] == 3 else "RGBA")
                if tile.size != (panel_width, panel_height):
                    tile = tile.resize((panel_width, panel_height), Image.Resampling.LANCZOS)
                panel = Image.alpha_composite(panel, tile.convert("RGBA"))
            if viewport.opacity < 1.0:
                alpha = np.asarray(panel.getchannel("A"), dtype=np.uint8)
                alpha = np.rint(alpha.astype(np.float32) * viewport.opacity).astype(np.uint8)
                panel.putalpha(Image.fromarray(alpha, "L"))
            canvas.alpha_composite(panel, (x, y))
        return np.asarray(canvas.convert("RGB"), dtype=np.uint8)
