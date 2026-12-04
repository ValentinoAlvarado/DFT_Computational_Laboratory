# Fourier image reconstruction pipeline

## First target and topology

The first pilot is an authored anonymous line-art portrait. It is a deterministic
vector fixture, not a photograph or an identity claim. It contains separate
closed outlines (face, ears, eyes, irises and mouth) and separate open strokes
(hairline, eyebrows, nose, mouth crease, neck and collar). Every path owns its
coefficient set and its own epicycle chain.

External raster-image extraction is available through
dft_studio.visualization.fourier_drawing.extract_raster_contours. It imports
OpenCV lazily; install opencv-python-headless in the existing project environment.

## Closed and open paths

A closed path uses the periodic complex series

    z(t) = sum_k c_k exp(j 2 pi k t)

An open stroke cannot be periodic without making its endpoints coincide. It is
represented by affine endpoint drift plus a periodic Fourier expansion of the
residual:

    z(t) = (1-t) z0 + t z1 + sum_k d_k exp(j 2 pi k t)

The complete stroke retains distinct endpoints. No visible closing chord is inserted.

## Error accounting

- Fourier truncation: measured between the arc-length-resampled source polyline
  and the order-K reconstruction.
- Full-order discrete fit: reported separately from the truncated fit.
- Resampling sensitivity: difference between the same order-K model fitted
  with N and 2N samples.
- Simplification: the raster pipeline compares raw and simplified polylines
  independently; it is not reported as Fourier error.
- Extraction: cannot be quantified as image-to-ground-truth error without a
  corresponding ground-truth vector trace. The manifest records this as unavailable.

OpenCV raster contour finding traces boundaries of segmented regions. For thick
raster line art those are region boundaries, not inferred centerlines. Raster
boundaries remain separate. For original open pen strokes, use explicit vector
geometry with topology metadata.

## Pilot render

Run:

    uv run python production/manim/render_fourier_image_pilot.py --quality h --fps 60

The pilot runs for 15–25 seconds. The portrait is not visible at the beginning:
the face silhouette is traced first, followed by inner features and separate
open strokes. The epicycle panel shows the chain for the currently active path.
The complete target appears only for final comparison.

A successful render and numerical tests are not visual approval. Inspect the
full video, contact sheet, independent paths, and per-contour error report
before proceeding to the Nautilus and still-life cases.
