"""Reusable object-oriented cinematic engine for DFT-STUDIO."""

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
from dft_studio.cinema.models import FrameContext, Rect, ShotSpec, TimeRange
from dft_studio.cinema.rendering import CompositionalShotRenderer, FrameRenderError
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
    "BaseShot",
    "BaseTransition",
    "CameraKeyframe",
    "CinematicTimeline",
    "CollisionEngine",
    "CompositionalShotRenderer",
    "ComplexFieldColorMapper",
    "ComplexFieldScale",
    "ComplexFieldVisual",
    "DivergingFieldPalette",
    "DivergingFieldScale",
    "EquationSpec",
    "FrameCompositor",
    "FrameContext",
    "FrameRenderError",
    "FrequencySignature",
    "HarmonicPartial",
    "KeyframedCameraRig",
    "LaplaceToZMap",
    "LaplaceToZTransition",
    "LayoutCollisionError",
    "MathematicalGutter",
    "PerspectiveProjection",
    "Placement",
    "ProjectedCoordinates",
    "Rect",
    "STIXMathRenderer",
    "ShotSpec",
    "TimeRange",
    "TimelinePosition",
    "TimelineValidationError",
    "TypographyPanelSpec",
]
