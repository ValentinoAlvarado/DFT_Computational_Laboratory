# DFT-STUDIO — V5.1 continuity handoff

This file is the durable restart point for future ChatGPT sessions. Treat GitHub as the project source of truth, not conversation memory.

## Repository / branch

- Repository: ValentinoAlvarado/DFT_Computational_Laboratory
- Active branch: production/v4-act-i-shot-1-2
- Active PR: #3 — https://github.com/ValentinoAlvarado/DFT_Computational_Laboratory/pull/3
- Latest PR title: DFT-STUDIO production engine — multi-view scene graph and render acceleration
- Do not force-push or rewrite history. Fetch branch head and inspect PR before every work session.

## Governing sources

- DFT-STUDIO_Guion_Definitivo_v3.pdf (23 pages; six acts, twelve scenes, 45 integrated shot headings; estimated 41–49 min).
- NotebookLM Consultoría V4 (15 mathematical experiments and ten macrosequences).
- Approved visual reference: DFT_STUDIO_REBOOT_V3_FIELD_CINEMA_PROOF.
- Existing repository timeline: production/manifests/scene_manifest.json (six acts, ten scenes, 41 planes, 49:00, 60 fps).
- These two timeline descriptions differ. Do not silently reconcile them; run a traceability/timing audit before final master conform.

## Approved visual/audio rules

- Pure black RGB(0,0,0), STIX/TeX mathematical typography, thin engineering geometry.
- No slide/PPT design, no decorative circles or arbitrary overlays.
- Use ℝ? The main geometric domain is the complex plane C; connect domains through mathematical transformations.
- For complex fields: cyclic hue = arg(F), fixed-scale brightness/relief = |F|. Signed amplitude, probability density, curvature and residual error each need their own documented scale.
- Reserve a typography gutter and test formula/geometry collision across dense frame samples. Formula may fade out through black, move, and return; it must never cover active geometry.
- Transitions should be mathematically motivated and use continuous camera paths/domain transformations.
- Recurring sound motif: 41 Hz nominal carrier, 3.2 Hz sinusoidal FM depth at 1/18 Hz, 2nd and 3rd partials. Render using absolute film time so phase is not reset at shot boundaries. Verify the actual dominant peak from WAV rather than assuming it equals 41 Hz.
- Narration has not been recorded. Do not pretend procedural score is voiceover.

## Completed visual workprints

| Shot | Subject | Duration | Frames |
|---|---|---:|---:|
| I/1.1 | Fourier heat bar | 35 s | 840 |
| I/1.2 | Real trigonometric series / complex exponential form | 30 s | 720 |
| I/1.3 | Dirichlet pointwise convergence | 28 s | 672 |
| I/1.4 | Gibbs overshoot and universal limit | 30 s | 720 |

Completed visual runtime: 123 seconds. Workprints are 1920×1080, 24 fps, H.264, AAC stereo 48 kHz; this is not yet the final feature master.

Latest shot deliverable: DFT_STUDIO_ACT_I_SHOT_1_4_DELIVERY.zip (provided as conversation artifact; hash below).
- Shot 1.4 MP4 SHA-256: 2217118949ef1818e0cf2928e412a35de8c5d311f615caed326e7d8d1a568bcd
- Shot 1.4 ZIP SHA-256: 3abecf3559834744e3c3c77f8365ba438e55a3740dee8126e89bef81b5478995
- Shot 1.4 contact sheet SHA-256: 06c7247751e27a6057c1919ce22d3b51073ffe56c5c88f5153e95ea2d287ffbb
- Shot 1.4 local QA: 53 focused tests PASS, compileall PASS, complete FFmpeg decode PASS.
- Gibbs asymptotic excess: 8.948987223608% of complete jump. Finite cutoffs 5/15/50/200: 9.417845%, 9.014206%, 8.955655%, 8.949404%.

## Object-oriented engine

