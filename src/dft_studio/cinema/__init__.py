"""Reusable object-oriented cinematic engine for DFT-STUDIO.

The package defines stable contracts and reusable primitives. Individual shots
are assembled from mathematical models, simulations, visual layers, camera rigs,
transitions, audio motifs and validation rules.
"""

from dft_studio.cinema.models import FrameContext, Rect, ShotSpec, TimeRange

__all__ = ["FrameContext", "Rect", "ShotSpec", "TimeRange"]
