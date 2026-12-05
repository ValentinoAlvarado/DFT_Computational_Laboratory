"""Shared semantic design tokens for technical sheets, scientific figures and film."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class ColorRole(StrEnum):
    ORIGINAL = "original"
    MODEL = "model"
    RECONSTRUCTION = "reconstruction"
    ERROR = "error"
    POSITIVE_HARMONIC = "positive_harmonic"
    NEGATIVE_HARMONIC = "negative_harmonic"
    AXIS = "axis"
    REFERENCE = "reference"
    ACTIVE = "active"
    AUXILIARY = "auxiliary"


@dataclass(frozen=True, slots=True)
class SemanticPalette:
    original: str = "#D9E2EA"
    model: str = "#46B9D2"
    reconstruction: str = "#39B99A"
    error: str = "#D9687E"
    positive_harmonic: str = "#4F9BCB"
    negative_harmonic: str = "#D98B50"
    axis: str = "#718397"
    reference: str = "#C8A96A"
    active: str = "#F3F6F8"
    auxiliary: str = "#8493A4"

    def color(self, role: ColorRole | str) -> str:
        return str(getattr(self, ColorRole(role).value))


@dataclass(frozen=True, slots=True)
class StrokeHierarchy:
    """Nominal line widths for a 1920×1080 cinematic frame."""

    primary_px: float = 3.2
    secondary_px: float = 1.9
    construction_px: float = 0.85
    axis_px: float = 1.15
    dimension_px: float = 1.0
    active_px: float = 4.2
    reference_px: float = 1.35

    def scaled(self, output_height_px: int) -> StrokeHierarchy:
        if output_height_px <= 0:
            raise ValueError("output_height_px must be positive.")
        scale = output_height_px / 1080.0
        return StrokeHierarchy(
            self.primary_px * scale,
            self.secondary_px * scale,
            self.construction_px * scale,
            self.axis_px * scale,
            self.dimension_px * scale,
            self.active_px * scale,
            self.reference_px * scale,
        )


@dataclass(frozen=True, slots=True)
class TypographyScale:
    title_px: float = 38.0
    section_px: float = 26.0
    body_px: float = 19.0
    annotation_px: float = 15.0
    footnote_px: float = 12.0

    def scaled(self, output_height_px: int) -> TypographyScale:
        if output_height_px <= 0:
            raise ValueError("output_height_px must be positive.")
        scale = output_height_px / 1080.0
        return TypographyScale(
            self.title_px * scale,
            self.section_px * scale,
            self.body_px * scale,
            self.annotation_px * scale,
            self.footnote_px * scale,
        )


@dataclass(frozen=True, slots=True)
class LayoutGrid:
    width_px: int
    height_px: int
    columns: int = 12
    gutter_px: float = 24.0
    safe_margin_fraction: float = 0.045

    def __post_init__(self) -> None:
        if min(self.width_px, self.height_px, self.columns) <= 0:
            raise ValueError("Grid dimensions and columns must be positive.")
        if self.gutter_px < 0 or not 0 <= self.safe_margin_fraction < 0.25:
            raise ValueError("Invalid grid gutter or safe margin.")

    @property
    def safe_bounds(self) -> tuple[float, float, float, float]:
        margin = min(self.width_px, self.height_px) * self.safe_margin_fraction
        return (margin, margin, self.width_px - margin, self.height_px - margin)

    @property
    def column_width_px(self) -> float:
        usable = self.width_px - 2 * self.safe_bounds[0]
        gutters = (self.columns - 1) * self.gutter_px
        return max(0.0, (usable - gutters) / self.columns)

    def column_bounds(self, start: int, span: int = 1) -> tuple[float, float]:
        if start < 0 or span < 1 or start + span > self.columns:
            raise ValueError("Requested grid columns fall outside the configured grid.")
        left = self.safe_bounds[0] + start * (self.column_width_px + self.gutter_px)
        right = left + span * self.column_width_px + (span - 1) * self.gutter_px
        return left, right


@dataclass(frozen=True, slots=True)
class ProductionProfile:
    name: str
    width: int
    height: int
    safe_margin_fraction: float
    uses_title_block: bool
    requires_figure_metadata: bool
    camera_motion_allowed: bool


ENGINEERING_SHEET = ProductionProfile("engineering_sheet", 4200, 2970, 0.035, True, True, False)
SCIENTIFIC_FIGURE = ProductionProfile("scientific_figure", 1920, 1200, 0.04, False, True, False)
CINEMATIC_FRAME = ProductionProfile("cinematic_frame", 1920, 1080, 0.045, False, False, True)


@dataclass(frozen=True, slots=True)
class VisualDesignSystem:
    palette: SemanticPalette = SemanticPalette()
    strokes: StrokeHierarchy = StrokeHierarchy()
    typography: TypographyScale = TypographyScale()

    def grid(self, profile: ProductionProfile, *, gutter_px: float = 24.0) -> LayoutGrid:
        return LayoutGrid(
            profile.width,
            profile.height,
            gutter_px=gutter_px,
            safe_margin_fraction=profile.safe_margin_fraction,
        )


DEFAULT_DESIGN_SYSTEM = VisualDesignSystem()