Core packages:
- src/dft_studio/mathematics/: complex domains, Fourier pairs, finite DFT/Z-transform and Dirichlet/Gibbs models.
- src/dft_studio/cinema/: typed models, Protocol contracts, abstract shot/transition bases, camera, transitions, timeline, collision-safe typography, compositing, complex-color mapper, perspective field geometry, signed diverging palette, audio signature and injected render backend.
- production/shots/: independent resumable shot renderers.
- tests/cinema/: focused regression tests.
- .github/workflows/cinema-engine.yml: focused test/lint/compile pipeline.

Use composition as default; apply inheritance only where it creates a stable polymorphic contract. Keep mathematics independent of graphics backends.

## QA and CI

Local focused tests: 53 passed (Python 3.13.5 / pytest 9.0.2). Bytecode compilation passed. GitHub Actions has recent failed runs; the connected API could not retrieve their logs or artifacts. CI must not be described as green until a fresh accessible run passes.

## Next production task

Act II / Shot 2.1 — Geometry in L2: inner product and Bessel inequality (32 seconds; source PDF page 6). The previous Shot 1.4B already ends on the orthogonal residual, so continue from that same Hilbert-space subspace with basis vectors, projection and Bessel's energy inequality. Design the proof around norm/topology: integrated squared error vs maximum error, finite N, neighborhood near the jump, and correct normalization. Check the exact source wording/evidence in the script before production.

## Required work discipline

1. Fetch current branch head, PR, and status.
2. Inspect local / remote source before editing.
3. Implement and test math before animating.
4. Build scene from reusable POO components.
5. Render in recoverable 48-frame blocks.
6. Inspect contact sheets and selected native-resolution frames.
7. Verify ffprobe, exact frames/duration and full FFmpeg decode.
8. Update manifests, report, checksums, status and README.
9. Commit in small milestones. Deliver MP4/ZIP separately; do not claim binary upload to Git LFS without verifying it.
10. End each session with the exact next task and latest commit.


### Shot 1.4B checksum / QA
- MP4 SHA-256: `6a477ae4de8053723a03aafb908bfb3ff93f48c411d64e27b77ad5ea3de4066`
- ZIP SHA-256: `966f8dd12f2e962a659269961fcd68c9a09c5f134a9a4ba52a861ef03b77cb33`
- Contact sheet SHA-256: `aa701c0bb664642b2b73d8f431edd1a96346cf733de8ef90eba11a91847887ae`
- QA: 840 frames / 35.000 s; FFmpeg decode PASS; 59 focused tests PASS; compileall PASS.
- Mathematical guardrail: `liminf ||f-S_N||_infinity >= A > 0`; do not confuse this lower bound with the finite Gibbs overshoot.

## V2 master prompt and V5.1 acceleration layer

- Master prompt: `prompt/MASTER_PROMPT_DFT_STUDIO_FULL_FILM.md`, version 2.0; SHA/blob: `1beb15fec254756b3a5fceedb8114cdd6fe7105a`.
- Multi-view composition and render-farm guide: `docs/film/SCENE_COMPOSITION_AND_RENDER_FARM.md`.
- Scene graph: `src/dft_studio/cinema/scene_graph.py`.
- Layout strategies and transitions: `src/dft_studio/cinema/layouts.py`.
- Content-addressed numerical cache: `src/dft_studio/cinema/artifact_cache.py`.
- Parallel resumable chunk coordinator: `src/dft_studio/cinema/renderfarm.py`.
- Example: `examples/cinema/multiview_fourier_dashboard.py`.
- Benchmark: `examples/cinema/benchmark_multiview_render.py`.

Composition rule: one scene may simultaneously contain waveform, spectrum, complex-plane plot, heatmap, image, equation callouts and error curves. It is not restricted to two panels. Each viewport may have an independent camera; layout geometry and z-order can be animated on the global timeline. Keep a hero shot when a dashboard would distract.

Efficiency rule: precompute expensive numerical assets once and cache them by canonical parameters plus source hashes. Chunk jobs run as bounded subprocesses and can resume individually. Run the benchmark on the target workstation before making numeric speedup claims.

The previously reported 64 passing tests predate this infrastructure batch. Current-head focused tests, Ruff and compileall must be rerun before the expanded engine is declared green. The current GitHub Actions log endpoint has been unavailable; report its status transparently.
