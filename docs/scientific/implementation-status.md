# Implementation status

## Numerical foundation

- Finite DFT and inverse DFT with explicit normalization conventions.
- DFT matrix and frequency-bin construction.
- Windowed periodogram and Welch PSD with explicit density/spectrum scaling.
- Numerical finite-support Z-transform evaluation.
- Causal LTI difference-equation filtering and rational response on the unit circle.
- Moving-average FIR coefficients, cascade response and nontrivial unit-circle zeros.
- S1 synthetic experiments for off-bin spectral leakage and a moving-average cascade.
- Fourier analysis of complex periodic curves, signed coefficient recovery, reconstruction, sampled truncation RMS and its finite-model Parseval prediction.

## Canonical production timeline

- New machine-readable manifest: six acts, ten scenes, 41 planes, 2940 seconds and 176400 frames at 60 FPS.
- A validator checks IDs, scene/act membership, gap-free intervals and the exact sum of plane durations.
- The figure register preserves the storyboard's [A]/[B]/[C] labels while keeping source verification and S1/R2 reproduction status explicitly pending.
- The former 48-clip / 30-minute catalogue is legacy material. It is not the source of truth for the 49-minute film and its generic renderer is not an accepted production path.

## Visual prototype — Fourier epicycles

- Independent Manim scene using mathematical notation, figure references and computed scalar metrics on screen; the Cartesian graph-paper grid is removed.
- Signed positive/negative harmonics; a restrained atmospheric field, sparse parallax particles, luminous vectors and partial directional arcs support the complex-valued curve without a machine-dashboard look.
- Progressive orders \(K=1,3,9,32\) with continuous harmonic activation, a layered endpoint glow and two dissipating trace layers.
- Sampled RMSE is checked against the Parseval prediction for the same finite coefficient set.
- The scene is a prototype for P04–P06, not a completed four-minute scene. Visual acceptance remains pending full MP4 inspection; the final contour must not disappear.

## Not yet implemented or approved

- FFT butterfly pilot.
- Exact Dirichlet kernel versus asymptotic sinc pilot.
- DPSS eigenvectors/eigenvalues and multitaper pilot.
- Z-plane ROC / poles / zeros / BIBO pilot.
- A publication-specific 3D scientific application pilot.
- Separate visual identities for the remaining planes.
- Complete primary-source traceability: exact equation, page/figure/table, convention, assumptions, units, available/missing data and parameter derivations for each figure.
- Publication-specific algorithms and R2 reproductions that require raw datasets or external benchmarks.
- Independent narration, audio synchronization, per-scene exports, six act exports and final 49-minute assembly.

A passing unit test proves only the conditions actually tested. A successful render is not visual approval, and a visual prototype is not a paper reproduction.
