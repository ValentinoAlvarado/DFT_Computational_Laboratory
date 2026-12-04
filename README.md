# DFT-STUDIO

Scientific Computing · Engineering · Scientific Cinema

## Canonical production

**Work:** *EL ESPECTRO Y EL PLANO COMPLEJO*  
**Target:** 49:00 · six acts · ten scenes · 41 planes  
**Master format:** 1920×1080 · 60 FPS · H.264 / yuv420p  
**Screen language:** mathematical objects, equations, symbols, units, brief labels and figure references only. Narration is a separate audio track.

The canonical timeline is \`production/manifests/scene_manifest.json\`. Validate it with:

    uv run python -m dft_studio.validation.scene_manifest
    uv run pytest

Render the cinematic low-resolution prototype and dense inspection frames:

    uv sync --extra dev --extra cinema
    uv run python production/manim/preview_prototypes.py --prototype fourier-epicycles --quality m


Validate the engineering art direction before rebuilding the full Fourier pilot:

    uv run python production/manim/render_art_direction_proof.py --quality h --fps 60

This renders four independent 1080p60 camera passes on the same 12-second timeline,
then composes the synchronized four-view master with FFmpeg. Review the individual
camera passes and the four-camera contact sheet before authorizing further production.

A successful render is not visual approval. Review the entire MP4 and its dense contact sheet for continuous motion, trail dissipation, camera stability, composition and final-frame integrity before increasing render quality or implementing additional scenes.

## Numerical foundation

- DFT / inverse DFT with explicit normalization conventions.
- DFT matrix and frequency-bin construction.
- Periodogram and Welch PSD with density or spectrum scaling.
- Finite-support numerical evaluation of the bilateral Z-transform.
- Causal LTI difference-equation filtering and rational frequency response.
- Moving-average FIR coefficients, cascade response and unit-circle zeros.
- Synthetic demonstrations of spectral leakage, moving-average notches and complex Fourier epicycles.
- Tests for signed Fourier coefficients, truncation error and the finite-model Parseval identity.

Zero-padding densifies the sampled frequency grid; it does not extend observation time or create physical resolving power. Synthetic geometry and signals are labelled S1, not measurements or paper reproductions.

## Legacy material

The former \`film_data.json\` (48 clips / 30 minutes), eight chapter wrappers and \`film_support.py\` are retained for provenance while the new production is built. They use a generic composition and are **not** the canonical 49-minute film. Do not render or present them as approved scenes.

## Scientific evidence

See:
- \`docs/scientific/research-case-register.md\`
- \`docs/scientific/mathematical-conventions.md\`
- \`docs/scientific/visual-production-audit.md\`
- \`docs/scientific/implementation-status.md\`
- \`production/manifests/figure_traceability.json\`

The evidence classes [A]/[B]/[C] are separate from reproduction classes S1/R2. No R1 reproduction is claimed. Figure-level source locations, units, conventions, raw-data availability and reproduction status remain open until checked against each primary source.

## Environment

Python 3.13 is the project target; use the existing project environment.

    uv sync --extra dev
    uv run pytest
    uv run dft-studio --version

Manim is optional:

    uv sync --extra dev --extra cinema

## Intellectual property

This repository follows a mixed IP strategy. No blanket open-source license is granted. See \`IP_POLICY.md\`.
