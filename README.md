# DFT-STUDIO

Scientific Computing · Engineering · Scientific Cinema

## Active production source — Definitive Script V4.2

The current editorial authority is the user-supplied **`DFT-STUDIO_Guion_Definitivo_v4_2.pdf`** (22 pages; SHA-256 `1f36dea37896a54569d54fe614458651c8f5b74455fb33a020ee26e19233d7f6`).

- **Structure:** six acts, twelve scenes, **52 unique shot IDs**.
- **Narration:** **6,012 words**, reproduced by counting whitespace-separated tokens in the 52 `Locución:` blocks.
- **Nautilus:** four plans (M7.1–M7.4; 7.7% of the shot count), used only as a 2D example for Fourier epicycles, never as the film protagonist.
- **Timing claim:** 52:15 at 130 wpm, 48:57 at 140 wpm, and 46:05 at 150 wpm, each including the script's declared six minutes for demonstrations and transitions. Those six minutes are not yet allocated by shot, and timecodes are not locked.
- **Production status:** source transcription and preliminary audit only. No complete V4.2 52-shot Manim render, final sound mix, recorded narration or approved full-length master is claimed.

### Scientific review state in V4.2

M1.1 now distinguishes Dirichlet heat modes from temporal Fourier harmonics and includes period-normalized Parseval/energy relations. M1.4 separates the essential-supremum lower bound from the local Gibbs excess. Scientific review remains open for M2.1–M4.3 and later flagged shots; see the audit document before production approval.

### V4.2 production artifacts

- `production/manifests/dft_studio_v4_52shot.csv` (V4.2 transcription): 52-row technical shot list with complete narration, visual instructions, equation/data fields, traceability, provisional speech timings and scientific-review flags.
- `production/manifests/dft_studio_v4_52shot.json` (V4.2 transcription): machine-readable equivalent.
- `docs/production/DFT_STUDIO_V4_AUDIT_AND_PRODUCTION_GATES.md`: inventory, timing calculations, source gaps and release gates.

The V2 49-plan manifest and recovery-decision record are retained for provenance. V4.2 supersedes V4 as the active editorial source. The V4.2 shot list leaves timecodes, demonstration allocations and sound design unresolved where the PDF provides no per-shot specification.

Validate the source transcription and production metadata with:

```powershell
python production/manim/validate_v4_production_manifest.py
pytest tests/production/test_v4_production_manifest.py -q
```

### First Manim implementation

The V4.2 Manim package currently implements **M1.1–M1.4, M2.1, M2.2, M2.4, M5.1 and M5.2** (heat equation, Fourier harmonics, Gibbs, functional norms, projection, phasor chain, ideal sampling and aliasing). The other 43 shots remain pending. Run an individual low-quality preview from the repository root with:

```powershell
python production/manim/v4/render_shot.py --list
python production/manim/v4/render_shot.py --validate-only
python production/manim/v4/render_shot.py --shot M1.1 --quality l
python production/manim/v4/render_shot.py --shot M2.1 --quality l
python production/manim/v4/render_shot.py --shot M2.2 --quality l
python production/manim/v4/render_shot.py --shot M2.4 --quality l
python production/manim/v4/render_shot.py --shot M5.1 --quality l
python production/manim/v4/render_shot.py --shot M5.2 --quality l
```

These are the first two scene implementations, not a complete film render or scientific approval.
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


