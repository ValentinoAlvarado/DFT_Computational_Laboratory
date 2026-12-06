# DFT-STUDIO V5 — Object-Oriented Cinematic Engine

## Architectural decision

The film is migrating from shot-specific scripts to a reusable, object-oriented cinematic engine. This is incremental: approved renders remain immutable; each shot is migrated only after its replacement passes mathematical, visual, audio and media QA.

## Layered architecture

1. **Mathematical domain** — equations, domains, units and evidence classification. No graphics-library dependency.
2. **Simulation** — deterministic solvers, seeded stochastic experiments, samplers and numerical snapshots.
3. **Visualization** — fields, surfaces, contours, streamlines, vectors, projections and phase portraits.
4. **Cinematography** — camera paths, mathematical-domain transitions, shot choreography and safe-area layout.
5. **Audio** — recurring low-frequency identity, harmonic layers and absolute-timeline synchronization.
6. **Rendering adapters** — Manim, PyVista/VTK, Blender, OpenGL and FFmpeg behind stable contracts.
7. **Quality gates** — scientific invariants, visual collision checks, audio continuity and encoded-media validation.

## Mathematical domain package

Package: `src/dft_studio/mathematics/`

- `ComplexPlaneGrid`: uniform sampling grid for C.
- `ComplexPolynomial`: polynomial evaluation and complex roots, with ascending coefficient convention.
- `ConjugateFourierPair`: real harmonic represented by positive/negative complex phasors; enforces conjugate symmetry.
- `FiniteFourierSeries`: composition of real harmonics and odd-harmonic square-wave partial sums.
- `FiniteZTransform`: finite bilateral Laurent polynomial with explicit region-of-convergence membership and z=0 handling.

## Cinematic engine package

Package: `src/dft_studio/cinema/`

- Protocol ports: `MathematicalModel`, `ComplexFieldModel`, `Simulation`, `VisualizationLayer`, `CameraRig`, `Transition`, `AudioMotif`, `RenderBackend`, `ValidationRule`.
- Abstract template bases: `BaseShot`, `BaseTransition`.
- Immutable domain objects: `ShotSpec`, `TimeRange`, `FrameContext`, `Rect`.
- `ComplexFieldColorMapper`: cyclic hue from arg(F) and fixed-scale logarithmic brightness/height from |F|. Zeros desaturate because phase is undefined; non-finite samples are masked.
- `CollisionEngine`: measured safe-area placement and explicit failure when equations overlap protected geometry.
- `MathematicalGutter`, `STIXMathRenderer`, `FrameCompositor`: object-oriented TeX/STIX layout and composition with overflow checks.
- `FrequencySignature`: absolute-time phase, fixed gain, harmonic partials and optional sinusoidal frequency modulation; adjacent audio chunks match sample-for-sample.
- `KeyframedCameraRig`: continuous camera sampling on absolute timeline time.
- `LaplaceToZMap` and `LaplaceToZTransition`: exact exponential correspondence z=exp(s Ts), with stability regions preserved.
- `CinematicTimeline`: validates shot IDs, gaps, overlaps, frame rates and absolute-time shot lookup.
- `CompositionalShotRenderer`: injected backend with strict RGB frame shape/dtype checks.

## SOLID and dependency direction

Mathematical objects know nothing about Manim, VTK, Blender or FFmpeg. Rendering engines are adapters behind protocols. Shot assembly uses composition; inheritance is reserved for shared lifecycle contracts. Time, units, evidence class, random seed and render settings are explicit inputs. Polymorphism lets each mathematical domain and visualization family provide its own implementation.

## Complex-field visual encoding

For a complex field F(z,t):
- Hue encodes wrapped phase arg(F) continuously.
- Brightness and/or surface height encode fixed-scale logarithmic magnitude.
- Contours are isolines of one named scalar quantity.
- Zeros have undefined phase and are desaturated.
- Magnitude calibration stays fixed between frames to prevent false temporal color pumping.
- Probability density, curvature and residual error use independent documented scales.

## Typography and geometry

Formula placement is measured in output-pixel coordinates. A collision is a QA failure, not a stylistic compromise. Camera paths must be sampled densely, not only at keyframes. Equations may contract and move into a reserved gutter before a field or surface expands into the main viewport.

## Audio continuity

Audio is generated against absolute timeline time. Fixed gain prevents chunk-to-chunk volume pumping; oscillator phase is not reset at shot boundaries. Harmonic partials and sinusoidal FM are configurable. Do not describe a frequency as exact without checking its source spectrum. Voiceover remains a separate track.

## Pilot migration: Shot 1.2

The renderer source now uses `ConjugateFourierPair`, `FiniteFourierSeries`, `FrequencySignature`, `MathematicalGutter` and `FrameCompositor`. The previously approved MP4 has **not** been re-rendered from the migrated source. Its visual/audio equivalence must be checked before the migration is considered fully validated.

## Production tiers and timeline reconciliation

- Approved visual workprints: 1920×1080, 24 fps.
- Repository master specification: 1920×1080, 60 fps, H.264/yuv420p.
- Uploaded script V3: six acts, twelve scenes, 45 integrated planes, estimated 41–49 min.
- Existing repository manifest: six acts, ten scenes, 41 planes, 49:00.

These statements are not silently conflated. The timeline must be formally reconciled before full-master conform. Workprint frame rate remains 24 fps until the master spec is approved and resources are assessed.

## Validation and migration

Focused tests are in `tests/cinema/`. The dedicated GitHub Actions workflow runs those tests, Ruff and bytecode compilation. An earlier run reported failures but its log endpoint was unavailable; do not claim a pass. The latest workflow preserves diagnostic logs as an artifact.

Next: obtain a fresh CI result, correct any defects, re-render Shot 1.2 from migrated source for equivalence, and then implement Shot 1.3 (Dirichlet pointwise convergence) using the shared engine.
