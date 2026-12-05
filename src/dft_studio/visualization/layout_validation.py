"""Screen-space layout and collision validation for final rendered frames."""

from __future__ import annotations

import json
import math
from collections.abc import Callable, Iterable, Sequence
from dataclasses import asdict, dataclass, field
from enum import StrEnum
from pathlib import Path

import numpy as np


class Severity(StrEnum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    WARNING = "WARNING"


@dataclass(frozen=True, slots=True)
class ScreenRect:
    element_id: str
    x0: float
    y0: float
    x1: float
    y1: float
    kind: str = "geometry"
    label: str = ""
    intentional_group: str | None = None

    def __post_init__(self) -> None:
        if not self.element_id.strip():
            raise ValueError("element_id must not be empty")
        values = (self.x0, self.y0, self.x1, self.y1)
        if not all(math.isfinite(v) for v in values):
            raise ValueError("screen bounds must be finite")
        if self.x1 <= self.x0 or self.y1 <= self.y0:
            raise ValueError("screen bounds must have positive area")

    @property
    def width(self) -> float:
        return self.x1 - self.x0

    @property
    def height(self) -> float:
        return self.y1 - self.y0

    @property
    def is_text(self) -> bool:
        return self.kind in {"text", "equation", "label", "title", "caption"}

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class LayoutIssue:
    severity: Severity
    code: str
    element_id: str
    message: str
    other_element_id: str | None = None
    overlap_area_px2: float | None = None

    def to_dict(self) -> dict:
        return {
            "severity": self.severity.value,
            "code": self.code,
            "element_id": self.element_id,
            "message": self.message,
            "other_element_id": self.other_element_id,
            "overlap_area_px2": self.overlap_area_px2,
        }


@dataclass(slots=True)
class LayoutReport:
    width_px: int
    height_px: int
    safe_margin_px: float
    rectangles: list[ScreenRect] = field(default_factory=list)
    issues: list[LayoutIssue] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return not any(i.severity == Severity.CRITICAL for i in self.issues)

    @property
    def approved(self) -> bool:
        return not any(i.severity in {Severity.CRITICAL, Severity.HIGH} for i in self.issues)

    def to_dict(self) -> dict:
        return {
            "schema": "dft-studio.layout-report.v1",
            "resolution_px": [self.width_px, self.height_px],
            "safe_margin_px": self.safe_margin_px,
            "passed": self.passed,
            "approved": self.approved,
            "rectangles": [r.to_dict() for r in self.rectangles],
            "issues": [i.to_dict() for i in self.issues],
        }

    def write_json(self, path: str | Path) -> Path:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(self.to_dict(), indent=2) + "\n", encoding="utf-8")
        return target


def screen_rect_from_points(
    element_id: str,
    points: np.ndarray,
    *,
    project_to_screen: Callable[[np.ndarray], np.ndarray],
    kind: str = "geometry",
    label: str = "",
    intentional_group: str | None = None,
    minimum_extent_px: float = 0.5,
) -> ScreenRect:
    """Measure bounds after the final camera transform; do not clip overflow."""
    data = np.asarray(points, dtype=float)
    if data.ndim != 2 or data.shape[0] == 0 or data.shape[1] not in (2, 3):
        raise ValueError("points must be a non-empty (n,2) or (n,3) array")
    projected = np.asarray(project_to_screen(data), dtype=float)
    if projected.ndim != 2 or projected.shape[0] != len(data) or projected.shape[1] < 2:
        raise ValueError("project_to_screen must return n screen points")
    if not np.isfinite(projected[:, :2]).all():
        raise ValueError("projected points must be finite")
    low, high = projected[:, :2].min(axis=0), projected[:, :2].max(axis=0)
    for axis in range(2):
        if high[axis] - low[axis] < minimum_extent_px:
            center = (high[axis] + low[axis]) / 2
            low[axis], high[axis] = center - minimum_extent_px / 2, center + minimum_extent_px / 2
    return ScreenRect(
        element_id,
        float(low[0]),
        float(low[1]),
        float(high[0]),
        float(high[1]),
        kind,
        label,
        intentional_group,
    )


