"""Deterministic anonymous line-art portrait used as the first Fourier pilot target."""

from __future__ import annotations

import numpy as np

from dft_studio.visualization.fourier_drawing import ContourPath

_CYAN = "#54D9D1"
_BLUE = "#62AEEB"
_GOLD = "#E8C77A"
_CORAL = "#F08C78"
_WHITE = "#E8F1F6"


def _cubic_path(
    path_id: str,
    start: tuple[float, float],
    segments: list[tuple[tuple[float, float], tuple[float, float], tuple[float, float]]],
    *,
    closed: bool,
    group: str,
    role: str,
    color: str,
    samples_per_segment: int = 42,
) -> ContourPath:
    points: list[np.ndarray] = []
    p0 = np.asarray(start, dtype=np.float64)
    for control_a, control_b, end in segments:
        p1 = np.asarray(control_a, dtype=np.float64)
        p2 = np.asarray(control_b, dtype=np.float64)
        p3 = np.asarray(end, dtype=np.float64)
        t = np.linspace(0.0, 1.0, samples_per_segment, endpoint=False)
        curve = (
            ((1.0 - t) ** 3)[:, None] * p0
            + (3.0 * (1.0 - t) ** 2 * t)[:, None] * p1
            + (3.0 * (1.0 - t) * t**2)[:, None] * p2
            + (t**3)[:, None] * p3
        )
        points.extend(curve)
        p0 = p3
    points.append(p0)
    result = np.asarray(points, dtype=np.float64)
    if closed and np.linalg.norm(result[-1] - result[0]) < 1e-8:
        result = result[:-1]
    return ContourPath(path_id, result, closed, group, role, color)


