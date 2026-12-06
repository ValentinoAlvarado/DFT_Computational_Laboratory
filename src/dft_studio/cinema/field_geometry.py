"""Reusable perspective projection and scalar-field color geometry."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]
RGBAArray = NDArray[np.uint8]


def _unit(vector: FloatArray) -> FloatArray:
    magnitude = float(np.linalg.norm(vector))
    if magnitude <= 1e-12:
        raise ValueError("Camera basis cannot contain a zero-length vector.")
    return vector / magnitude


@dataclass(frozen=True, slots=True)
class ProjectedCoordinates:
    """Pixel coordinates and camera-space depth for a projected point grid."""

    pixels: FloatArray
    depth: FloatArray
    visible: NDArray[np.bool_]


@dataclass(frozen=True, slots=True)
class PerspectiveProjection:
    """Perspective projector independent of any particular graphics backend."""

    center_px: tuple[float, float]
    focal_length_px: float = 980.0
    near_plane: float = 0.08

    def __post_init__(self) -> None:
        if self.focal_length_px <= 0:
            raise ValueError("focal_length_px must be positive.")
        if self.near_plane <= 0:
            raise ValueError("near_plane must be positive.")

    def project(
        self,
        points: FloatArray,
        camera_state: dict[str, object],
    ) -> ProjectedCoordinates:
        """Project an arbitrary (..., 3) world-space grid to pixel coordinates."""
        world = np.asarray(points, dtype=np.float64)
        if world.ndim < 2 or world.shape[-1] != 3:
            raise ValueError("points must have shape (..., 3).")
        position = np.asarray(camera_state["position"], dtype=np.float64)
        target = np.asarray(camera_state["target"], dtype=np.float64)
        if position.shape != (3,) or target.shape != (3,):
            raise ValueError("Camera position and target must be three-dimensional.")
        forward = _unit(target - position)
        world_up = np.array([0.0, 0.0, 1.0], dtype=np.float64)
        right = _unit(np.cross(forward, world_up))
        camera_up = _unit(np.cross(right, forward))
        relative = world.reshape(-1, 3) - position[None, :]
        depth = relative @ forward
        visible = depth > self.near_plane
        safe_depth = np.maximum(depth, self.near_plane)
        px = self.center_px[0] + self.focal_length_px * (relative @ right) / safe_depth
        py = self.center_px[1] - self.focal_length_px * (relative @ camera_up) / safe_depth
        pixel_grid = np.stack((px, py), axis=-1).reshape(world.shape[:-1] + (2,))
        return ProjectedCoordinates(
            pixels=pixel_grid,
            depth=depth.reshape(world.shape[:-1]),
            visible=visible.reshape(world.shape[:-1]),
        )


@dataclass(frozen=True, slots=True)
class DivergingFieldScale:
    """Calibration for a signed scalar field; zero is the neutral midpoint."""

    minimum: float = -1.25
    maximum: float = 1.25
    neutral: tuple[int, int, int] = (26, 36, 49)
    negative: tuple[int, int, int] = (43, 147, 220)
    positive: tuple[int, int, int] = (255, 157, 61)
    exponent: float = 0.72

    def __post_init__(self) -> None:
        if not self.minimum < 0 < self.maximum:
            raise ValueError("A diverging scale must straddle zero.")
        if self.exponent <= 0:
            raise ValueError("exponent must be positive.")


class DivergingFieldPalette:
    """Encode a signed field with blue/neutral/amber, not complex phase."""

    def __init__(self, scale: DivergingFieldScale | None = None) -> None:
        self.scale = scale or DivergingFieldScale()

    def map(self, values: FloatArray, opacity: float = 1.0) -> RGBAArray:
        scalar = np.asarray(values, dtype=np.float64)
        if not np.all(np.isfinite(scalar)):
            raise ValueError("Scalar field contains non-finite values.")
        if not 0.0 <= opacity <= 1.0:
            raise ValueError("opacity must be in [0, 1].")
        normalized = np.where(
            scalar < 0,
            np.clip(scalar / abs(self.scale.minimum), -1.0, 0.0),
            np.clip(scalar / self.scale.maximum, 0.0, 1.0),
        )
        target = np.where(
            (normalized < 0)[..., None],
            np.asarray(self.scale.negative, dtype=np.float64),
            np.asarray(self.scale.positive, dtype=np.float64),
        )
        neutral = np.asarray(self.scale.neutral, dtype=np.float64)
        blend = np.abs(normalized) ** self.scale.exponent
        rgb = neutral + blend[..., None] * (target - neutral)
        alpha = np.full((*scalar.shape, 1), round(255 * opacity), dtype=np.float64)
        return np.concatenate((np.rint(np.clip(rgb, 0, 255)), alpha), axis=-1).astype(np.uint8)
