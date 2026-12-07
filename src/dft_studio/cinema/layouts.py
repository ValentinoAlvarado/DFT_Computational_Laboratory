"""Composable multi-viewport layout strategies for scientific film scenes."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from math import ceil, sqrt
from collections.abc import Iterable


@dataclass(frozen=True, slots=True)
class NormalizedRect:
    """Viewport rectangle in normalized canvas coordinates (0..1)."""

    x: float
    y: float
    width: float
    height: float

    def __post_init__(self) -> None:
        values = (self.x, self.y, self.width, self.height)
        if not all(0.0 <= value <= 1.0 for value in values):
            raise ValueError("Normalized viewport values must lie in [0, 1].")
        if self.width <= 0.0 or self.height <= 0.0:
            raise ValueError("Viewport width and height must be positive.")
        if self.x + self.width > 1.0 + 1e-9 or self.y + self.height > 1.0 + 1e-9:
            raise ValueError("Viewport must remain inside the normalized canvas.")

    def to_pixels(self, canvas_width: int, canvas_height: int) -> tuple[int, int, int, int]:
        if canvas_width <= 0 or canvas_height <= 0:
            raise ValueError("Canvas dimensions must be positive.")
        x0 = round(self.x * canvas_width)
        y0 = round(self.y * canvas_height)
        x1 = round((self.x + self.width) * canvas_width)
        y1 = round((self.y + self.height) * canvas_height)
        return x0, y0, max(1, x1 - x0), max(1, y1 - y0)


@dataclass(frozen=True, slots=True)
class ViewportPlacement:
    viewport_id: str
    rect: NormalizedRect
    z_index: int = 0


class LayoutError(ValueError):
    """Raised when a requested multi-view composition is inconsistent."""


class LayoutStrategy(ABC):
    """Resolve one or more viewports without prescribing left/right semantics."""

    @abstractmethod
    def resolve(self, viewport_ids: Iterable[str]) -> tuple[ViewportPlacement, ...]:
        raise NotImplementedError


@dataclass(frozen=True, slots=True)
class GridLayout(LayoutStrategy):
    """Responsive grid for any count of simultaneous plots, images or panels."""

    columns: int | None = None
    gap: float = 0.018
    margin: float = 0.035
    start_z_index: int = 0

    def __post_init__(self) -> None:
        if self.columns is not None and self.columns < 1:
            raise ValueError("columns must be positive.")
        if not 0.0 <= self.gap < 0.2:
            raise ValueError("gap must lie in [0, 0.2).")
        if not 0.0 <= self.margin < 0.25:
            raise ValueError("margin must lie in [0, 0.25).")

    def resolve(self, viewport_ids: Iterable[str]) -> tuple[ViewportPlacement, ...]:
        identifiers = tuple(viewport_ids)
        if not identifiers:
            raise LayoutError("A grid requires at least one viewport.")
        if len(set(identifiers)) != len(identifiers):
            raise LayoutError("Viewport identifiers must be unique.")
        columns = self.columns or ceil(sqrt(len(identifiers)))
        columns = min(columns, len(identifiers))
        rows = ceil(len(identifiers) / columns)
        available_width = 1.0 - 2.0 * self.margin - (columns - 1) * self.gap
        available_height = 1.0 - 2.0 * self.margin - (rows - 1) * self.gap
        if available_width <= 0.0 or available_height <= 0.0:
            raise LayoutError("Grid gap and margins leave no usable canvas.")
        cell_width = available_width / columns
        cell_height = available_height / rows
        return tuple(
            ViewportPlacement(
                viewport_id=identifier,
                rect=NormalizedRect(
                    self.margin + (index % columns) * (cell_width + self.gap),
                    self.margin + (index // columns) * (cell_height + self.gap),
                    cell_width,
                    cell_height,
                ),
                z_index=self.start_z_index,
            )
            for index, identifier in enumerate(identifiers)
        )


@dataclass(frozen=True, slots=True)
class FreeformLayout(LayoutStrategy):
    """Exact art-directed mosaic; intentional overlaps require allow_overlap=True."""

    placements: tuple[ViewportPlacement, ...]
    allow_overlap: bool = False

    def resolve(self, viewport_ids: Iterable[str]) -> tuple[ViewportPlacement, ...]:
        identifiers = tuple(viewport_ids)
        if len(set(identifiers)) != len(identifiers):
            raise LayoutError("Requested viewport identifiers must be unique.")
        by_id = {placement.viewport_id: placement for placement in self.placements}
        if len(by_id) != len(self.placements):
            raise LayoutError("Freeform layout contains duplicate viewport identifiers.")
        missing = set(identifiers) - set(by_id)
        extra = set(by_id) - set(identifiers)
        if missing or extra:
            raise LayoutError(f"Freeform mismatch; missing={sorted(missing)}, extra={sorted(extra)}.")
        ordered = tuple(by_id[identifier] for identifier in identifiers)
        if not self.allow_overlap:
            for index, left in enumerate(ordered):
                for right in ordered[index + 1:]:
                    if _overlap(left.rect, right.rect):
                        raise LayoutError(
                            f"Viewport overlap is not allowed: {left.viewport_id}/{right.viewport_id}."
                        )
        return ordered


@dataclass(frozen=True, slots=True)
class HeroWithInsetsLayout(LayoutStrategy):
    """Full-canvas hero view plus one to four independent analytical insets."""

    hero_id: str
    inset_width: float = 0.29
    inset_height: float = 0.235
    inset_gap: float = 0.018
    margin: float = 0.035

    def __post_init__(self) -> None:
        if not 0.12 <= self.inset_width <= 0.48:
            raise ValueError("inset_width must lie in [0.12, 0.48].")
        if not 0.12 <= self.inset_height <= 0.40:
            raise ValueError("inset_height must lie in [0.12, 0.40].")

    def resolve(self, viewport_ids: Iterable[str]) -> tuple[ViewportPlacement, ...]:
        identifiers = tuple(viewport_ids)
        if len(set(identifiers)) != len(identifiers):
            raise LayoutError("Requested viewport identifiers must be unique.")
        if self.hero_id not in identifiers:
            raise LayoutError("Hero viewport identifier is missing.")
        insets = tuple(identifier for identifier in identifiers if identifier != self.hero_id)
        if not 1 <= len(insets) <= 4:
            raise LayoutError("HeroWithInsetsLayout supports one to four insets.")
        corners = (
            (1.0 - self.margin - self.inset_width, self.margin),
            (1.0 - self.margin - self.inset_width, 1.0 - self.margin - self.inset_height),
            (self.margin, 1.0 - self.margin - self.inset_height),
            (self.margin, self.margin),
        )
        result = [ViewportPlacement(self.hero_id, NormalizedRect(0.0, 0.0, 1.0, 1.0), 0)]
        for identifier, (x, y) in zip(insets, corners, strict=False):
            result.append(
                ViewportPlacement(
                    identifier,
                    NormalizedRect(x, y, self.inset_width, self.inset_height),
                    10,
                )
            )
        return tuple(result)


@dataclass(frozen=True, slots=True)
class MosaicLayout(LayoutStrategy):
    """A named preset with independently positioned analytical panels."""

    rows: int
    columns: int
    gap: float = 0.018
    margin: float = 0.035
    cell_spans: tuple[tuple[int, int, int, int], ...] = ()

    def __post_init__(self) -> None:
        if self.rows < 1 or self.columns < 1:
            raise ValueError("Mosaic rows and columns must be positive.")
        if not 0 <= self.gap < 0.2 or not 0 <= self.margin < 0.25:
            raise ValueError("Invalid mosaic gap or margin.")

    def resolve(self, viewport_ids: Iterable[str]) -> tuple[ViewportPlacement, ...]:
        identifiers = tuple(viewport_ids)
        if not identifiers:
            raise LayoutError("A mosaic requires at least one viewport.")
        spans = self.cell_spans or tuple((i // self.columns, i % self.columns, 1, 1) for i in range(len(identifiers)))
        if len(spans) != len(identifiers):
            raise LayoutError("A cell span is required for every viewport.")
        unit_w = (1.0 - 2.0 * self.margin - (self.columns - 1) * self.gap) / self.columns
        unit_h = (1.0 - 2.0 * self.margin - (self.rows - 1) * self.gap) / self.rows
        output = []
        for identifier, (row, column, row_span, column_span) in zip(identifiers, spans, strict=True):
            if row < 0 or column < 0 or row_span < 1 or column_span < 1:
                raise LayoutError("Mosaic spans must be positive and start in the grid.")
            if row + row_span > self.rows or column + column_span > self.columns:
                raise LayoutError(f"Mosaic span for {identifier!r} exceeds the grid.")
            x = self.margin + column * (unit_w + self.gap)
            y = self.margin + row * (unit_h + self.gap)
            width = column_span * unit_w + (column_span - 1) * self.gap
            height = row_span * unit_h + (row_span - 1) * self.gap
            output.append(ViewportPlacement(identifier, NormalizedRect(x, y, width, height)))
        for index, left in enumerate(output):
            for right in output[index + 1:]:
                if _overlap(left.rect, right.rect):
                    raise LayoutError(
                        f"Mosaic cell spans overlap: {left.viewport_id}/{right.viewport_id}."
                    )
        return tuple(output)


@dataclass(frozen=True, slots=True)
class LayoutTransition:
    """Interpolate viewport positions to animate a grid into a hero/mosaic layout."""

    start: tuple[ViewportPlacement, ...]
    end: tuple[ViewportPlacement, ...]

    def __post_init__(self) -> None:
        start_ids = [item.viewport_id for item in self.start]
        end_ids = [item.viewport_id for item in self.end]
        if len(set(start_ids)) != len(start_ids) or len(set(end_ids)) != len(end_ids):
            raise LayoutError("Layout transitions require unique viewport identifiers.")
        if set(start_ids) != set(end_ids):
            raise LayoutError("Start and end layouts must contain identical viewport identifiers.")

    def sample(self, progress: float) -> tuple[ViewportPlacement, ...]:
        t = float(max(0.0, min(1.0, progress)))
        t = t * t * (3.0 - 2.0 * t)
        end_by_id = {item.viewport_id: item for item in self.end}
        result = []
        for start_item in self.start:
            end_item = end_by_id[start_item.viewport_id]
            a, b = start_item.rect, end_item.rect
            rect = NormalizedRect(
                a.x + (b.x - a.x) * t,
                a.y + (b.y - a.y) * t,
                a.width + (b.width - a.width) * t,
                a.height + (b.height - a.height) * t,
            )
            z_index = start_item.z_index if t < 0.5 else end_item.z_index
            result.append(ViewportPlacement(start_item.viewport_id, rect, z_index))
        return tuple(sorted(result, key=lambda item: item.z_index))


def _overlap(left: NormalizedRect, right: NormalizedRect) -> bool:
    return not (
        left.x + left.width <= right.x
        or right.x + right.width <= left.x
        or left.y + left.height <= right.y
        or right.y + right.height <= left.y
    )