def build_reference_portrait(*, samples_per_segment: int = 42) -> list[ContourPath]:
    """Return independent portrait strokes in reveal order; no identifiable person."""
    n = samples_per_segment
    return [
        _cubic_path(
            "face_outline",
            (-0.05, 3.38),
            [
                ((-0.70, 3.76), (-1.48, 3.35), (-1.73, 2.72)),
                ((-1.94, 2.12), (-1.83, 1.32), (-1.66, 0.58)),
                ((-1.48, -0.12), (-1.15, -0.95), (-0.70, -1.52)),
                ((-0.42, -1.83), (-0.20, -2.08), (0.00, -2.12)),
                ((0.20, -2.08), (0.42, -1.83), (0.70, -1.52)),
                ((1.15, -0.95), (1.48, -0.12), (1.66, 0.58)),
                ((1.83, 1.32), (1.94, 2.12), (1.73, 2.72)),
                ((1.48, 3.35), (0.70, 3.76), (-0.05, 3.38)),
            ],
            closed=True,
            group="silhouette",
            role="face-outline",
            color=_WHITE,
            samples_per_segment=n,
        ),
        _cubic_path(
            "hair_cap",
            (-1.70, 0.78),
            [
                ((-2.10, 1.75), (-2.02, 2.90), (-1.25, 3.55)),
                ((-0.65, 4.08), (0.55, 4.05), (1.27, 3.55)),
                ((2.02, 2.90), (2.10, 1.75), (1.70, 0.78)),
            ],
            closed=False,
            group="hair",
            role="hairline",
            color=_BLUE,
            samples_per_segment=n,
        ),
        _cubic_path(
            "left_ear",
            (-1.66, 0.75),
            [
                ((-2.05, 0.96), (-2.18, 0.48), (-2.06, 0.02)),
                ((-1.98, -0.40), (-1.76, -0.58), (-1.59, -0.30)),
                ((-1.50, 0.05), (-1.55, 0.47), (-1.66, 0.75)),
            ],
            closed=True,
            group="face-detail",
            role="ear-outline",
            color=_BLUE,
            samples_per_segment=n,
        ),
        _cubic_path(
            "right_ear",
            (1.66, 0.75),
            [
                ((2.05, 0.96), (2.18, 0.48), (2.06, 0.02)),
                ((1.98, -0.40), (1.76, -0.58), (1.59, -0.30)),
                ((1.50, 0.05), (1.55, 0.47), (1.66, 0.75)),
            ],
            closed=True,
            group="face-detail",
            role="ear-outline",
            color=_BLUE,
            samples_per_segment=n,
        ),
        _cubic_path(
            "left_brow",
            (-1.22, 1.16),
            [((-0.98, 1.36), (-0.62, 1.37), (-0.30, 1.20))],
            closed=False,
            group="expression",
            role="eyebrow",
            color=_GOLD,
            samples_per_segment=n,
        ),
        _cubic_path(
            "right_brow",
            (0.30, 1.20),
            [((0.62, 1.37), (0.98, 1.36), (1.22, 1.16))],
            closed=False,
            group="expression",
            role="eyebrow",
            color=_GOLD,
            samples_per_segment=n,
        ),
        _cubic_path(
            "left_eye",
            (-1.18, 0.72),
            [
                ((-0.96, 0.98), (-0.56, 0.98), (-0.34, 0.72)),
                ((-0.58, 0.48), (-0.94, 0.48), (-1.18, 0.72)),
            ],
            closed=True,
            group="expression",
            role="eye-outline",
            color=_CYAN,
            samples_per_segment=n,
        ),
        _cubic_path(
            "right_eye",
            (0.34, 0.72),
            [
                ((0.56, 0.98), (0.96, 0.98), (1.18, 0.72)),
                ((0.94, 0.48), (0.58, 0.48), (0.34, 0.72)),
            ],
            closed=True,
            group="expression",
            role="eye-outline",
            color=_CYAN,
            samples_per_segment=n,
        ),
        _cubic_path(
            "left_iris",
            (-0.90, 0.71),
            [
                ((-0.90, 0.84), (-0.72, 0.84), (-0.72, 0.71)),
                ((-0.72, 0.58), (-0.90, 0.58), (-0.90, 0.71)),
            ],
            closed=True,
            group="expression",
            role="iris",
            color=_GOLD,
            samples_per_segment=n,
        ),
        _cubic_path(
            "right_iris",
            (0.72, 0.71),
            [
                ((0.72, 0.84), (0.90, 0.84), (0.90, 0.71)),
                ((0.90, 0.58), (0.72, 0.58), (0.72, 0.71)),
            ],
            closed=True,
            group="expression",
            role="iris",
            color=_GOLD,
            samples_per_segment=n,
        ),
        _cubic_path(
            "nose",
            (0.04, 0.98),
            [
                ((0.04, 0.45), (0.27, 0.03), (0.30, -0.30)),
                ((0.30, -0.43), (0.12, -0.49), (-0.16, -0.38)),
            ],
            closed=False,
            group="expression",
            role="nose-bridge-and-tip",
            color=_CORAL,
            samples_per_segment=n,
        ),
        _cubic_path(
            "mouth_outline",
            (-0.62, -0.91),
            [
                ((-0.32, -0.70), (-0.12, -0.68), (0.00, -0.77)),
                ((0.12, -0.68), (0.32, -0.70), (0.62, -0.91)),
                ((0.35, -1.18), (0.12, -1.22), (0.00, -1.13)),
                ((-0.12, -1.22), (-0.35, -1.18), (-0.62, -0.91)),
            ],
            closed=True,
            group="expression",
            role="mouth",
            color=_CORAL,
            samples_per_segment=n,
        ),
        _cubic_path(
            "mouth_crease",
            (-0.42, -0.94),
            [((-0.18, -0.88), (0.18, -0.88), (0.42, -0.94))],
            closed=False,
            group="expression",
            role="mouth-detail",
            color=_GOLD,
            samples_per_segment=n,
        ),
        _cubic_path(
            "left_neck",
            (-0.70, -1.48),
            [((-0.72, -1.95), (-0.78, -2.34), (-0.95, -2.57))],
            closed=False,
            group="neck",
            role="neck-contour",
            color=_BLUE,
            samples_per_segment=n,
        ),
        _cubic_path(
            "right_neck",
            (0.70, -1.48),
            [((0.72, -1.95), (0.78, -2.34), (0.95, -2.57))],
            closed=False,
            group="neck",
            role="neck-contour",
            color=_BLUE,
            samples_per_segment=n,
        ),
        _cubic_path(
            "collar",
            (-1.36, -3.12),
            [
                ((-1.18, -2.70), (-0.72, -2.54), (-0.48, -2.55)),
                ((-0.20, -2.62), (0.20, -2.62), (0.48, -2.55)),
                ((0.72, -2.54), (1.18, -2.70), (1.36, -3.12)),
            ],
            closed=False,
            group="neck",
            role="collar",
            color=_BLUE,
            samples_per_segment=n,
        ),
    ]
