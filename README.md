# DFT-STUDIO

Scientific Computing · Engineering · Scientific Cinema

DFT-STUDIO is a scientific-computing project with a multidomain architecture and a mixed intellectual-property strategy.

## Initial implementation

The first software increment provides tested numerical primitives for the Discrete Fourier Transform (DFT), spectral estimation, finite-sequence Z-transform evaluation, and causal discrete-time LTI/FIR operations. It also includes synthetic experiments and draft Manim scenes.

The code is a computational foundation, not a reproduction of the cited application papers. Scientific conventions, application-specific algorithms, published parameters, datasets and claims remain subject to the research corpus and source register.

## Capabilities

- DFT / inverse DFT with explicit normalization conventions.
- DFT matrix and frequency-bin generation.
- Periodogram and Welch PSD with density or spectrum scaling.
- Finite-support numerical evaluation of the bilateral Z-transform.
- Causal LTI difference-equation filtering and rational frequency response.
- Moving-average FIR coefficients, cascade response and unit-circle zeros.
- Synthetic demonstrations of off-bin spectral leakage and FIR notch structures.
- Four draft Manim scenes separated from numerical calculations.

Zero-padding densifies the sampled frequency grid; it does not extend observation time or create physical resolving power. Synthetic demonstrations are labelled S1 and are not measurements or paper reproductions.

## Environment

Python 3.11+; project target Python 3.13. Use one project virtual environment.

    uv sync --extra dev
    uv run pytest
    uv run dft-studio --version
    uv run dft-studio demo-spectral-leakage
    uv run dft-studio demo-moving-average

Manim is optional:

    uv sync --extra dev --extra cinema
    uv run manim -pql production/manim/scenes/dft_orthogonality.py DFTOrthogonality

The Manim scenes are prototypes and have not yet been rendered or visually validated.

## Research and evidence

See docs/scientific/research-case-register.md and docs/scientific/implementation-status.md. The research audit distinguishes S1 synthetic demonstrations from R2 reimplementations that require accessible data and verified conditions. No R1 reproduction is claimed.

NotebookLM and Mendeley remain external research tools. No PDFs or raw research datasets are duplicated into this repository.

## Intellectual property

This repository follows a mixed IP strategy. No blanket open-source license is granted. See IP_POLICY.md.
