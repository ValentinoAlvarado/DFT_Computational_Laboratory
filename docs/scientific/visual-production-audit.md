# DFT-STUDIO — Visual production audit and acceptance gates

**Current target:** `main` at commit `99e5af6` and pilot render workflow `47405448836`.  
**Scope:** repository code, catalogue, storyboard, workflow and downloadable prototype frames.

## Executive finding

The 48-record catalogue is not equivalent to 48 independently art-directed animations. The chapter modules delegate to one generic renderer and should not be treated as approved cinematographic scenes.

The Fourier epicycles pilot now has an independent scene, numerical Fourier-curve analysis, complex-plane mapping, epicycle geometry, safe-frame checks and a preview pipeline. The workflow completed successfully and published a preview MP4 plus seven inspection frames and a contact sheet. However, visual inspection of the contact sheet reveals remaining issues: the long oblique camera angle compresses the curve; the upper equation and status indicator collide; the plane and epicycle geometry are too small relative to the frame. Therefore the pilot is **NOT APPROVED** at this revision.

## Corrections for the next preview

- Use a frontal orthographic layout for the mathematical construction; reserve 3D tilt for a short transition after the planar demonstration.
- Separate title, formula and truncation-status zones; never overlay status text on the coefficient equation.
- Enlarge the mathematical plane and curve, and show individual signed vectors, radius circles and endpoint distinctly.
- Animate the truncated reconstruction first, then grow omitted harmonic amplitudes continuously.
- Keep all typography fixed to the camera while world geometry moves.
- Close with a visual morph from the curve to a concise mathematical statement.

## Scientific scope

The pilot curve is a deterministic finite Fourier polynomial with active harmonics \(1,-2,4,6\). The full-order numerical residual is expected to be at roundoff level; it is not evidence of universal convergence or experimental reproduction. The scene is S1 synthetic geometry.

The applications in the catalogue remain coverage labels until they receive separate, method-faithful scenes. Preserve S1/R2 only where the research register supports them. Document classes [A]/[B]/[C] must be imported from their authoritative source mapping, never guessed.

## Acceptance gate

1. Numerical unit tests pass.
2. Manim scene imports and renders independently.
3. Preview video plays completely.
4. Contact sheet and frames show no overlaps, clipping, oblique compression or detached vectors.
5. Formula matches the computation, including signed negative harmonics.
6. The endpoint trace and full curve close continuously.
7. No 48-clip feature render is triggered until a scene-specific preview is visually approved.
