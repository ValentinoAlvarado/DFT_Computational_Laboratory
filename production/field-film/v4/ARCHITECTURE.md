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

Focused tests are in `tests/cinema/`. Historical checkpoints passed 43 and later 64 tests before the V5.1 multi-view/cache/render-farm/static-raster modules were added. The new regression tests are committed, but current-head pytest, Ruff and compileall are not yet verified. Latest GitHub Actions runs failed and the log blobs were unavailable; no green CI claim is made.

## Production tiers and timeline reconciliation

- Approved visual workprints: 1920×1080, 24 fps.
- Repository master specification: 1920×1080, 60 fps.
- Uploaded script V3: six acts, twelve scenes, 45 integrated planes, estimated 41–49 min.
- Existing repository manifest: six acts, ten scenes, 41 planes, 49:00.

These statements are not silently conflated. Timeline reconciliation and master conform remain pending.


## Reusable field geometry

Package: `src/dft_studio/cinema/field_geometry.py`

- `PerspectiveProjection`: backend-independent camera-space perspective projection for arbitrary 3D point grids.
- `DivergingFieldPalette`: fixed signed-scalar encoding with negative, neutral and positive anchors. It is deliberately separate from cyclic complex phase.
- `ComplexFieldColorMapper`: complex phase maps cyclically to hue; fixed logarithmic modulus controls brightness and relief. At zeros, phase is undefined and saturation is removed.
- Projection and palette behavior have dedicated regression tests in `tests/cinema/test_field_geometry.py`.

## Gibbs demonstration

The reusable scalar-field renderer is `production/shots/act_i_shot_1_4.py`. It implements `GibbsPhenomenonShot(BaseShot)` and composes a perspective-projected field layer, keyframed camera, signed diverging palette, shared STIX/TeX mathematical gutter and absolute-time procedural audio signature.

The model in `src/dft_studio/mathematics/gibbs.py` evaluates finite odd-harmonic partial sums and the first-crest metrics. It separates finite-order percentages from the asymptotic universal value (8.948987...% of the complete jump). The workprint uses cutoffs 5, 15, 50 and 200, then maps the local angular coordinate to (u=(M+1)\theta) to reveal the limiting profile.

## Historical production checkpoint

The first four Act I workprints totaled 123 seconds. The current inventory is six workprints (190 seconds): I/1.1, I/1.2, I/1.3, I/1.4, I/1.4B and II/2.1. Earlier shot-specific QA results remain valid for those individual renders, but the 64-test focused suite predates the V5.1 multi-view/cache/render-farm additions. Current-head validation is pending.


## Shot 1.4B — norm-level Fourier convergence

The renderer `production/shots/act_i_shot_1_4b.py` composes a one-sided local residual surface near the jump, a separate L2/L-infinity norm chart, a 12x macro of the finite partial sums and a through-black transition to a Hilbert-space orthogonal projection. The math model is `src/dft_studio/mathematics/gibbs_norms.py`; six focused tests cover Parseval-tail decay, the non-vanishing essential-supremum lower bound, slope growth, amplitude scaling and cutoff parity.

Scientific distinction: the lower bound `||f-S_N||_infinity >= A` follows from the one-sided jump limit. It is not the finite Gibbs crest excess (~0.179A for large N). The shot keeps these quantities separate and never assigns a derivative to the discontinuous target function.

Six visual workprints are complete (190 seconds). Shot II/2.1 is already rendered. The next source-defined plane is **II/2.2 — Teorema de Parseval y conservación de energía** (28 seconds), on page 7 of the uploaded script.


## V5.1 — Multi-viewport scene graph and acceleration

The next layer is no longer a fixed gutter-plus-field compositor. `SceneGraph` accepts independent `ViewportSpec` objects, each with normalized geometry, ordered nodes, camera ID, opacity, background and z-index. A viewport can hold multiple reusable nodes. Implemented nodes: `PlotNode`, `BarChartNode`, `HeatmapNode`, `RasterImageNode`, `PolylineNode`, `TextNode` and `LegacyLayerNode`.

Layout strategies:
- `GridLayout`: concurrent 2×2, 3×2 or arbitrary N-panel charts.
- `MosaicLayout`: unequal cell spans.
- `HeroWithInsetsLayout`: full-canvas hero with floating analytical views.
- `FreeformLayout`: authored normalized rectangles and explicit overlays.
- `LayoutTransition`: smoothstep movement/resize and z-order change between layouts.

Performance modules:
- `ArrayArtifactCache`: canonical parameter + source-array SHA-256 cache, NPZ without pickle, atomic writes.
- `ChunkedRenderFarm`: bounded subprocess concurrency, individual logs, valid-chunk resume and FFprobe validator.
- Plot axis limits and source series are prepared at node construction, not recalculated each frame.
- SceneGraph has a bounded in-memory LRU for static node rasters keyed by node identity and viewport dimensions; time-revealed plots/polylines and legacy layers bypass it. Cache hit/miss/eviction counters are exposed for benchmarks.
- Benchmark script reports throughput, mean frame time and p95; no fixed speedup claim is valid until measured on the target workstation.

Example composition: waveform, Fourier magnitude bars, complex-plane trajectory and truncation error can be viewed concurrently in a 2×2 grid or transformed into a complex-plane hero with floating insets. Layout is chosen by mathematical narrative, not a permanent screen split.

Compatibility is maintained through `LegacyLayerNode`, so earlier visual layers can migrate incrementally into the graph rather than being rewritten all at once.
