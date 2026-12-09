"""CUDA perspective projection and diverging scalar-field color geometry."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy

FloatArray = NDArray[np.float64]
RGBAArray = NDArray[np.uint8]


def _unit(vector: FloatArray) -> FloatArray:
    torch = get_torch()
    values = torch.as_tensor(
        np.asarray(vector, dtype=np.float64),
        dtype=torch.float64,
        device=get_device(),
    )
    magnitude = torch.linalg.vector_norm(values)
    if float(magnitude.item()) <= 1e-12:
        raise ValueError("Camera basis cannot contain a zero-length vector.")
    return np.asarray(to_numpy(values / magnitude), dtype=np.float64)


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
        """Project a world-space grid to pixels using CUDA linear algebra."""
        world = np.asarray(points, dtype=np.float64)
        if world.ndim < 2 or world.shape[-1] != 3:
            raise ValueError("points must have shape (..., 3).")
        position = np.asarray(camera_state["position"], dtype=np.float64)
        target = np.asarray(camera_state["target"], dtype=np.float64)
        if position.shape != (3,) or target.shape != (3,):
            raise ValueError("Camera position and target must be three-dimensional.")
        torch = get_torch()
        device = get_device()
        position_t = torch.as_tensor(position, dtype=torch.float64, device=device)
        target_t = torch.as_tensor(target, dtype=torch.float64, device=device)
        world_t = torch.as_tensor(world, dtype=torch.float64, device=device)
        forward = target_t - position_t
        forward = forward / torch.clamp(torch.linalg.vector_norm(forward), min=1e-12)
        world_up = torch.tensor([0.0, 0.0, 1.0], dtype=torch.float64, device=device)
        right = torch.linalg.cross(forward, world_up, dim=0)
        right_norm = torch.linalg.vector_norm(right)
        if float(right_norm.item()) <= 1e-12:
            raise ValueError("Camera forward vector cannot be parallel to world up.")
        right = right / right_norm
        camera_up = torch.linalg.cross(right, forward, dim=0)
        camera_up = camera_up / torch.clamp(torch.linalg.vector_norm(camera_up), min=1e-12)
        relative = world_t.reshape(-1, 3) - position_t[None, :]
        depth = relative @ forward
        visible = depth > self.near_plane
        safe_depth = torch.clamp(depth, min=self.near_plane)
        px = self.center_px[0] + self.focal_length_px * (relative @ right) / safe_depth
        py = self.center_px[1] - self.focal_length_px * (relative @ camera_up) / safe_depth
        pixel_grid = torch.stack((px, py), dim=-1).reshape(*world.shape[:-1], 2)
        return ProjectedCoordinates(
            pixels=np.asarray(to_numpy(pixel_grid), dtype=np.float64),
            depth=np.asarray(to_numpy(depth.reshape(world.shape[:-1])), dtype=np.float64),
            visible=np.asarray(to_numpy(visible.reshape(world.shape[:-1])), dtype=np.bool_),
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
    """Encode a signed field with blue/neutral/amber using CUDA tensor kernels."""

    def __init__(self, scale: DivergingFieldScale | None = None) -> None:
        self.scale = scale or DivergingFieldScale()

    def map(self, values: FloatArray, opacity: float = 1.0) -> RGBAArray:
        if not 0.0 <= opacity <= 1.0:
            raise ValueError("opacity must be in [0, 1].")
        raw = np.asarray(values, dtype=np.float64)
        if not np.all(np.isfinite(raw)):
            raise ValueError("Scalar field contains non-finite values.")
        torch = get_torch()
        device = get_device()
        scalar = torch.as_tensor(raw, dtype=torch.float64, device=device)
        normalized = torch.where(
            scalar < 0,
            torch.clamp(scalar / abs(self.scale.minimum), -1.0, 0.0),
            torch.clamp(scalar / self.scale.maximum, 0.0, 1.0),
        )
        negative = torch.tensor(self.scale.negative, dtype=torch.float64, device=device)
        positive = torch.tensor(self.scale.positive, dtype=torch.float64, device=device)
        neutral = torch.tensor(self.scale.neutral, dtype=torch.float64, device=device)
        target = torch.where((normalized < 0)[..., None], negative, positive)
        blend = torch.abs(normalized).pow(self.scale.exponent)
        rgb = neutral + blend[..., None] * (target - neutral)
        rgb = torch.round(torch.clamp(rgb, 0.0, 255.0)).to(torch.uint8)
        alpha = torch.full(
            (*scalar.shape, 1),
            round(255 * opacity),
            dtype=torch.uint8,
            device=device,
        )
        rgba = torch.cat((rgb, alpha), dim=-1)
        return np.asarray(to_numpy(rgba), dtype=np.uint8)
