# Phasor and dynamical-system visual grammar

## Runtime invariant

The V4.4 master remains at its existing 3,096-second / 51:36 target. No shot,
demonstration, or transition is appended by this extension. The Lissajous,
temporal-projection, and real-axis projection piston sequence replaces the content of the
existing 48-second D05 interlude. The canonical EDL and per-shot allocations
remain untouched.

## Shared parameter

A normalized phase \(\tau\in[0,1]\) drives the closed contour, Fourier vectors,
time-domain playhead, and slider-crank. For integer frequencies,

\[
z(\tau)=A_x\cos(2\pi p\tau+\phi_x)
+jA_y\sin(2\pi q\tau+\phi_y)
\]

is a closed Lissajous curve. Its four sparse complex Fourier components produce
the head-to-tail vector chain exactly. The real and imaginary projections are
drawn against the same \(\tau\), not as independently timed curves.

The piston is the slider at the orthogonal projection of the moving epicycle
endpoint onto the real axis, not a mechanical linkage:

\[
z(\tau)=\sum_k c_ke^{i2\pi k\tau},\qquad
x_p(\tau)=\Re\{z(\tau)\},\qquad
\Pi_{\mathbb R}z=x_p+j0.
\]

A faint perpendicular guide joins the complex point to its projection. The
slider, endpoint, guide and time trace share the same phase parameter.

## Dense vector policy

The vector-only Manim renderer groups all segments into at most three
sign-coded vector paths plus one resultant path. It deliberately omits
per-harmonic Arrow, Circle, Dot, and label objects. When a chain exceeds
the display budget, consecutive components are replaced by block-resultant
vectors. This preserves the exact total while reducing the visual object count.

The DFT block helper applies the same rule to the summands
\(x[n]e^{-j2\pi kn/N}\). Each block is an exact partial DFT sum; the blocks
still add to \(X[k]\). The discrete modal helper returns \(r_kp_k^n\), connecting
the Z-plane pole/residue model to the time-domain response.

## Differential equations

The damped-oscillator solver evaluates underdamped, critically damped, and
overdamped solutions of

\[
\ddot x+2\zeta\omega_n\dot x+\omega_n^2x=0.
\]

The M3.4 shot links a real projection of a complex exponential to one
underdamped oscillator, with the same phase driver used by its moving phasors.

## Integration points

- M2.4: vector-only moving Fourier chain, with no orbit circles or per-vector dots.
- M3.4: damped-oscillator solution and synchronized input/output phasors.
- M6.1: exact block-resultant representation of a DFT bin.
- M8.2: minimal radial vector to the moving Z-plane pole.
- D05: Lissajous contour, harmonic reconstruction, time projections, and
  real-axis projection piston in the pre-existing 48-second allocation.

This is a visual encoding layer, not a change to the mathematics, source
attribution, narration, EDL, or final-film duration.
