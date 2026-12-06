# DFT-STUDIO — V5.1 continuity handoff

This is the restart point for future production sessions. GitHub is the source of truth; conversation history is not required.

## Repository

- Repository: ValentinoAlvarado/DFT_Computational_Laboratory
- Branch: production/v4-act-i-shot-1-2
- PR: #3 — https://github.com/ValentinoAlvarado/DFT_Computational_Laboratory/pull/3
- PR title: DFT-STUDIO: V2 master prompt and V5.1 multi-view accelerated cinema engine
- Fetch the exact current PR head from GitHub before editing; the hash in this file is intentionally not treated as authoritative.
- Never force-push, reset, clean or rewrite history. Fetch the current head before every new session.

## Current master prompt

- Markdown: prompt/MASTER_PROMPT_DFT_STUDIO_FULL_FILM.md
- Plain-text mirror: prompt/MASTER_PROMPT_DFT_STUDIO_FULL_FILM.txt
- Version: 2.1
- Git blob SHA: ac1790b691d6ed5d0ea08c44b9be0aaee4d8cfbd
- V2 replaces the old fixed left-text/right-image approach. It mandates a graph of multiple synchronized viewports, arbitrary layouts, independent cameras, persistent numerical caching, precomputation, parallel resumable rendering, measurable performance and rigorous source/QA control.

## Governing source documents and unresolved conflicts

- DFT-STUDIO_Guion_Definitivo_v3.pdf: source for scientific narrative and shot ordering.
- CONSULTORIA_V4_NOTEBOOKLM.txt: 15 mathematical experiments and ten macrosequences.
- DFT_STUDIO_REBOOT_V3_FIELD_CINEMA_PROOF: approved visual language reference.
- FILM-0001 package: proposes 49:00 and 42 scenes.
- Existing repository manifest: six acts, ten scenes, 41 planes, 49:00, 60 fps.
- Supplied script V3 has a different scene/shot organization and estimated runtime.

Do not silently merge these timelines. Produce a traceability matrix with source authority, act/scene/shot IDs, duration, frame rate and mapping before authorizing a final master. The current six workprints are 24 fps; the repository master spec has 60 fps. Those are separate production tiers until conform.

## Completed visual workprints

| Shot | Subject | Duration | Frames |
|---|---|---:|---:|
| I/1.1 | Fourier heat bar | 35 s | 840 |
| I/1.2 | Real trigonometric series / complex exponential form | 30 s | 720 |
| I/1.3 | Dirichlet pointwise convergence | 28 s | 672 |
| I/1.4 | Gibbs overshoot and universal limit | 30 s | 720 |
| I/1.4B | L² convergence versus L∞ non-convergence | 35 s | 840 |
| II/2.1 | Complex L² product, orthogonal projection and Bessel | 32 s | 768 |

Total visual workprint runtime: 190 seconds. These are not the feature master. Narration, complete mix, final conform and remaining shots are pending.

Key scientific guardrail for I/1.4B: the L∞ lower bound and finite Gibbs overshoot are different quantities. Never assign a derivative to the discontinuous target function.

## Architecture — V5.1 multi-view production engine

Core package: src/dft_studio/cinema/

- SceneGraph and ViewportSpec: independent viewport rectangles, node stacks, opacity, background, z-index and optional independent camera.
- Layout strategies: GridLayout, MosaicLayout, HeroWithInsetsLayout, FreeformLayout.
- LayoutTransition: smooth interpolation of viewport geometry and z-order.
- Scene nodes: PlotNode/PlotSeries, BarChartNode, HeatmapNode, RasterImageNode, PolylineNode, TextNode and LegacyLayerNode.
- ArrayArtifactCache: canonical parameters plus source-array SHA-256, NPZ without pickle, atomic writes and cache statistics.
- Static raster LRU in SceneGraph: caches time-invariant Plot/Text/Raster/Heatmap/Bar/Polyline nodes by object identity and viewport dimensions, with a memory budget and hit/miss/eviction counters; time-dependent reveals and legacy layers bypass the cache.
- ChunkedRenderFarm: bounded subprocess concurrency, per-chunk logs, valid-chunk resume and optional FFprobe validator.
- LegacyLayerNode enables gradual migration of prior visual layers.

Example: examples/cinema/multiview_fourier_dashboard.py builds concurrent waveform, Fourier bars, complex-plane trajectory and truncation-error views.
Benchmark: examples/cinema/benchmark_multiview_render.py records throughput, mean frame time and p95.

Do not claim a measured speedup until examples/cinema/benchmark_multiview_render.py has been run on the production workstation against a matching baseline.

The composition is not a fixed two-panel design. A shot can use 1, 2, 3, 4, 6 or more graphs. Use hero-with-insets, asymmetric mosaics or full-frame single views when the mathematics calls for it. A viewport may have an independent camera. Animate layout changes on the absolute film timeline.

## Performance discipline

- Precompute Fourier/FFT/eigen/contour/mask/mesh assets outside the per-frame loop.
- Cache deterministic results with complete keys: algorithm/version, parameters and source data hashes.
- Never cache only by time or reuse an asset after its source/normalization/boundary conditions changed.
- Render independent chunks in bounded subprocess pools; skip a chunk only after validating it.
- Benchmark on the target workstation with identical hardware, scene, resolution, fps and quality before claiming a speedup. No numeric multiplier has been established yet.

## Test and CI status

The prior 64-test focused suite predates V5.1 multi-view/cache/render-farm additions. New tests exist for layouts, SceneGraph, artifact cache and render farm. Current-head pytest, Ruff and compileall have not yet been verified.

