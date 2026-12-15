# Scene 01 — Unitary DFT, roots of unity and finite Parseval identity

**Allocation:** 00:00–03:16 (196 s), six shots, 1920×1080 at 60 fps for the final master.

The scene is a deterministic mathematical experiment, not a measurement dataset. It demonstrates the finite-dimensional DFT on \(\mathbb C^N\), the distinction between the unnormalised Fourier matrix and its unitary normalization, and the exact finite-dimensional Parseval identity.

## Mathematical convention

\[
W_N=e^{-i2\pi/N},\qquad
(F_N)_{k,n}=W_N^{kn},\qquad
U_N=\frac{1}{\sqrt N}F_N.
\]

Then

\[
F_N^H F_N=NI_N,\qquad U_N^H U_N=I_N,
\]

\[
\|F_Nx\|_2^2=N\|x\|_2^2,\qquad
\|U_Nx\|_2^2=\|x\|_2^2,\qquad
x=U_N^H(U_Nx).
\]

The matrix \(F_N\) is not unitary; \(U_N\) is. The Gram-matrix visualization must scale the diagonal from \(N\) to \(1\) by dividing \(F_N^HF_N\) by \(N\), not by \(1/\sqrt N\).

## Deterministic signal

For \(n=0,\ldots,N-1\),

\[
x[n]=1.2e^{i2\pi n/8}
+0.7e^{-i2\pi 2n/8}
+0.35e^{i(0.4n+0.8)}.
\]

Use the same signal formula for \(N=8\) and \(N=64\). Report computed floating-point errors; do not hard-code example digits.

## Shot allocation

| Shot | Time | Duration | Required visual proof |
|---|---:|---:|---|
| E1.1 | 00:00–00:24 | 24 s | \(N\) roots on the unit circle and complex sample magnitudes/phases |
| E1.2 | 00:24–00:58 | 34 s | Phase-coded \(8\times8\) Fourier matrix and row-wise correlations |
| E1.3 | 00:58–01:38 | 40 s | Off-diagonal root sum closes to zero; diagonal sum reaches \(N\) |
| E1.4 | 01:38–02:10 | 32 s | 3D Gram matrix with diagonal \(N\), then normalized identity |
| E1.5 | 02:10–02:50 | 40 s | Partial IDFT reconstruction and energy ratios for \(N=8,64\) |
| E1.6 | 02:50–03:16 | 26 s | Bin-centred tone moves to half-bin offset; spectrum spreads in dB |

The total is exactly 196 seconds. The opening and closing states connect the roots-of-unity experiment to the next scene on finite-window truncation and spectral leakage.

## Implementation and acceptance

- Numerical calculations live in src/dft_studio/experiments/unitary_dft.py; the Manim scene consumes these functions and does not duplicate the DFT model.
- The Manim class is Scene01UnitaryDFTParseval in production/manim/v5/scene_01_unitary_dft_parseval.py.
- Unit tests verify unitarity, Parseval scaling, agreement with NumPy, reconstruction, coherent/off-bin behaviour, and the 196 s allocation.
- The preview workflow renders at low resolution and 15 fps, verifies duration with ffprobe, and publishes a contact sheet. This is a technical preview, not visual approval of the 1080p60 master.
- Narration is a separate track. On-screen text is limited to equations, indices, units, short labels, and calculated diagnostics.
