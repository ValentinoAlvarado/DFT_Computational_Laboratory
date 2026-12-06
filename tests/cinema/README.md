# Cinema engine test coverage

Run from the repository root:

    python -m pip install -e ".[dev]"
    python -m pytest tests/cinema -vv

The focused suite checks:
- Complex field phase/magnitude channel separation and cyclic phase boundaries.
- Complex plane grids and polynomial roots.
- Finite bilateral Z-transform evaluation and region-of-convergence behavior.
- Formula safe-area placement and collision reporting.
- Camera keyframes and exact Laplace-to-Z correspondence.
- Audio sample reproducibility and absolute-time phase/gain continuity.
- Backend injection and frame-contract enforcement.
- Typographic rendering, panel overflow and frame composition.
- Shot time ranges and contiguous timeline lookup.

A GitHub Actions workflow runs this suite on production-branch and pull-request changes.
