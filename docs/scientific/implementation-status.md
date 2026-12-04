# Implementation status

## Implemented in this increment

- Finite DFT and inverse DFT with backward, orthonormal and forward normalization.
- DFT matrix and frequency-bin construction.
- Windowed periodogram and Welch PSD with explicit density/spectrum scaling.
- Numerical finite-support Z-transform evaluation.
- Causal LTI difference-equation filtering and rational response on the unit circle.
- Generic moving-average FIR coefficients, cascade response and nontrivial zeros.
- S1 synthetic experiments for off-bin spectral leakage and a moving-average cascade.
- Four draft Manim scenes.

## Not implemented

- Symbolic inverse Z-transform, ROC inference and residue/partial-fraction solver.
- General Butterworth, Chebyshev or elliptic IIR design.
- Publication-specific naval THD / S-TPAS / L-TPAS reproduction.
- Tokamak MSE multi-peak fitter.
- Quaternion Fourier implementation and bearing classifier.
- SSVEP neural network or benchmark reproduction.
- RASM optical propagation solver or one-bit stochastic PSD algorithm.
- Final film render and visual review.

A passing unit test establishes software behaviour for the tested conditions; it does not establish reproduction of a paper or validation against physical measurements.
