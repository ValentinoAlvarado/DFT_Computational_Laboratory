# DFT-STUDIO — Fourier Image Reconstruction / Portrait Pilot

## Production objective

The first image-reconstruction pilot is a 20-second original line-art portrait. Its defining operation is the Fourier epicycle chain: each complex coefficient creates a rotating vector, the vectors are joined head-to-tail, and the last endpoint traces one independent illustration path.

This is a mechanism study, not a copy of another publisher's graphic identity. The portrait at assets/illustrations/portrait_line_art.svg is an original stylized drawing, not a real-person likeness and not a raster photograph placed behind the animation.

## Source geometry and topology

The portrait contains 23 independent SVG paths:

- 8 closed contours, including hair, face, eyes, irises and pupils.
- 15 open strokes, including ears, facial features, neck, shoulders and detail lines.

No path is concatenated with another. Each closed contour receives its own periodic Fourier series. Each open stroke receives a reflection extension: traverse the authored path forward, then backward, without duplicating either endpoint. The animation uses only the forward half-period, \(t\in[0,1/2]\). The reflected half only supplies periodic boundary conditions; it is not shown as a false closing chord.

## Numerical pipeline

The current pilot's reproducible source pipeline is:

1. Load each editable SVG path and preserve its identifier, category, color and open/closed state.
2. Evaluate cubic and quadratic Bezier segments into deterministic source polylines.
3. Remove duplicate consecutive vertices.
4. Resample uniformly by cumulative arclength.
5. Convert coordinates into the centered complex plane.
6. For closed traces, use the sampled period directly. For open traces, build the reflected periodic extension.
7. Compute \(c_k=N^{-1}\sum_n z_n e^{-j2\pi kn/N}\) using the FFT.
8. Reconstruct with \(z_K(t)=\sum_{|k|\le K}c_ke^{j2\pi kt}\).
9. Store coefficients, topology, sampling settings and error-by-order diagnostics in JSON.
10. For raster input, record extraction parameters, source hash, topology warnings and simplification error.
11. Export independent vector paths and store coefficients, topology, sampling settings and error-by-order diagnostics in JSON.
12. Render separate camera passes and inspect the complete master and contact sheet.

The current authored-vector pilot uses 320 samples per source path and maximum harmonic order \(K=40\). The same preparation command also accepts raster line art (PNG, JPEG and other Pillow-readable formats). Its raster path converts to grayscale, optionally blurs, applies Otsu or a fixed threshold, estimates foreground polarity, removes small connected components, thins strokes with Zhang–Suen, traces the pixel graph into independent branches, simplifies with RDP and resamples by arclength. It exports the resulting paths as SVG and records source hash, threshold, dimensions, branch counts and simplification error. This is a centerline extractor for high-contrast line art, not a general-purpose photograph-to-vector engine. Crossings, merged junctions and ambiguous branches can change skeleton topology and require manual correction before rendering.

## Mathematical conventions

For a closed path:

\[
z(t)=x(t)+jy(t),\quad t\in[0,1],\qquad
c_k=\int_0^1z(t)e^{-j2\pi kt}\,dt.
\]

The sampled implementation uses the DFT quadrature convention documented in the JSON manifest. A term is

\[
v_k(t)=c_ke^{j2\pi kt},
\]

and the chain is evaluated in head-to-tail order. All harmonics belonging to one trace share the same normalized phase parameter \(t\). Positive and negative signed frequencies use distinct visual identities.

For an open path \(p_0,\ldots,p_{N-1}\), the periodic sample sequence is

\[
[p_0,p_1,\ldots,p_{N-1},p_{N-2},\ldots,p_1].
\]

Only \(0\le t\le 1/2\) is drawn. The return traversal exists solely to construct a periodic function without introducing a visible connector.

## Cinematic construction

The master is 20 seconds, 1920×1080, 60 FPS:

| Segment | Duration | Visual objective |
|---|---:|---|
| Silhouette group | 4.6 s | Hair, face, ears, neck and shoulders emerge as separate paths |
| Detail group | 3.3 s | Hairline, ear folds and collar |
| Feature group | 6.7 s | Eyebrows, eyes, irises, pupils, nose and mouth |
| Comparison / final view | 5.4 s | Return to the whole portrait and overlay the target paths for inspection |

Two independent MovingCameraScene passes are rendered against this same 20-second schedule. The main camera draws the complete portrait. The detail camera follows the epicycle chain of the independent hair-silhouette path and is composited as an inset. That inset is an explanatory close-up, not a claim that all 23 chains are simultaneously displayed at full scale.

The epicycle close-up includes the center-to-tip vector chain, circumferences for visible radii, signed harmonic colors, a common phase clock, a selected \(k=+1\) coefficient label and a dissipating endpoint trail. The main camera changes scale while the facial details are drawn and returns to the full composition for the target comparison.

## Error accounting

The preparation report and manifest distinguish:

- **Fourier truncation error:** difference between the resampled source path and its finite-order Fourier reconstruction.
- **Resampling deviation:** source vertices relative to the arclength-resampled polyline.
- **Raster extraction / simplification error:** measured in source pixels from raster skeleton paths to simplified paths; it is recorded separately and is not inferred from the Fourier residual.

Metrics are stored per contour and per harmonic order. The report also records an aggregate RMSE weighted by periodic sample count. This value is in model coordinates, not pixels. It does not establish perceptual similarity or aesthetic approval.

## Reproduction

~~~bash
uv sync --locked --extra dev --extra cinema
uv run python production/manim/prepare_fourier_image.py
uv run python production/manim/prepare_fourier_image.py --input path/to/line-art.png --output outputs/RASTER_LINE_ART
uv run pytest
uv run python production/manim/render_fourier_image_pilot.py --quality h --fps 60
~~~

The renderer verifies both source passes and the composite with FFprobe. The contact sheet is a screening aid; it does not replace viewing the complete MP4 at full resolution. The default pilot source remains the authored SVG so the 20-second cinematic test is deterministic; raster ingestion is independently exercised with synthetic-image unit tests and can be run on a real reference through the command above.

## Acceptance gates

1. Each source path remains independent; no synthetic connector is drawn.
2. Closed and open topology is preserved.
3. Every visible chain endpoint is the sum of its own signed Fourier vectors.
4. All harmonics in a given chain use the same phase time.
5. The endpoint progressively traces the portrait rather than revealing a complete source image.
6. The full portrait remains recognizable after each construction stage.
7. The target overlay, camera changes, trail and final framing are inspected in the rendered video.
8. Render/CI success is not treated as visual approval.

## Next cases

After the portrait proof passes visual review, the next 2D cases are the Nautilus shell (separate external and internal strokes) and then the still-life composition (independent contours per vessel, cup and plate). Any 3D interpretation is a distinct model and is not evidence supplied by a 2D Fourier reconstruction.