def camera_frame_projector(
    *,
    frame_left: float,
    frame_top: float,
    frame_width: float,
    frame_height: float,
    width_px: int,
    height_px: int,
) -> Callable[[np.ndarray], np.ndarray]:
    """Orthographic 2D projector. 3D/oblique views must supply renderer projection."""
    if min(frame_width, frame_height, width_px, height_px) <= 0:
        raise ValueError("frame and output dimensions must be positive")

    def project(points: np.ndarray) -> np.ndarray:
        pts = np.asarray(points, dtype=float)
        x = (pts[:, 0] - frame_left) / frame_width * width_px
        y = (frame_top - pts[:, 1]) / frame_height * height_px
        return np.column_stack((x, y))

    return project


class LayoutValidator:
    TEXT_KINDS = {"text", "equation", "label", "title", "caption"}

    def __init__(
        self,
        *,
        width_px: int,
        height_px: int,
        safe_margin_fraction: float = 0.045,
        minimum_spacing_px: float = 8.0,
        minimum_text_height_px: float = 12.0,
        raster_edge_tolerance_px: float = 1.0,
        dense_warning_count: int = 48,
    ) -> None:
        if min(width_px, height_px) <= 0:
            raise ValueError("canvas dimensions must be positive")
        if not 0 <= safe_margin_fraction < 0.25:
            raise ValueError("safe margin must be in [0,0.25)")
        if min(minimum_spacing_px, raster_edge_tolerance_px) < 0 or minimum_text_height_px <= 0:
            raise ValueError("invalid spacing or text-size threshold")
        self.width_px, self.height_px = int(width_px), int(height_px)
        self.safe_margin_px = min(width_px, height_px) * safe_margin_fraction
        self.minimum_spacing_px = float(minimum_spacing_px)
        self.minimum_text_height_px = float(minimum_text_height_px)
        self.raster_edge_tolerance_px = float(raster_edge_tolerance_px)
        self.dense_warning_count = int(dense_warning_count)

    def validate(self, rectangles: Iterable[ScreenRect]) -> LayoutReport:
        try:
            from shapely.geometry import box
            from shapely.strtree import STRtree
        except ImportError as exc:
            raise RuntimeError(
                "Install requirements/visual-engineering.txt for Shapely checks"
            ) from exc
        rects = list(rectangles)
        if len({r.element_id for r in rects}) != len(rects):
            raise ValueError("screen element IDs must be unique")
        report = LayoutReport(self.width_px, self.height_px, self.safe_margin_px, rects)
        safe = self.safe_margin_px
        for rect in rects:
            outside = (
                rect.x0 < 0 or rect.y0 < 0 or rect.x1 > self.width_px or rect.y1 > self.height_px
            )
            if outside:
                report.issues.append(
                    LayoutIssue(
                        Severity.CRITICAL if rect.is_text else Severity.HIGH,
                        "OUTSIDE_CANVAS",
                        rect.element_id,
                        "Element extends beyond the rendered canvas.",
                    )
                )
            else:
                tol = self.raster_edge_tolerance_px
                if (
                    rect.x0 < safe - tol
                    or rect.y0 < safe - tol
                    or rect.x1 > self.width_px - safe + tol
                    or rect.y1 > self.height_px - safe + tol
                ):
                    report.issues.append(
                        LayoutIssue(
                            Severity.HIGH if rect.is_text else Severity.MEDIUM,
                            "OUTSIDE_SAFE_AREA",
                            rect.element_id,
                            "Element enters screen-safe margin.",
                        )
                    )
            if rect.is_text and rect.height < self.minimum_text_height_px:
                report.issues.append(
                    LayoutIssue(
                        Severity.HIGH,
                        "TEXT_TOO_SMALL",
                        rect.element_id,
                        (
                            f"Rendered text bounds {rect.height:.1f}px below "
                            f"{self.minimum_text_height_px:.1f}px."
                        ),
                    )
                )
        shapes = [box(r.x0, r.y0, r.x1, r.y1) for r in rects]
        if shapes:
            tree = STRtree(shapes)
            for i, shape in enumerate(shapes):
                for raw_j in tree.query(shape, predicate="intersects"):
                    j = int(raw_j)
                    if j <= i:
                        continue
                    a, b = rects[i], rects[j]
                    if a.intentional_group and a.intentional_group == b.intentional_group:
                        continue
                    if a.kind == "background" or b.kind == "background":
                        continue
                    area = float(shape.intersection(shapes[j]).area)
                    if area <= 0.5:
                        continue
                    at, bt = a.kind in self.TEXT_KINDS, b.kind in self.TEXT_KINDS
                    if at and bt:
                        severity = Severity.CRITICAL
                    elif at or bt:
                        severity = Severity.HIGH
                    else:
                        severity = Severity.MEDIUM
                    report.issues.append(
                        LayoutIssue(
                            severity,
                            "ELEMENT_COLLISION",
                            a.element_id,
                            f"{a.label or a.kind} intersects {b.label or b.kind}.",
                            b.element_id,
                            area,
                        )
                    )
                if self.minimum_spacing_px:
                    for raw_j in tree.query(
                        shape.buffer(self.minimum_spacing_px), predicate="intersects"
                    ):
                        j = int(raw_j)
                        if j <= i or shape.intersects(shapes[j]):
                            continue
                        a, b = rects[i], rects[j]
                        if a.intentional_group and a.intentional_group == b.intentional_group:
                            continue
                        if (
                            a.kind == "background"
                            or b.kind == "background"
                            or not (a.is_text or b.is_text)
                        ):
                            continue
                        if shape.distance(shapes[j]) < self.minimum_spacing_px:
                            report.issues.append(
                                LayoutIssue(
                                    Severity.MEDIUM,
                                    "INSUFFICIENT_SPACING",
                                    a.element_id,
                                    "Text is too close to adjacent content.",
                                    b.element_id,
                                )
                            )
        if len(rects) > self.dense_warning_count:
            report.issues.append(
                LayoutIssue(
                    Severity.WARNING,
                    "HIGH_ELEMENT_DENSITY",
                    "__frame__",
                    (
                        f"{len(rects)} elements exceed the density threshold "
                        f"{self.dense_warning_count}."
                    ),
                )
            )
        return report


