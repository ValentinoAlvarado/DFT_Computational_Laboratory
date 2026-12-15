"""Low-overhead Manim rendering for dense head-to-tail phasor chains."""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from manim import Axes, VMobject, VGroup

from dft_studio.visualization.phasor_dynamics import (
    aggregate_phasor_vectors,
    phasor_chain_geometry,
)


def build_vector_only_phasor_chain(
    axes: Axes,
    components: Sequence[complex] | np.ndarray,
    *,
    harmonics: Sequence[int] | np.ndarray | None = None,
    scale: float = 1.0,
    width: float = 1.3,
    opacity: float = 0.86,
    max_vectors: int = 256,
    positive_color: str = "#45C8DF",
    negative_color: str = "#F1A45D",
    neutral_color: str = "#E9F6FA",
    resultant_color: str = "#FFFFFF",
) -> VGroup:
    """Render a complete chain using at most four VMobjects and no circle/dot objects.

    Dense chains are coarse-grained into consecutive block resultants before
    drawing. Their total remains exact, while the number of displayed segments
    is capped by max_vectors.
    """
    vectors = np.asarray(components, dtype=np.complex128)
    if vectors.ndim != 1 or vectors.size == 0:
        raise ValueError("components must be a non-empty one-dimensional array.")
    if not np.all(np.isfinite(vectors.real)) or not np.all(np.isfinite(vectors.imag)):
        raise ValueError("components must contain only finite values.")
    if not np.isfinite(scale) or scale <= 0.0:
        raise ValueError("scale must be positive and finite.")
    if not np.isfinite(width) or width <= 0.0:
        raise ValueError("width must be positive and finite.")
    if not np.isfinite(opacity) or not 0.0 <= opacity <= 1.0:
        raise ValueError("opacity must lie in [0, 1].")
    if isinstance(max_vectors, bool) or not isinstance(max_vectors, int) or max_vectors < 1:
        raise ValueError("max_vectors must be a positive integer.")

    sign_values: np.ndarray | None
    if harmonics is None:
        sign_values = None
    else:
        sign_values = np.asarray(harmonics)
        if sign_values.shape != vectors.shape or not np.issubdtype(sign_values.dtype, np.integer):
            raise ValueError("harmonics must be an integer array matching components.")

    if vectors.size > max_vectors:
        vectors = aggregate_phasor_vectors(vectors, max_vectors=max_vectors)
        sign_values = None

    starts, ends, endpoint = phasor_chain_geometry(vectors)
    origin_point = axes.c2p(0.0, 0.0)
    x_basis = axes.c2p(1.0, 0.0) - origin_point
    y_basis = axes.c2p(0.0, 1.0) - origin_point

    def to_point(value: complex) -> np.ndarray:
        return origin_point + scale * (value.real * x_basis + value.imag * y_basis)

    categories = (
        ("positive", positive_color),
        ("negative", negative_color),
        ("neutral", neutral_color),
    )
    result = VGroup()
    for category, color in categories:
        path = VMobject()
        for index, (start, end) in enumerate(zip(starts, ends, strict=True)):
            if sign_values is not None:
                harmonic = int(sign_values[index])
                selected = (
                    category == "positive"
                    and harmonic > 0
                    or category == "negative"
                    and harmonic < 0
                    or category == "neutral"
                    and harmonic == 0
                )
                if not selected:
                    continue
            elif category != "neutral":
                continue
            path.start_new_path(to_point(complex(start)))
            path.add_line_to(to_point(complex(end)))
        if path.get_num_curves() > 0:
            path.set_stroke(color=color, width=width, opacity=opacity)
            result.add(path)

    resultant = VMobject()
    if abs(endpoint) > 1e-12:
        resultant.start_new_path(origin_point)
        resultant.add_line_to(to_point(endpoint))
        resultant.set_stroke(
            color=resultant_color,
            width=width * 1.55,
            opacity=min(1.0, opacity + 0.08),
        )
        result.add(resultant)
    return result
