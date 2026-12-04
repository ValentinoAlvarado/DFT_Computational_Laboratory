# DFT-STUDIO — Visual Storyboard Pilot 01

**Prototype:** Fourier epicycles and truncation error  
**Scene:** `FourierEpicyclesPilot`  
**Evidence:** S1 — deterministic synthetic geometry; no experimental measurements  
**Purpose:** validate the mathematical visual language, a scene-specific choreography and the inspection workflow before expanding the feature.

## Mathematical object

\[
c_k=\int_0^1 z(t)e^{-j2\pi kt}\,dt,
\qquad
z_K(t)=\sum_{k=-K}^{K}c_ke^{j2\pi kt}.
\]

The visual uses a finite synthetic polynomial with active harmonics \(1,-2,4,6\). It therefore provides a controlled construction test. The full-order residual is numerical roundoff, not an empirical or universal convergence result.

## Revised visual direction

1. **Establish the plane:** title resolves; a restrained grid is drawn; the complex contour appears as a dim reference.
2. **Build the first approximation:** show only the signed modes \(k=1\) and \(k=-2\), with separate rotating radii, vectors and endpoint. The endpoint leaves a persistent trace.
3. **Expose truncation:** report the computed relative L² residual in a dedicated overlay zone, separate from the equation.
4. **Add missing harmonics:** grow \(k=4\) and \(k=6\) continuously from zero amplitude while the viewer sees the orbit change.
5. **Trace the full curve:** run the endpoint around one full period. Negative harmonics retain their opposite rotation.
6. **Reveal depth briefly:** only after the planar proof, tilt the mathematical plane, hold briefly, and return to the frontal view. Typography remains camera-fixed.
7. **Close the idea:** remove the construction and morph the title into a one-sentence mathematical conclusion.

## Composition rules

- Main mathematical explanation is frontal/orthographic. No prolonged oblique camera that collapses the plane.
- Title/subtitle occupy the upper safe zone; formula stays in the lower zone; status indicator is isolated in the upper-right zone.
- Text remains fixed to the camera. Mathematical geometry moves in world coordinates.
- Radii, arrows, accumulated endpoint and trace are independently visible.
- The 3D tilt is a short reveal, not the default camera orientation.

## Acceptance

Reject on overlap, cropping, loss of curve scale, detached endpoint, incorrect signed rotation, discontinuity in harmonic gain, or mismatch between computed and displayed residual. Preview video and sampled frames must be inspected before approving higher render quality.
