# DFT-STUDIO — Multi-view composition and render acceleration

## Why this layer exists

A shot is not a fixed left-text/right-image pair. It is a scene graph whose viewports can contain any mix of scientific plots, complex-plane geometry, scalar fields, equations, image references, vector constructions and telemetry. Layout is an independent decision from scientific content.

## Layout strategies

- `GridLayout`: responsive 2×2, 3×2 or N-panel charts.
- `MosaicLayout`: asymmetric spans, such as a large field with three diagnostic plots.
- `HeroWithInsetsLayout`: full-canvas hero geometry with one to four floating analytical views.
- `FreeformLayout`: exact normalized rectangles and z-order, with overlaps rejected unless expressly enabled.
- `LayoutTransition`: smoothstep interpolation between layouts, including z-order changes, so a grid can morph into a hero view with floating diagnostics.

An actual viewport has its own independent camera identifier, z-index, opacity, background and ordered nodes. Multiple graphs are first-class content, not a hard-coded screen split. Each viewport can be updated or animated independently on the same absolute film clock. `SceneGraph.render(frame, layout_transition.sample(progress))` applies interpolated viewport rectangles and z-order for a continuous layout change.

## Scene nodes

- `PlotNode` and `PlotSeries`: Pillow-native line charts; data arrays and axis limits are prepared once at construction. Rendering maps prepared arrays to pixels rather than recreating a Matplotlib figure for every frame.
- Static raster LRU: `SceneGraph` caches the rendered tile for time-invariant plots, labels, images, heatmaps and bars by node identity and viewport size. Its byte limit is configurable and exposes hits, misses, evictions and memory use. Revealed polylines/plots and legacy layers bypass the cache.
- `HeatmapNode`: fixed-scale diverging scalar field.
- `BarChartNode`: coefficient, mode-energy or histogram bars.
- `RasterImageNode`: source/reference raster with contain/cover/stretch fitting.
- `PolylineNode`: normalized vector geometry with timed reveal.
- `PolylineNode`: normalized geometry with optional time-based reveal.
- `TextNode`: floating labels or equations.
- `LegacyLayerNode`: adapter for existing `VisualizationLayer` implementations, allowing gradual migration instead of a rewrite.

Example: a hero complex field, spectrum inset, phase portrait and residual chart can coexist in a 2×2 grid or asymmetric mosaic. A later beat may animate the spectrum into a larger inset while the hero remains full-frame.

## Persistent numerical cache

`ArrayArtifactCache` keys each entry by canonical parameters and SHA-256 fingerprints of the source arrays (dtype, shape and bytes). It uses NPZ without pickle and atomic replacement. Reuse Fourier coefficients, contour simplifications, eigenpairs, lookup tables, camera-independent meshes and other expensive deterministic outputs across shots. Separately, reuse static node rasterizations within a scene graph. Static-node caching is bounded by an LRU byte limit; any node with time-dependent reveal/state must bypass it.

Do not cache a frame by time alone. Include every mathematical input and relevant algorithm/version parameter in the cache key. Never reuse a geometry cache after changing source pixels, masks, normalization or boundary conditions.

## Parallel resumable rendering

`ChunkPlan` splits a shot into half-open frame intervals. `ChunkedRenderFarm` runs each chunk as an independent subprocess with a bounded worker pool. Valid outputs can be skipped on resume. Every job writes a separate log; optional FFprobe validation checks frame count, dimensions and frame rate.

Suggested operational defaults:
- Start with 2 workers on memory-heavy 3D scenes and 3–4 workers on 2D/vector scenes.
- Benchmark a short interval before increasing concurrency; GPU/Blender jobs should not oversubscribe VRAM.
- Cache mathematical arrays once, but do not put the same output path in two jobs.
- Use 48–120 frames per chunk as an initial range, then tune by scene complexity and restart cost.

The worker count is configurable; do not promise a fixed speedup. The practical gain comes from eliminating repeated calculations and rendering independent chunks concurrently. Benchmark each scene class before calling it faster.

## Extension contract for new shot work

A new shot should declare its mathematical model, cache keys, scene nodes, layout strategy, independent camera rigs, global time range, output profile and chunk plan. It should reuse prior models and nodes rather than implementing another local plotting/compositing stack.