The latest known Actions attempt on the workflow update failed. Logs/artifacts were unavailable through the connected API. CI must not be described as green. Run the current branch head and inspect logs before declaring the new engine validated.

## Next production task

The renderer for **Act II / Shot 2.2 — Teorema de Parseval y conservación de energía (28 seconds, script V3 pages 6–7)** is committed, but its MP4 is not yet rendered or QA-approved.

1. Restore the compressed source using the committed helper and SHA-256.
2. Run the renderer to prepare the numerical cache, render 14 chunks, validate them with FFprobe, and assemble the MP4.
3. Inspect all six contact frames and the contact sheet; verify the mathematical equality and layout transition.
4. Verify final frame count, dimensions, frame rate, audio continuity, full decode and ZIP integrity.
5. Only then append II/2.2 to completed_shots and increase completed_visual_runtime_seconds from 190 to 218.
6. Continue with the next V3 source heading: **Plano 3.1 — Paso al límite T→∞, L¹(R) y Plancherel en L²(R)**.

Before rendering:
1. Reopen the exact PDF page and verify formula/normalization.
2. Continue from the orthogonal projection/Bessel result in II/2.1.
3. Use the new SceneGraph and multi-view layouts; consider simultaneous time-domain energy, spectral coefficient energy and residual if the proof benefits from comparison.
4. Prepare calculations once and cache them.
5. Use chunked render farm and benchmark.
6. Inspect contact sheets, full decode, formula layout and audio continuity.

## Required session discipline

1. Fetch branch head, PR and status.
2. Reopen the exact source passage for the next shot.
3. Test mathematics before animation.
4. Reuse existing models/nodes/layouts/services; no duplicate plotting/compositing stack.
5. Precompute and cache deterministic work.
6. Render previews, inspect, then bounded parallel chunks.
7. Validate exact frame count, dimensions, fps and complete decode.
8. Update manifests, report, checksums, production status and handoff.
9. Commit small stable milestones and verify remote files.
10. Report what is specified, implemented, tested, rendered, inspected and delivered separately.

## Approved visual/audio conventions

- Black background and STIX/TeX, thin engineering geometry.
- Complex phase: cyclic hue of arg(F); modulus: fixed-scale brightness/relief.
- Signed amplitude, curvature, probability, density and residual have independent documented scales.
- 41 Hz nominal audio motif, FM depth 3.2 Hz at 1/18 Hz, second/third partials; render with absolute film time. Measure the actual dominant spectral peak.
- Narration remains pending. Procedural score is not voiceover.


## II/2.2 renderer checkpoint — implemented, render pending

- Python source archive: `production/shots/act_ii_shot_2_2.py.gz.b64`.
- Uncompressed source SHA-256: `ee512801d048a1f63decc6a370df93375809931d43ca75d44059d906f9becdd7`.
- Model/tests: `src/dft_studio/mathematics/parseval.py`, `tests/cinema/test_parseval.py`; five isolated model tests passed in staging.
- Composition: five synchronized analytical views; asymmetric MosaicLayout to HeroWithInsetsLayout transition. Uses the existing V5.1 SceneGraph, nodes and layouts.
- Rendering: 672 frames at 24 fps; fourteen 48-frame chunks; content-addressed model cache and renderer-revision fingerprint; resumable FFprobe-validated jobs.
- Audio starts at absolute film time 190 s; the recurring score continues the 41 Hz nominal motif with existing FM and harmonics. Voiceover remains unrecorded.
- Status is implementation only. Do not count II/2.2 or change the 190-second completed runtime until an actual MP4, contact-sheet review, FFprobe, full decode and ZIP integrity all pass.


## Execution fallback — Windows PowerShell

GitHub Actions attempts for the current branch failed before runner assignment: runner_id=0, runner_name empty, steps empty and no logs/artifacts exposed. This is an infrastructure/runner-allocation failure, not a proven renderer test failure.

A local launcher is committed at `production/scripts/run_parseval_shot.ps1`. It reuses .venv\\Scripts\\python.exe if present (otherwise the active python on PATH), verifies NumPy/Pillow/pytest and FFmpeg/FFprobe, restores the renderer by SHA-256, runs the five Parseval tests and renders II/2.2 with two workers by default. It does not create or replace an environment. This launcher has not been executed in this session.


## Regression found in local Parseval render attempt

The user's Windows run restored the renderer successfully and passed all five Parseval tests, then failed during Python package import:
`NameError: name 'dataclass' is not defined` in `src/dft_studio/cinema/transitions.py`.

Root cause: the module declared `@dataclass` on `LaplaceToZMap` but lacked `from dataclasses import dataclass`. Fixed in commit `7c2012f7656d4e99945d03499b13c4a33eea95f2`.

The PowerShell launcher now runs both:
- `tests/cinema/test_parseval.py`
- `tests/cinema/test_camera_and_transition.py`

The second suite imports the cinema package and transition module, so this class of import failure is caught before rendering. The renderer still awaits a rerun on the user's Windows workstation; no MP4 is claimed.


## Local rerun — Matplotlib dependency

The latest Windows execution confirmed:
- Renderer archive restored with the expected SHA-256.
- Parseval math tests: 5 passed.
- The cinema package import regression test then failed during collection because Matplotlib was absent from the Python interpreter selected by the launcher.
- Matplotlib is required by `src/dft_studio/cinema/typography.py` (`MathTextParser`, font manager) and is already declared in the project's `dev` optional dependencies.
- The PowerShell launcher now checks Matplotlib before running tests; the isolated GitHub render workflow installs `matplotlib>=3.8`.
- Install `matplotlib>=3.8` into the exact interpreter selected by the launcher, rerun both test files, then render. No MP4 is yet claimed.
