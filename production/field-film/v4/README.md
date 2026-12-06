# DFT-STUDIO — Field Film Production V4 / Engine V5

## Completed visual workprints

- Act I / Shot 1.1 — Fourier heat bar: 35 s, 840 frames.
- Act I / Shot 1.2 — Real trigonometric series and complex exponential form: 30 s, 720 frames.

Total approved visual workprint runtime: **65 seconds**. Both are 1920×1080, 24 fps, H.264 with AAC stereo at 48 kHz; both passed full FFmpeg decode verification.

## Object-oriented production engine

The engine is being migrated from long shot scripts into typed mathematical models and composable cinematic services.

- Mathematical models: complex-plane grids, complex polynomials, conjugate Fourier pairs, finite Fourier series and finite-support bilateral Z transforms.
- POO contracts: mathematical models, complex fields, simulations, visualization layers, camera rigs, transitions, audio motifs, render backends and validation rules.
- Reusable services: typed shot/frame/timeline objects, camera keyframes, safe-area collision detection, STIX/TeX gutter and frame compositor, complex phase/modulus mapper, continuous audio signature and backend-injected frame renderer.
- CI and regression tests: `tests/cinema/` and `.github/workflows/cinema-engine.yml`.

See [ARCHITECTURE.md](ARCHITECTURE.md) and [architecture migration report](reports/architecture_migration.md).

## Pilot source migration

The Shot 1.2 renderer source now delegates phasor geometry and odd-harmonic reconstruction to the shared Fourier models, audio synthesis to the shared frequency-signature service, and typography/compositing to the common engine.

**The previously approved MP4 has not been re-rendered after this source migration.** The migration must pass a new render and equivalence QA before being called complete.

## Next shot

After validating the migrated Shot 1.2 source, continue with **Act I / Shot 1.3 — Dirichlet conditions and pointwise convergence**.

## Production boundaries

These are visual workprints, not the finished feature master. Recorded narration, final film mix, frame-rate conform, full timeline reconciliation and full-film QA remain pending.
