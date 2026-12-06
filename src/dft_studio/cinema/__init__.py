"""Reusable object-oriented cinematic engine for DFT-STUDIO."""

from dft_studio.cinema.artifact_cache import ArrayArtifactCache, CacheStats
from dft_studio.cinema.audio_signature import FrequencySignature, HarmonicPartial
from dft_studio.cinema.base import BaseShot, BaseTransition
from dft_studio.cinema.camera import CameraKeyframe, KeyframedCameraRig
from dft_studio.cinema.complex_color import (
    ComplexFieldColorMapper,
    ComplexFieldScale,
    ComplexFieldVisual,
)
from dft_studio.cinema.field_geometry import (
    DivergingFieldPalette,
    DivergingFieldScale,
    PerspectiveProjection,
    ProjectedCoordinates,
)
from dft_studio.cinema.layout import CollisionEngine, LayoutCollisionError, Placement
from dft_studio.cinema.layouts import (
    FreeformLayout,
    GridLayout,
    HeroWithInsetsLayout,
    LayoutError,
    LayoutTransition,
    MosaicLayout,
    NormalizedRect,
    ViewportPlacement,
)
from dft_studio.cinema.models import FrameContext, Rect, ShotSpec, TimeRange
from dft_studio.cinema.renderfarm import (
    ChunkPlan,
    ChunkedRenderFarm,
    FrameChunk,
    RenderFarmError,
    RenderJob,
    RenderJobResult,
    ffprobe_frame_validator,
    jobs_for_chunk_script,
)
from dft_studio.cinema.rendering import CompositionalShotRenderer, FrameRenderError
from dft_studio.cinema.scene_graph import (
    BarChartNode,
    HeatmapNode,
    LegacyLayerNode,
    PlotNode,
    PlotSeries,
    PolylineNode,
    RasterImageNode,
    SceneGraph,
    StaticRasterCacheStats,
    TextNode,
    ViewportContext,
    ViewportSpec,
)
from dft_studio.cinema.timeline import (
    CinematicTimeline,
    TimelinePosition,
    TimelineValidationError,
)
from dft_studio.cinema.transitions import LaplaceToZMap, LaplaceToZTransition
from dft_studio.cinema.typography import (
    EquationSpec,
    FrameCompositor,
    MathematicalGutter,
    STIXMathRenderer,
    TypographyPanelSpec,
)

__all__ = [
    "ArrayArtifactCache",
    "BarChartNode",
    "BaseShot",
    "BaseTransition",
    "CacheStats",
    "CameraKeyframe",
    "ChunkPlan",
    "ChunkedRenderFarm",
    "CinematicTimeline",
    "CollisionEngine",
    "CompositionalShotRenderer",
    "ComplexFieldColorMapper",
    "ComplexFieldScale",
    "ComplexFieldVisual",
    "DivergingFieldPalette",
    "DivergingFieldScale",
    "EquationSpec",
    "FrameChunk",
    "FrameCompositor",
    "FrameContext",
    "FrameRenderError",
    "FreeformLayout",
    "FrequencySignature",
    "GridLayout",
    "HarmonicPartial",
    "HeatmapNode",
    "HeroWithInsetsLayout",
    "KeyframedCameraRig",
    "LaplaceToZMap",
    "LaplaceToZTransition",
    "LayoutCollisionError",
    "LayoutError",
    "LayoutTransition",
    "LegacyLayerNode",
    "MathematicalGutter",
    "MosaicLayout",
    "NormalizedRect",
    "PerspectiveProjection",
    "Placement",
    "PlotNode",
    "PlotSeries",
    "PolylineNode",
    "ProjectedCoordinates",
    "RasterImageNode",
    "Rect",
    "RenderFarmError",
    "RenderJob",
    "RenderJobResult",
    "STIXMathRenderer",
    "SceneGraph",
    "StaticRasterCacheStats",
    "ShotSpec",
    "TextNode",
    "TimeRange",
    "TimelinePosition",
    "TimelineValidationError",
    "TypographyPanelSpec",
    "ViewportContext",
    "ViewportPlacement",
    "ViewportSpec",
    "ffprobe_frame_validator",
    "jobs_for_chunk_script",
]
