# DFT-STUDIO V4 — Object-Oriented Cinematic Engine

## Architectural decision

The production is migrating from shot-specific scripts to a reusable, object-oriented cinematic engine. This is incremental: approved renders remain immutable; each shot is migrated only when its new implementation passes numerical, visual and media QA.

## Layered architecture

1. **Mathematical domain** — equations, domains, units and evidence classification. No graphics-library dependency.
2. **Simulation** — deterministic solvers, seeded stochastic experiments, samplers and numerical snapshots.
3. **Visualization** — fields, surfaces, contours, streamlines, vectors, projections and phase portraits.
4. **Cinematography** — camera paths, mathematical-domain transitions, shot choreography and safe-area layout.
5. **Audio** — recurring low-frequency identity, harmonic layers and absolute-timeline synchronization.
6. **Rendering adapters** — Manim, PyVista/VTK, Blender, OpenGL and FFmpeg behind stable contracts.
7. **Quality gates** — scientific invariants, visual collision checks, audio continuity and encoded-media validation.

## Implemented contracts and services

Package: `src/dft_studio/cinema/`

- `MathematicalModel`, `Simulation`, `VisualizationLayer`, `CameraRig`, `Transition`, `AudioMotif`, `RenderBackend`, `ValidationRule`: runtime-checkable Protocol ports.
- `BaseShot`, `BaseTransition`: abstract template-method bases.
- `ShotSpec`, `TimeRange`, `FrameContext`, `Rect`: immutable domain objects.
- `ComplexFieldColorMapper`: cyclic phase hue separated from fixed-scale logarithmic magnitude/relief. Zero modulus desaturates because phase is undefined; non-finite samples are masked.
- `CollisionEngine`: explicit safe-area placement and frame-level formula/geometry collision validation. It fails loudly if no approved placement exists.
- `FrequencySignature`: procedural harmonic audio whose phase is computed from absolute film time, so adjacent shots join without oscillator resets.
- `KeyframedCameraRig`: deterministic camera sampling from absolute timeline time.
- `LaplaceToZMap` / `LaplaceToZTransition`: exact exponential correspondence (z=e^{sT_s}), distinguishing the Laplace plane from the discrete Z plane.
- `CompositionalShotRenderer`: dependency-injected render backend with frame shape/dtype checks.

## SOLID and dependency direction

Mathematical objects know nothing about Manim, VTK, Blender or FFmpeg. Rendering engines are adapters behind protocols. Shot assembly uses composition; inheritance is reserved for shared lifecycle contracts. Time, units, evidence class, random seed and render settings are explicit inputs. Polymorphism lets each mathematical domain and visualization family provide its own implementation.

## Complex-field visual encoding

For a complex field (F(z,t)):
- Hue encodes wrapped phase (arg F) continuously.
- Brightness and/or surface height encode fixed-scale logarithmic magnitude.
- Contours are isolines of one named scalar quantity.
- Zeros have undefined phase and are desaturated.
- Magnitude calibration stays fixed between frames to prevent false temporal color pumping.
- Probability density, curvature and residual error use independent documented scales.

## Typography and geometry

Formula placement is measured in output-pixel coordinates. A collision is a QA failure, not a stylistic compromise. Camera paths must be sampled densely, not only at keyframes. Equation motion may contract and move into a reserved gutter before a field or surface expands into the main viewport.

## Audio continuity

Audio is generated against absolute timeline time. The recurring low-frequency signature and harmonic partials are configurable and measurable from rendered stems. Do not describe a frequency as exact without checking it. Voiceover remains a separate track.

## Production tiers and timeline reconciliation

- Approved visual workprints: 1920×1080, 24 fps.
- Repository master specification: 1920×1080, 60 fps, H.264/yuv420p.
- Uploaded script V3: six acts, twelve scenes, 45 integrated planes, estimated 41–49 min.
- Existing repository manifest: six acts, ten scenes, 41 planes, 49:00.

These statements are not silently conflated. The timeline must be formally reconciled before full-master conform. Workprint frame rate remains 24 fps until the master spec is approved and resources are assessed.

## Validation and migration

Focused tests are in `tests/cinema/`; GitHub Actions workflow `.github/workflows/cinema-engine.yml` runs them and compiles the package. Preserve approved 1.1/1.2 workprints. Build the Dirichlet/Gibbs experiment on the shared camera, audio, typography and visualization contracts. Migrate old scripts only when replacement equivalence passes QA.
