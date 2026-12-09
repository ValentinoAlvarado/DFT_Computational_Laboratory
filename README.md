# DFT-STUDIO

Scientific Computing · Engineering · Scientific Cinema

## Branch-scoped Fourier/Z discovery film

The branch `production/dft-z-discovery-v1` contains a separate twelve-scene discovery cut.
It is **not** the same editorial timeline as the older 49:00 / 41-plane manifest or the
45-shot V3 picture-master pipeline described later in this repository. Do not combine
their scene lists or runtime claims.

The scene timeline target is **approximately 40:43** (2,443 seconds), 12 scenes,
1920×1080 at 60 fps for production. The ten-second screenplay-versus-scene residual
remains recorded in `production/manifests/fourier_z_discovery.json`; it is not inserted
as unassigned footage.

The assembled picture master now contains a synchronized stereo AAC mathematical
sonification. It maps the Fourier, complex-pole, resonance, MAF, graph-spectrum,
dispersive-wave, k-space and uncertainty structures into the audible range. This is
a designed sonification, not a claim that optical or ultrasonic physical frequencies
are directly audible. Voiceover remains a separate editorial track.

### Render and watch the preview

From the existing Windows `.venv`:

```powershell
git switch production/dft-z-discovery-v1
git pull --ff-only
.\scripts\cinema\render_fourier_z_discovery.ps1 -Preview -Scene All
ii ".\outputs\cinema\fourier-z-discovery-preview\DFT_STUDIO_FOURIER_Z_DISCOVERY_PREVIEW_720p24.mp4"
```

**The preview movie is here:**

`outputs/cinema/fourier-z-discovery-preview/DFT_STUDIO_FOURIER_Z_DISCOVERY_PREVIEW_720p24.mp4`

The auxiliary phase camera is rendered independently and inserted only during the
DFT linear-to-log frequency-scale cut. Its motion is synchronized with the main
camera's push-in; it is not displayed throughout the scene.

`-Preview` is a fast visual-inspection pass: each scene runs at 6% of its nominal
scene duration (1280×720/24 fps). The current 12-scene preview is therefore a compact
visual review, not a full-duration screening. This compression does not apply to the
production render.

After reviewing the global contact sheet and all twelve clips, render the 1080p60
picture master:

```powershell
.\scripts\cinema\render_fourier_z-discovery.ps1 -Scene All
```

**Production movie:**

`outputs/cinema/fourier-z-discovery/DFT_STUDIO_FOURIER_Z_DISCOVERY_PICTURE_MASTER_1080p60.mp4`

The `-Scene All` path assembles the scene MP4s in manifest order, composites the
synchronized auxiliary camera insert, creates the stereo sonification, checks H.264,
dimensions, frame rate and scene duration, performs a full FFmpeg decode, and writes
a global contact sheet plus a SHA-256 QA report. A metadata/decoding PASS is not
scientific or artistic approval. Review every scene for equation correctness,
epistemic labels, geometry, projection validity, camera continuity, frequency-axis
scales, clipping and audio balance before approval.

Outputs:
- Preview directory: `outputs/cinema/fourier-z-discovery-preview/`
- Production directory: `outputs/cinema/fourier-z-discovery/`
- Global contact sheet: `fourier_z_discovery_contact_sheet.jpg`
- Validation record: `fourier_z_discovery_master_qa.json`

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

## Canonical production

**Work:** *EL ESPECTRO Y EL PLANO COMPLEJO*  
**Target:** 49:00 · six acts · ten scenes · 41 planes  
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

