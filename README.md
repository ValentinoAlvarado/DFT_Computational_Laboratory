# DFT-STUDIO

Scientific Computing · Engineering · Scientific Cinema

## Branch-scoped Fourier/Z discovery film

The branch `production/dft-z-discovery-v1` contains a separate twelve-scene discovery cut.
It is **not** the same editorial timeline as the older 49:00 / 41-plane manifest or the
45-shot V3 picture-master pipeline described later in this repository. Do not combine
their scene lists or runtime claims.

The current scene timeline target is **approximately 40:43** (2,443 seconds), 12 scenes,
1920×1080 at 60 fps for production. The ten-second screenplay-versus-scene residual
remains recorded in `production/manifests/fourier_z_discovery.json`; it is not inserted
as unassigned footage. The picture master is silent by design. Human narration and
the final audio mix remain separate pending deliverables.

From the existing Windows `.venv`, preview all twelve scenes and assemble the ordered
preview master:

```powershell
git switch production/dft-z-discovery-v1
git pull --ff-only
.\scripts\cinema\render_fourier_z_discovery.ps1 -Preview -Scene All
```

`-Preview` is a fast visual-inspection pass: each scene runs at 6% of its nominal
scene duration (1280×720/24 fps). For example, S02 is about 9.4 seconds and S03
about 12.1 seconds in preview. This compression does not apply to the production
render, which retains the approximately 40:43 scene timeline at 1920×1080/60 fps.

After human review of the global contact sheet and all twelve clips, render the
1080p60 picture master:

```powershell
.\scripts\cinema\render_fourier_z_discovery.ps1 -Scene All
```

The `-Scene All` path assembles the scene MP4s in manifest order, checks H.264,
dimensions, frame rate and scene duration, performs a full FFmpeg decode, and writes
a global contact sheet plus a SHA-256 QA report. A metadata/decoding PASS is not
scientific or artistic approval. Review every scene for equation correctness,
epistemic labels, geometry, timing, camera continuity and clipping before approval.

Outputs:
- Preview: `outputs/cinema/fourier-z-discovery-preview/`
- Picture master: `outputs/cinema/fourier-z-discovery/`
- Global sheet: `fourier_z_discovery_contact_sheet.jpg`
- Validation record: `fourier_z_discovery_master_qa.json`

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


## Current film production checkpoint (V5 engine / V4 visual workprints)

The active production branch is `production/v4-act-i-shot-1-2` and the continuity PR is [#3](https://github.com/ValentinoAlvarado/DFT_Computational_Laboratory/pull/3). Six visual workprints are complete (190 seconds total): I/1.1, I/1.2, I/1.3, I/1.4, I/1.4B and II/2.1. See [production status](production/field-film/v4/PRODUCTION_STATUS.json), [production README](production/field-film/v4/README.md), [object-oriented architecture](production/field-film/v4/ARCHITECTURE.md) and [continuity handoff](production/field-film/v4/CONTINUITY_HANDOFF.md).

**Timeline discrepancy — intentionally unresolved:** the repository manifest currently specifies six acts, ten scenes, 41 planes and 49:00 at 60 fps; the uploaded script V3 describes six acts, twelve scenes, 45 integrated plans and an estimated 41–49 minutes. Do not silently replace either source. A dedicated audit is required before final scheduling and 60 fps conform. Current visual workprints are 24 fps, not the final master.

The previous 64-test checkpoint predates the V5.1 multi-view/cache/render-farm additions. Current-head tests, Ruff and compileall are pending. Recent GitHub Actions attempts failed; logs were unavailable through the connected API, so CI is not claimed green. Recorded narration and final master mix remain pending.

## V2 production prompt and accelerated cinema engine

The current autonomous production prompt is [MASTER_PROMPT_DFT_STUDIO_FULL_FILM.md](prompt/MASTER_PROMPT_DFT_STUDIO_FULL_FILM.md) (V2.0). It supersedes the older fixed-layout instructions and defines the reusable multi-view scene graph, layouts, animation of layouts, content-addressed numerical cache, parallel resumable chunk render farm and measured performance requirements.

- [Multi-view composition and render-farm guide](docs/film/SCENE_COMPOSITION_AND_RENDER_FARM.md)
- [Four-view Fourier dashboard example](examples/cinema/multiview_fourier_dashboard.py)
- [Workstation benchmark](examples/cinema/benchmark_multiview_render.py)

A shot is not restricted to a left text rail and one right-hand graph. It can compose a hero field with insets, several synchronized plots, heatmaps, spectra, phase portraits, images and floating mathematical callouts. Layout and camera can be independent per viewport.


## Standalone scientific cinema insert — Outside In

The Thurston sphere-eversion study is maintained as a standalone cinema insert candidate. It is **not yet part of** the canonical 41-plane / 49-minute feature manifest; editorial placement must be decided separately.

- Scene: `production/manim/scenes/outside_in_eversion.py` (`OutsideInEversion`)
- Production record: `production/manifests/outside_in_eversion.json`
- Numerical sweep: `scripts/cinema/export_eversion_sweep.py`
- Spatial/temporal refinement: `scripts/cinema/export_eversion_convergence.py`
- Preview render: `scripts/cinema/render_outside_in_preview.ps1`
- Render integrity QA: `scripts/cinema/qa_outside_in_eversion_render.py`

The Manim scene batches all surface and guide queries into one CUDA-backed geometry evaluation per keyframe and interpolates between prebuilt keyframe objects. It no longer reconstructs the surface for every animation frame. This reduces repeated device transfers and mesh construction; actual render speed and interpolation quality still require a local preview measurement.

From PowerShell, after installing the optional cinema dependency in the project environment:

```powershell
python -m pip install -e ".[cinema]"
python -m manim checkhealth
.\scripts\cinema\render_outside_in_preview.ps1
```

The scene uses `MathTex`, so a working LaTeX distribution is required. On Windows, the Manim Community installation guide recommends MiKTeX; `latex` and `dvisvgm` must be available to the active environment. Install FFmpeg with both `ffmpeg` and `ffprobe` on `PATH` for render assembly and QA. See the [Manim Community Windows installation guide](https://docs.manim.community/en/stable/installation/windows.html).

The preview workflow performs non-interactive import and executable checks for Manim, LaTeX, dvisvgm, FFmpeg and ffprobe, runs the sampled geometry gates, then renders 1280×720 at 24 fps. After rendering, run the QA exporter against the produced MP4. It writes a compact CSV, metadata manifest and contact sheet. The CSV and contact sheet support review; neither substitutes for watching the complete MP4.

A successful numerical preflight is not a formal proof of regularity between sample points, and successful rendering is not visual approval. Do not authorize a 1920×1080 / 60 fps master until the corrected refinement report and the full preview have been reviewed.
