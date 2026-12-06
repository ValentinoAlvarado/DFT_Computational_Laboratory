# DFT-STUDIO — Field Film Production V4 / Engine V5


## V5 engine — flexible multi-view and performance layer

A shot is now a SceneGraph, not a fixed left-text/right-image template. Viewport strategies include responsive grids, asymmetric mosaics, hero-with-insets and freeform layouts. LayoutTransition interpolates the composition and z-order continuously. Nodes include line plots, bar charts, heatmaps, raster references, polylines and text; every viewport may have an independent camera.

Expensive numerical arrays use content-addressed NPZ caching keyed by canonical parameters and source-array fingerprints. ChunkedRenderFarm supervises bounded independent processes, validates outputs and resumes valid chunks. No numeric speedup is claimed until the benchmark is run on the same workstation and quality settings.

See [V2 master prompt](../../../prompt/MASTER_PROMPT_DFT_STUDIO_FULL_FILM.md), [scene composition/render farm guide](../../../docs/film/SCENE_COMPOSITION_AND_RENDER_FARM.md) and [four-view example](../../../examples/cinema/multiview_fourier_dashboard.py).



## Completed visual workprints

- Act I / Shot 1.1 — Fourier heat bar: 35 s, 840 frames.
- Act I / Shot 1.2 — Real trigonometric series and complex exponential form: 30 s, 720 frames.
- Act I / Shot 1.3 — Dirichlet conditions and pointwise convergence: 28 s, 672 frames.
- Act I / Shot 1.4 — Gibbs overshoot and its universal limit: 30 s, 720 frames.
- Act I / Shot 1.4B — L² convergence versus L∞ non-convergence: 35 s, 840 frames.
- Act II / Shot 2.1 — complex L² product, orthogonal projection and Bessel: 32 s, 768 frames.

Total completed visual workprint runtime: **190 seconds**. All six workprints are 1920×1080, 24 fps, H.264 with AAC stereo audio at 48 kHz and passed full FFmpeg decode verification.

## Object-oriented production engine

- Mathematical models: complex-plane grids, polynomial roots, conjugate Fourier pairs, finite Fourier series, finite-support bilateral Z transforms, Dirichlet convergence and Gibbs peak measurement.
- POO contracts: mathematical models, complex fields, simulations, visualization layers, cameras, transitions, audio motifs, render backends and validation rules.
- Reusable services: typed shot/frame/timeline objects, camera keyframes, safe-area collision detection, STIX/TeX gutter and frame compositor, complex phase/modulus mapper, perspective projector, diverging signed-field palette, continuous audio signature and backend-injected frame renderer.
- CI and regression tests: `tests/cinema/` and `.github/workflows/cinema-engine.yml`.

See [ARCHITECTURE.md](ARCHITECTURE.md), [shot 1.4 report](reports/shot_1_4_report.md), [shot 1.4B report](reports/shot_1_4b_report.md) and [shot 1.4B reproduction guide](README_SHOT_1_4B.md).

## Shot 1.4B — L² versus L∞

The source-grounded comparison is recorded in [the manifest](manifests/shot_1_4b.json). Parseval gives the exact full-period L² error identity. The essential supremum remains bounded below by A because the one-sided error tends to A at the jump, while the finite partial-sum derivative grows linearly with N. The tangent shown belongs to S_N, not to the discontinuous target f. A final through-black transition introduces the orthogonal residual in a Hilbert subspace.

Reproduce from the repository root with `PYTHONPATH=src` and FFmpeg:

```powershell
$env:PYTHONPATH = "src"
0..17 | ForEach-Object { python production/shots/act_i_shot_1_4b.py --chunk-index $_ }
python production/shots/act_i_shot_1_4b.py --assemble
```

## Shot 1.4 — Gibbs phenomenon

The shot visualizes the odd-harmonic partial-sum surface over angle and harmonic cutoff. It compares cutoffs 5, 15, 50 and 200, then continuously rescales the angular coordinate to (u=(M+1)\theta). The four finite overshoots approach the universal asymptotic excess of **8.948987% of the complete jump**. The diverging blue-neutral-amber map encodes signed amplitude, not complex phase.

Reproduce the workprint from the repository root (PowerShell), with `PYTHONPATH=src` and FFmpeg installed:

```powershell
$env:PYTHONPATH = "src"
0..14 | ForEach-Object {
    python production/shots/act_i_shot_1_4.py --chunk-index $_
}
python production/shots/act_i_shot_1_4.py --assemble
```

Each 48-frame chunk is recoverable independently.

## Act II / Shot 2.1 — Bessel projection

32 seconds. The shot explains the complex L² inner product, a normalized Fourier orthonormal family, projection onto V_N, the orthogonal residual and Bessel's inequality. It uses a deterministic synthetic S1 sequence, clearly distinguished from source-paper measurement. The 3D plane is only a representative slice; V_N remains an abstract subspace. A recurring low-frequency score continues and an 880 Hz resonant click marks the right-angle cue. See [manifest](manifests/shot_2_1.json), [report](reports/shot_2_1_report.md) and [reproduction guide](README_SHOT_2_1.md).

## QA boundaries

The historical focused suite passed **64 tests** under Python 3.13.5 / pytest 9.0.2 before the V5.1 multi-view/cache/render-farm additions. New regression tests are committed, but current-head pytest, Ruff and compileall have not yet been verified. GitHub Actions has failed runs whose logs/artifacts were unavailable through the connector. Do not describe CI as green.

The Shot 1.2 renderer source is migrated to shared POO models, but equivalence QA from a fresh POO render remains pending. The uploaded script V3 (6 acts, 12 scenes, 45 plans, 41–49 min estimate) and the existing repository timeline manifest (6 acts, 10 scenes, 41 plans, 49:00) remain distinct and require explicit reconciliation.

These are visual workprints, not the finished feature master. Recorded narration, film-wide master mix, 60 fps master conform, timeline reconciliation and remaining shots are pending.