def measure_pillow_text(text: str, *, font_path: str | Path, font_size_px: int) -> dict:
    """Return actual glyph bounds and advance from Pillow, not nominal font metrics."""
    from PIL import ImageFont

    font = ImageFont.truetype(str(font_path), font_size_px)
    bbox = font.getbbox(text)
    return {
        "text": text,
        "bbox": bbox,
        "width_px": bbox[2] - bbox[0],
        "height_px": bbox[3] - bbox[1],
        "advance_px": font.getlength(text),
    }


@dataclass(frozen=True, slots=True)
class LabelRequest:
    element_id: str
    width_px: float
    height_px: float
    anchor_x_px: float
    anchor_y_px: float
    gap_px: float = 10.0
    priority: int = 0


def solve_label_positions(
    requests: Sequence[LabelRequest],
    *,
    width_px: int,
    height_px: int,
    safe_margin_px: float = 48.0,
) -> tuple[list[ScreenRect], list[str]]:
    """Try right/above/left/below positions under Kiwi constraints and Shapely collision checks."""
    from kiwisolver import Solver, Variable, strength
    from shapely.geometry import box

    occupied = []
    placed, rejected = [], []
    for req in sorted(requests, key=lambda item: (-item.priority, item.element_id)):
        candidates = (
            (
                "right",
                req.anchor_x_px + req.gap_px,
                req.anchor_y_px - req.height_px / 2,
            ),
            (
                "above",
                req.anchor_x_px - req.width_px / 2,
                req.anchor_y_px - req.height_px - req.gap_px,
            ),
            (
                "left",
                req.anchor_x_px - req.width_px - req.gap_px,
                req.anchor_y_px - req.height_px / 2,
            ),
            (
                "below",
                req.anchor_x_px - req.width_px / 2,
                req.anchor_y_px + req.gap_px,
            ),
        )
        chosen = None
        for _name, cx, cy in candidates:
            x, y, solver = Variable("x"), Variable("y"), Solver()
            solver.addConstraint((x >= safe_margin_px) | strength.required)
            solver.addConstraint((y >= safe_margin_px) | strength.required)
            solver.addConstraint(
                (x + req.width_px <= width_px - safe_margin_px) | strength.required
            )
            solver.addConstraint(
                (y + req.height_px <= height_px - safe_margin_px) | strength.required
            )
            solver.addConstraint((x == cx) | strength.strong)
            solver.addConstraint((y == cy) | strength.strong)
            solver.updateVariables()
            rect = ScreenRect(
                req.element_id,
                x.value(),
                y.value(),
                x.value() + req.width_px,
                y.value() + req.height_px,
                "label",
            )
            shape = box(rect.x0, rect.y0, rect.x1, rect.y1)
            if any(shape.intersects(other) for other in occupied):
                continue
            chosen = rect
            occupied.append(shape)
            break
        if chosen is None:
            rejected.append(req.element_id)
        else:
            placed.append(chosen)
    return placed, rejected
