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

## Canonical production timeline — V4.4

- Source-of-truth manifest: six acts, 12 scenes and 52 shots, transcribed from the 24-page V4.4 PDF.
- Runtime table is encoded and validated: 55:06 at 130 wpm, 51:36 at 140 wpm and 48:34 at 150 wpm, including 4:00 of active demonstrations and 2:00 of transitions.
- The V4.4 validator checks unique IDs, act/scene/shot associations, nested and flat shot indexes, and aggregate runtime arithmetic. Fourteen unit tests cover manifest integrity and the numerical heat/Gibbs kernels.
- The previous 49:00 / 10-scene / 41-plane manifest remains the V3 historical baseline; it is not the V4.4 timeline.
- Evidence classes [A]/[B]/[C] remain distinct from S1/R2 computational reproduction status. No R1 reproduction is claimed.

## Existing visual prototype — Fourier epicycles

- Independent Manim scene using mathematical notation, figure references and computed scalar metrics on screen; the Cartesian graph-paper grid is removed.
- Signed positive/negative harmonics; a restrained atmospheric field, sparse parallax particles, luminous vectors and partial directional arcs support the complex-valued curve without a machine-dashboard look.
- Progressive orders \(K=1,3,9,32\) with continuous harmonic activation, a layered endpoint glow and two dissipating trace layers.
- Sampled RMSE is checked against the Parseval prediction for the same finite coefficient set.
- This earlier prototype is an S1 visual experiment and is not a completed V4.4 scene.

## V4.4 critical Manim prototypes

- **M1.1 — `M11HeatEquation`:** 1D heat equation with analytically derived sine-series coefficients for a rectangular initial profile; each spatial eigenmode decays as \(e^{-\alpha(n\pi/L)^2t}\), then transitions to periodic complex harmonics in \(L^2([0,T_0])\).
- **M1.4 — `M14GibbsL2LInf`:** synchronized square-wave partial sums for `N=5,25,125,500`, integrated squared error over one period, essential-supremum lower bound \(|\Delta|/2\), and the local Gibbs excess.
- **M4.3 — `M43SEMGEMStoryboard`:** qualitative S1 GEM/SEM storyboard using the source physical parameters, the 18-pole truncation and requested time snapshots. The source does not provide the complex pole/residue table; this is not a numerical reproduction of Fig. 5.
- **M5.2 — `M52SamplingAliasing`:** 7 kHz sampled at 10 kHz; the 11 samples are identical to a 3 kHz cosine, with the noncausal/infinite-support sinc interpolator labelled.
- **M6.3 — `M63CooleyTukeyButterfly`:** three radix-2 butterfly stages and the direct-versus-FFT operation-count comparison at `N=2²⁰`.
- **M6.6 — `M66DPSSMultitaper`:** computes the sinc-kernel prolate matrix with the exact diagonal `B[n,n]=2W`, solves its eigensystem using `numpy.linalg.eigh`, and plots the actual leading tapers and concentration eigenvalues.
- A dedicated GitHub Actions workflow installs Manim, runs lint/tests/manifest validation, renders low-quality previews and uploads MP4s/contact sheets. Render success is not visual approval.

## Not yet implemented or approved

- Exact Dirichlet kernel versus asymptotic sinc pilot.
- DPSS eigenvectors/eigenvalues and multitaper pilot.
- Z-plane ROC / poles / zeros / BIBO pilot.
- A publication-specific 3D scientific application pilot.
- Separate visual identities for the remaining planes.
- Complete primary-source traceability: exact equation, page/figure/table, convention, assumptions, units, available/missing data and parameter derivations for each figure.
- Publication-specific algorithms and R2 reproductions that require raw datasets or external benchmarks.
- Independent narration, audio synchronization, per-scene exports, six act exports and final 49-minute assembly.

A passing unit test proves only the conditions actually tested. A successful render is not visual approval, and a visual prototype is not a paper reproduction.
