# Manim scientific films

The repository contains four Manim scenes. GitHub Actions renders them in **1080p (high-quality preset)** and publishes the MP4 files as the workflow artifact `dft-studio-scientific-films-1080p`.

## Render locally

Install the optional cinema dependency into the existing project environment:

    uv sync --locked --extra cinema

Render a scene:

    uv run --locked manim -qh --media_dir outputs/manim production/manim/scenes/dft_orthogonality.py DFTOrthogonality

Render all four films from PowerShell:

    uv run --locked manim -qh --media_dir outputs/manim production/manim/scenes/dft_orthogonality.py DFTOrthogonality
    uv run --locked manim -qh --media_dir outputs/manim production/manim/scenes/spectral_leakage.py SpectralLeakage
    uv run --locked manim -qh --media_dir outputs/manim production/manim/scenes/z_plane_stability.py ZPlaneStability
    uv run --locked manim -qh --media_dir outputs/manim production/manim/scenes/moving_average_notches.py MovingAverageNotches

MP4 files are written under `outputs/manim/videos/`.

## Films

1. **DFTOrthogonality** — roots of unity and vector cancellation.
2. **SpectralLeakage** — a synthetic off-bin tone, finite observation and zero-padding grid.
3. **ZPlaneStability** — illustrative pole locations relative to the unit circle.
4. **MovingAverageNotches** — frequency response of a generic cascaded FIR moving-average filter.

## Scientific scope

These are explanatory synthetic films, not reproductions of the cited research cases and not measured experimental data. Rendering validates that Manim can execute the scenes; it does not by itself constitute mathematical peer review or scientific validation of every statement. In particular, the Z-plane scene is an illustrative stability concept, not a complete treatment of ROC-dependent stability conditions.
