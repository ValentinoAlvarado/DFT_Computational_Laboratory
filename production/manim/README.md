# Manim production prototypes

Install the optional dependency with:

    uv sync --extra dev --extra cinema

Render a draft scene with:

    uv run manim -pql production/manim/scenes/dft_orthogonality.py DFTOrthogonality

Current scenes:
- DFTOrthogonality: roots of unity and vector cancellation.
- SpectralLeakage: a synthetic off-bin tone and padded frequency grid.
- ZPlaneStability: illustrative pole locations relative to the unit circle.
- MovingAverageNotches: generic FIR cascade response.

These scenes are prototypes. They have only been syntax-checked; no render, timing, typography or scientific visual review is claimed. Scene geometry is explanatory and must not be confused with measured research data.
