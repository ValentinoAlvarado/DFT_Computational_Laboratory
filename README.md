# DFT-STUDIO

Scientific Computing · Engineering · Scientific Cinema

## Active production recovery — v2 source manifest

The active recovery branch is `production/dft-studio-v3-recovery`. It is based on the
user-supplied NotebookLM production report for `DFT-STUDIO_Guion_Definitivo_v2.pdf`.

**Working source:** `production/manifests/dft_studio_v2_49shot.json`  
**Structure found in the report body:** six acts, twelve scenes, **49 unique plan IDs**.  
**Source discrepancy:** the report header/table says 45; the plan-by-plan body lists 49.
The manifest preserves both values and records the discrepancy instead of silently
deleting four plans.

**Timing discrepancy:** the 49 individual rows total 30:18; declared act subtotals
total 29:53 (25 seconds less). The report also contains a 26:35 base estimate and
an extended estimate up to 42:15. None is a locked runtime. The final master duration
must come from the reconciled narration, measured voice delivery, intentional pauses
and transitions. Do not pad the timeline.

**Production profile from the supplied report:** Manim Community 0.22.1; 1920×1080;
24 fps; PCM 48 kHz / 24-bit stereo; −16 LUFS integrated and true peak ≤ −1.5 dBTP.
The report recommends family-specific 2D/3D scenes, `.npz` precomputation, at most
two synchronized views (except the short synthesis mosaic in 10.5), and mathematical
typography ≥28 pt at 1080p. The Nautilus is only an illustrative closed 2D contour for explaining Fourier epicycles, not the film protagonist; no inferred 3D anatomy or unsupported mask measurements.

Validate the source transcription:

```powershell
python production/manim/validate_v2_production_manifest.py
pytest tests/production/test_v2_production_manifest.py -q
```

**Current status:** source manifest and structural validator are committed. The 49-plan
Manim scene system, pilot renders, final audio mix, recorded narration and full-length
master are not yet complete. The legacy full-film workflow is disabled during migration.

## Legacy: Fourier/Z discovery v1

The following twelve-scene discovery cut is retained for reproducibility only. It is
not the active v2 film timeline. Do not use its 40:43 target or old render commands as
the canonical full-film build.

## Scientific and cinematic requirements

- The DFT is introduced as a finite-dimensional unitary operator, with Parseval,
  circular-convolution and circular-shift theorems explicitly distinguished.
- The complex plane is used as a geometric domain: vectors, roots of unity, modulus,
  argument, rotation and phase are shown as transformations rather than static marks.
- Time-frequency analysis is lifted from a 2-D complex phase field into a 3-D
  magnitude surface; the phase is retained in a synchronized auxiliary view.
- Linear and logarithmic frequency scales are treated as different coordinate maps,
  and sample-rate changes modify the physical frequency axis and bin spacing.
- The scene sonification is synchronized to mathematical motifs. It is an audible
  mapping, not a direct measurement of the inaudible physical spectrum.

## Legacy 49-minute / 41-plane revision (not active v2)

**Work:** *EL ESPECTRO Y EL PLANO COMPLEJO*  
**Historical target:** 49:00 · six acts · ten scenes · 41 planes  
**Master format:** 1920×1080 · 60 FPS · H.264 / yuv420p  
**Screen language:** mathematical objects, equations, symbols, units, brief labels and figure references only. Narration is a separate audio track.

The canonical timeline is `production/manifests/scene_manifest.json`. Validate it with:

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

The former `film_data.json` (48 clips / 30 minutes), eight chapter wrappers and `film_support.py` are retained for provenance while the new production is built. They use a generic composition and are **not** the canonical 49-minute film. Do not render or present them as approved scenes.

## Scientific evidence

See:
- `docs/scientific/research-case-register.md`
- `docs/scientific/mathematical-conventions.md`
- `docs/scientific/visual-production-audit.md`
- `docs/scientific/implementation-status.md`
- `production/manifests/figure_traceability.json`

The evidence classes [A]/[B]/[C] are separate from reproduction classes S1/R2. No R1 reproduction is claimed. Figure-level source locations, units, conventions, raw-data availability and reproduction status remain open until checked against each primary source.

## Environment

Python 3.13 is the project target; use the existing project environment.

    uv sync --extra dev
    uv run pytest
    uv run dft-studio --version

Manim is optional:

    uv sync --extra dev --extra cinema

## Intellectual property

This repository follows a mixed IP strategy. No blanket open-source license is granted. See `IP_POLICY.md`.

