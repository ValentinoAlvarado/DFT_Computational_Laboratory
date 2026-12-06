# DFT-STUDIO — Field Film Production V4 / Engine V5

## Completed visual workprints

- Act I / Shot 1.1 — Fourier heat bar: 35 s, 840 frames.
- Act I / Shot 1.2 — Real trigonometric series and complex exponential form: 30 s, 720 frames.
- Act I / Shot 1.3 — Dirichlet conditions and pointwise convergence: 28 s, 672 frames.

Total completed visual workprint runtime: **93 seconds**. All three workprints are 1920×1080, 24 fps, H.264 with AAC stereo audio at 48 kHz and have passed full FFmpeg decode verification.

## Object-oriented production engine

- Mathematical models: complex-plane grids, polynomial roots, conjugate Fourier pairs, finite Fourier series, finite-support bilateral Z transforms and Dirichlet pointwise convergence.
- POO contracts: mathematical models, complex fields, simulations, visualization layers, cameras, transitions, audio motifs, render backends and validation rules.
- Reusable services: typed shot/frame/timeline objects, camera keyframes, safe-area collision detection, STIX/TeX gutter and frame compositor, complex phase/modulus mapper, continuous audio signature and backend-injected frame renderer.
- CI and regression tests: `tests/cinema/` and `.github/workflows/cinema-engine.yml`.

See [ARCHITECTURE.md](ARCHITECTURE.md) and [architecture migration report](reports/architecture_migration.md).

## Completed shot 1.3

The shot visualizes the scalar surface of the odd-harmonic Fourier partial sum (S_N(\theta)) against angle and harmonic order. It demonstrates convergence at a continuity point and the exact midpoint rule at a jump. The overshoot and its invariant ratio are reserved for the next Gibbs shot.

The recurring tonal identity continues from absolute film time 65 s: 41 Hz fundamental, sinusoidal FM depth 3.2 Hz at 1/18 Hz, plus harmonics. The measured dominant peak in the new score stem is approximately 44.04 Hz.

## Reproducing Shot 1.3 (PowerShell)

From the repository root, after installing NumPy, Pillow, Matplotlib and FFmpeg:

```powershell
$env:PYTHONPATH = "src"
0..13 | ForEach-Object {
    python production/shots/act_i_shot_1_3.py --chunk-index $_
}
python production/shots/act_i_shot_1_3.py --assemble
```

Each 48-frame chunk is recoverable independently. The `--assemble` step joins all video chunks without re-encoding and adds the procedural stereo score.

## Migration / QA boundaries

The Shot 1.2 renderer source is migrated to shared POO models, but its approved MP4 has not been re-rendered from that migrated source. This equivalence check remains pending.

The focused local suite currently passes 43 tests under Python 3.13.5 / pytest 9.0.2. GitHub Actions has had failed jobs whose log blobs were unavailable; the repository must not be described as having green CI until a fresh run is inspected.

These are visual workprints, not the finished feature master. Recorded narration, film-wide master mix, master frame-rate conform, reconciliation of the script/manifest timeline and remaining shots are pending.
