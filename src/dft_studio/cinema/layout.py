"""Deterministic screen-space collision checks for equations and geometry."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from dft_studio.cinema.models import Rect


class LayoutCollisionError(RuntimeError):
    """Raised when no approved non-colliding placement exists."""


@dataclass(frozen=True, slots=True)
class Placement:
    item_id: str
    bounds: Rect
    scale: float = 1.0


class CollisionEngine:
    """Choose a measured candidate rectangle without covering protected content."""

    def __init__(self, minimum_gap_px: float = 12.0) -> None:
        if minimum_gap_px < 0:
            raise ValueError("minimum_gap_px must be non-negative.")
        self.minimum_gap_px = minimum_gap_px

    def is_clear(self, candidate: Rect, obstacles: Sequence[Rect]) -> bool:
        return not any(
            candidate.intersects(obstacle, self.minimum_gap_px)
            for obstacle in obstacles
        )

    def place(
        self,
        item_id: str,
        candidates: Sequence[Placement],
        obstacles: Sequence[Rect],
    ) -> Placement:
        """Return the first safe layout candidate; never silently overlay content."""
        for candidate in candidates:
            if candidate.item_id != item_id:
                raise ValueError("Candidate item_id does not match requested item.")
            if self.is_clear(candidate.bounds, obstacles):
                return candidate
        raise LayoutCollisionError(
            f"No safe placement for {item_id!r}; provide a smaller formula, "
            "alternate gutter or camera-safe repositioning."
        )

    def validate_frame(
        self,
        placements: Sequence[Placement],
        protected_geometry: Sequence[Rect],
    ) -> tuple[str, ...]:
        errors: list[str] = []
        for placement in placements:
            if not self.is_clear(placement.bounds, protected_geometry):
                errors.append(f"{placement.item_id} collides with protected geometry.")
        for index, left in enumerate(placements):
            for right in placements[index + 1:]:
                if left.bounds.intersects(right.bounds, self.minimum_gap_px):
                    errors.append(f"{left.item_id} collides with {right.item_id}.")
        return tuple(errors)
