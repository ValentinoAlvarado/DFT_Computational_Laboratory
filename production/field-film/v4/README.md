# DFT-STUDIO — Field Film Production V4

## Completed visual workprints

- Act I / Shot 1.1 — Fourier heat bar: 35 s, 840 frames.
- Act I / Shot 1.2 — Real trigonometric series and complex exponential form: 30 s, 720 frames.

Total approved visual workprint runtime: **65 seconds**. Both are 1920×1080, 24 fps, H.264 with AAC stereo at 48 kHz; both passed full FFmpeg decode verification.

## Next production shot

**Act I / Shot 1.3 — Dirichlet conditions and pointwise convergence.** The next implementation will reuse the cinematic engine contracts instead of growing a monolithic shot script.

## Cinematic engine

- Typed domain objects and shot/frame contexts.
- Protocol ports for mathematical models, simulations, visual layers, cameras, transitions, audio and render backends.
- Abstract shot and transition bases.
- Cyclic complex-phase hue separated from fixed-scale modulus.
- Safe-area collision detection for equations and protected geometry.
- Camera keyframes sampled on absolute film time.
- Exact Laplace-to-Z correspondence.
- Procedural frequency signature with absolute-time phase continuity.
- Backend-agnostic compositional renderer.
- Focused unit tests and GitHub Actions CI.

See [ARCHITECTURE.md](ARCHITECTURE.md).

## Shot 1.2 mathematics

A real harmonic is decomposed into a conjugate pair of complex phasors. Positive frequency rotates counterclockwise in cyan; negative frequency rotates clockwise in amber. Their imaginary components cancel and the sum projects onto the real axis. The closing odd-harmonic square-wave reconstruction is explicitly illustrative; Dirichlet convergence and Gibbs remain separate subsequent topics.

## Recurring sound signature

The first two procedural score stems share a low-frequency tonal motif with harmonic partials. Audio continuity is implemented by evaluating oscillator phase on the absolute film timeline; the measured source WAV and FFT metadata belong in each delivery package. The score is original procedural audio, not recorded narration.

## Production boundaries

The current shots are visual workprints, not a finished feature master. Recorded narration, final film mix, master conform and full-film QA remain pending. See `PRODUCTION_STATUS.json` and shot manifests.
