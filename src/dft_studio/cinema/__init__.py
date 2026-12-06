"""Reusable object-oriented cinematic engine for DFT-STUDIO."""

from dft_studio.cinema.camera import CameraKeyframe, KeyframedCameraRig
from dft_studio.cinema.complex_color import (
    ComplexFieldColorMapper,
    ComplexFieldScale,
    ComplexFieldVisual,
)
from dft_studio.cinema.models import FrameContext, Rect, ShotSpec, TimeRange
from dft_studio.cinema.transitions import LaplaceToZMap, LaplaceToZTransition

__all__ = [
    "CameraKeyframe",
    "ComplexFieldColorMapper",
    "ComplexFieldScale",
    "ComplexFieldVisual",
    "FrameContext",
    "KeyframedCameraRig",
    "LaplaceToZMap",
    "LaplaceToZTransition",
    "Rect",
    "ShotSpec",
    "TimeRange",
]
