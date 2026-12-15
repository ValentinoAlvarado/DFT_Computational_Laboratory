# Scene 01 — Unitary DFT, roots of unity and finite Parseval identity

**Allocation:** 00:00–03:16 (196 s), six shots, final master 1920×1080 at 60 fps.

The scene is a deterministic mathematical experiment, not a measurement dataset. It demonstrates the finite-dimensional DFT on \(\mathbb C^N\), the distinction between the unnormalised Fourier matrix and its unitary normalization, and the finite-dimensional Parseval identity.

## Mathematical convention

\[
W_N=e^{-i2\pi/N},\qquad
(F_N)_{k,n}=W_N^{kn},\qquad
U_N=\frac{1}{\sqrt N}F_N.
\]

\[
F_N^HF_N=NI_N,\qquad U_N^HU_N=I_N,
\]

\[
\|F_Nx\|_2^2=N\|x\|_2^2,\qquad
\|U_Nx\|_2^2=\|x\|_2^2,\qquad
x=U_N^H(U_Nx).
\]

The unnormalised matrix \(F_N\) is not unitary; \(U_N\) is. The Gram field changes from \(NI_N\) to \(I_N\) by dividing \(F_N^HF_N\) by \(N\), not by \(1/\sqrt N\).

## Deterministic signal

For \(n=0,\ldots,N-1\),

\[
x[n]=1.2e^{i2\pi n/8}
+0.7e^{-i2\pi 2n/8}
+0.35e^{i(0.4n+0.8)}.
\]

Use the same signal formula for \(N=8\) and \(N=64\). This is a deterministic synthetic test vector, not measured physical data. Report floating-point residuals from the calculation; never hard-code illustrative error digits.

## Shot allocation

| Shot | Time | Duration | Required visual proof |
|---|---:|---:|---|
| E1.1 | 00:00–00:24 | 24 s | Eight roots on the unit circle and complex sample magnitudes/phases |
| E1.2 | 00:24–00:58 | 34 s | Phase-coded \(8\times8\) Fourier matrix and row-by-row spectral coefficients |
| E1.3 | 00:58–01:38 | 40 s | Full Gram matrix \(F_8^HF_8\), an off-diagonal polygon closing at zero and a diagonal sum reaching eight |
| E1.4 | 01:38–02:10 | 32 s | 3D Gram surface with diagonal eight and zero off-diagonal elements, then normalized identity |
| E1.5 | 02:10–02:50 | 40 s | Parseval ratios at \(N=8,64\), plus progressive reconstruction of both real and imaginary components |
| E1.6 | 02:50–03:16 | 26 s | A coherent \(N=32\) bin moves to a half-bin offset, revealing the Dirichlet leakage pattern in dB |

The sum is exactly 196 seconds. Scene 1 closes on the spectrum of a non-bin-centred complex tone; Scene 2 opens by explaining the finite observation window that produces this leakage.

## Detailed visual contract

### E1.1 — Discrete vector and root-of-unity clock

Show \(W_8^k\) at the eight vertices of the unit circle, with the complex samples \(x[n]\) beside it. Sample stems encode \(|x[n]|\) by height and \(\arg x[n]\) by cyclic colour. The cursor traverses the unit circle clockwise. Do not imply that a complex sample itself is real.

### E1.2 — Fourier/Vandermonde matrix as a phase detector

Use an \(8\times8\) phase-coded matrix. Each cell represents \(W_8^{kn}\); selected cells may include a miniature unit phasor. Sweep the row index \(k\), show its correlation formula and display the actual computed coefficient \(X[k]\) and its phase:

\[
X[k]=\sum_{n=0}^{7}x[n]W_8^{kn},\qquad \mathbf X=F_8\mathbf x.
\]

### E1.3 — Orthogonality as two simultaneous experiments

The left panel is the complete \(8\times8\) Gram matrix \(G_F=F_8^HF_8\): diagonal entries equal eight and off-diagonal entries equal zero. Highlight \(G_{1,2}\) and \(G_{2,2}\).

The right upper viewer accumulates eight collinear unit vectors for \(m=n=2\), reaching eight. The lower viewer concatenates the eight powers of \(W_8\) head-to-tail for \(m=1,n=2\), closing at the origin. Show the finite geometric sum:

