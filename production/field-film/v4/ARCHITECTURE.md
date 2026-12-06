# DFT-STUDIO V5 — Object-Oriented Cinematic Engine

## Architectural decision

The film is migrating from shot-specific scripts to a reusable, object-oriented cinematic engine. This is incremental: approved renders remain immutable; each shot is migrated only after its replacement passes numerical, visual, audio and media QA.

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
- `DirichletSquareWave`: periodic BV model, one-sided jump limits, midpoint value, Fourier partial sums and total variation.

## Cinematic engine package

Package: `src/dft_studio/cinema/`

- Protocol ports: `MathematicalModel`, `ComplexFieldModel`, `Simulation`, `VisualizationLayer`, `CameraRig`, `Transition`, `AudioMotif`, `RenderBackend`, `ValidationRule`.
- Abstract template bases: `BaseShot`, `BaseTransition`.
- Immutable domain objects: `ShotSpec`, `TimeRange`, `FrameContext`, `Rect`.
- `ComplexFieldColorMapper`: cyclic phase hue and fixed-scale logarithmic magnitude/relief.
- `CollisionEngine`: measured safe-area placement; formula/geometry overlaps fail explicitly.
- `MathematicalGutter`, `STIXMathRenderer`, `FrameCompositor`: reusable TeX/STIX layout and composition.
- `FrequencySignature`: absolute-time phase, fixed gain, harmonic partials and optional sinusoidal FM.
- `KeyframedCameraRig`: deterministic camera sampling on the absolute timeline.
- `LaplaceToZMap` and `LaplaceToZTransition`: exact exponential correspondence (z=e^{sT_s}).
- `CinematicTimeline`: validates continuity, overlaps, FPS and shot lookup.
- `CompositionalShotRenderer`: dependency-injected rendering backend with strict RGB frame checks.

## First POO-built convergence shot

Act I / Shot 1.3 uses the Dirichlet mathematical model, a dedicated 3D scalar-field layer, keyframed camera, shared STIX/TeX gutter, frame compositor and continuous audio signature. The signed amplitude is encoded with an independent diverging scale; it is not mislabeled as phase. The jump and continuity tracks are highlighted independently. Gibbs overshoot is not measured in this shot; it is reserved for Shot 1.4.

## CI / validation

Focused tests are in `tests/cinema/`. The local Python 3.13.5 / pytest 9.0.2 run passed 43 tests and bytecode compilation. Previous GitHub Actions jobs failed but their log blobs were unavailable; no green CI claim is made until a fresh run is inspected.

## Production tiers and timeline reconciliation

- Approved visual workprints: 1920×1080, 24 fps.
- Repository master specification: 1920×1080, 60 fps.
- Uploaded script V3: six acts, twelve scenes, 45 integrated planes, estimated 41–49 min.
- Existing repository manifest: six acts, ten scenes, 41 planes, 49:00.

These statements are not silently conflated. Timeline reconciliation and master conform remain pending.