\[
\sum_{k=0}^{7}r^k=\frac{1-r^8}{1-r}=0
\quad\text{when }r^8=1,\ r\ne1.
\]

Do not draw a polygon that merely appears closed: the final endpoint must equal the origin numerically.

### E1.4 — Unitary normalization in 3D

Use a full \(8\times8\) matrix of height values. Diagonal entries start at eight and off-diagonal entries at zero. Under the normalization \(U_8=F_8/\sqrt8\), the Gram matrix is divided by eight and becomes \(I_8\). Preserve the camera-facing equations as HUD. Do not crop the diagonal columns or hide the zero field.

### E1.5 — Parseval, inverse and component-wise reconstruction

Show the \(N=8\) and \(N=64\) experiments in separate correctly scaled panels, with the computed values \(R_F(N)=N\) and \(R_U(N)=1\) printed numerically. Separate scales are intentional: a single linear 0–64 axis would make the unitary bars visually disappear.

In the reconstruction panel show both \(\Re\{x[n]\}\) and \(\Im\{x[n]\}\). The faint curves are the original samples; the brighter curves are the partial inverse DFT. Increase \(K\) from one to eight and converge to the original sequence:

\[
\hat x_K[n]=\frac18\sum_{k=0}^{K-1}X[k]W_8^{-kn}.
\]

At \(K=8\), both real and imaginary components must coincide with the originals to numerical precision.

### E1.6 — Coherent-bin to half-bin leakage

Use \(N=32\) so the finite Dirichlet pattern has enough bins to be visible. Begin at \(\alpha=2\), where the complex exponential is coherent with DFT bin two. Move continuously to \(\alpha=2.5\). Plot

\[
20\log_{10}\left(\frac{|X_\alpha[k]|}{32}\right),\qquad
X_\alpha[k]=\sum_{n=0}^{31}e^{i2\pi(\alpha-k)n/32}.
\]

The on-bin case must concentrate energy in one coefficient, up to floating-point error. The half-bin case spreads energy across the 32 bins. Use a \(-36\) dB display floor and calculate every bar from the DFT rather than a drawn approximation.

## Numerical implementation

The numerical model lives in src/dft_studio/experiments/unitary_dft.py; Manim consumes its outputs without reimplementing the DFT. It supplies the Fourier matrices, complex samples and transformed vectors for \(N=8,64\); Frobenius unitarity error and relative reconstruction error; energy ratios \(R_F=\|F_Nx\|_2^2/\|x\|_2^2\) and \(R_U=\|U_Nx\|_2^2/\|x\|_2^2\); partial inverse-DFT reconstruction; and direct DFT coefficients for coherent and fractional-bin tones, including the \(N=32\) leakage experiment.

## Acceptance checks

1. **Matrix identities:** \(F_N^HF_N=NI_N\), \(U_N^HU_N=I_N\) for \(N=8,64\), within double-precision tolerance.
2. **Inner products:** \(\langle U_Nx,U_Ny\rangle=\langle x,y\rangle\) for complex test vectors.
3. **Parseval:** \(R_F=N\) and \(R_U=1\).
4. **Inverse:** both \(U_N^HU_Nx=x\) and \(F_N^{-1}=F_N^H/N\).
5. **Coherent tone:** the \(N=32,\alpha=2\) spectrum has one non-zero bin, to numerical precision.
6. **Half-bin tone:** the \(N=32,\alpha=2.5\) spectrum spreads across the bins with the expected finite Dirichlet shape.
7. **Timing:** six shot allocations sum to 196 seconds. The low-resolution preview is a technical check; the master remains 1920×1080 at 60 fps.
8. **Visual inspection:** check the complete Gram matrix, actual polygon closure, paired real/imaginary reconstruction and the on-bin to off-bin spectral transition. A successful render is not, by itself, visual approval.

## Transition to Scene 2

At 03:16, retain the \(N=32\) off-bin spectrum. The next scene introduces the finite rectangular observation window and derives why its transform produces the Dirichlet/sinc-shaped leakage envelope. Scene 2 must not treat zero-padding as new physical frequency resolution.
