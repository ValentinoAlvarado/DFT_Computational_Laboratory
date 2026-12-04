# DFT-STUDIO — Visual Storyboard Pilot 01

**Prototype:** Fourier epicycles and truncation error  
**Scene:** `FourierEpicyclesPilot`  
**Evidence:** S1 — deterministic synthetic geometry; no experimental measurements  
**Purpose:** validate the visual language, independent-scene architecture and inspection workflow before expanding the 48-clip feature.

## Mathematical object

A complex-valued periodic contour is represented by

\[
c_k=\frac{1}{T}\int_0^T z(t)e^{-jk\omega_0t}\,dt,
\qquad \omega_0=\frac{2\pi}{T},
\]

and reconstructed by

\[
z_K(t)=\sum_{k=-K}^{K}c_ke^{jk\omega_0t}.
\]

The truncation error is shown as a relative (L^2) measure:

\[
\varepsilon_K=
\frac{\|z-z_K\|_{L^2(0,T)}}{\|z\|_{L^2(0,T)}}.
\]

The pilot uses a deliberately finite synthetic Fourier polynomial with harmonics (k=1,-2,4,6). Consequently, the discrete periodic quadrature recovers its coefficients to numerical precision at the chosen sample count. This is a software/visualization test, not a claim about convergence for arbitrary curves.

## Shot sequence

| Beat | Approx. time | Visual direction | Mathematical meaning |
|---|---:|---|---|
| 01 | 0–3 s | Title resolves over a tilted complex plane; camera begins a slow orbit | Introduce the complex plane as the geometric stage |
| 02 | 3–6 s | Coefficient integral enters independently of the geometry | Every rotating vector has a mathematically defined coefficient |
| 03 | 6–9 s | The reference contour appears as a dim continuous path | Establish the target periodic curve |
| 04 | 9–17 s | Two epicycles rotate at signed frequencies (1) and (-2); their endpoint traces the (K=2) approximation | Complex addition is visualized as a moving vector chain |
| 05 | 17–20 s | Relative truncation error is displayed; omitted harmonics remain absent | The difference is not hidden: discarded coefficients produce residual error |
| 06 | 20–23 s | Harmonics (4) and (6) grow continuously from zero amplitude | The approximation morphs into the fuller Fourier reconstruction |
| 07 | 23–31 s | Four rotating vectors trace the full contour while the camera continues its restrained orbit | The endpoint is the sum of all active complex harmonics |
| 08 | 31–33 s | Error approaches numerical zero for this finite synthetic example | Close the proof and state the evidence boundary |

## Animation and composition rules

- 16:9 composition; all fixed-frame title, equations and status labels are checked against a conservative safe frame.
- The mathematical object remains in the scene plane while the 3D camera motion is restrained. Typography is fixed to the camera to prevent perspective distortion.
- The curve is drawn by the moving endpoint, not revealed as a static chart.
- Each coefficient contributes a rotating vector and a corresponding radius circle.
- Negative harmonics rotate in the opposite direction; they are not relabelled as positive frequencies.
- The truncated and fuller reconstructions share the same geometric origin and coefficient set.
- The display reports computed numerical error values; no fabricated experimental measurements are introduced.

## Acceptance gate

A successful Manim process is not visual acceptance. The pilot must be rendered at low quality and inspected through its MP4, extracted frames and contact sheet.

Reject the prototype if any of the following occurs:

1. Equation, title, status or explanatory text touches or exceeds the safe frame.
2. The camera orbit makes the complex plane or vectors unreadable.
3. Epicycle circles, arrows, endpoint and trace visibly detach from one another.
4. The (K=2) trace does not differ from the reference contour in a manner consistent with the omitted harmonics.
5. The higher harmonics appear discontinuously or the endpoint jumps during the morph.
6. The displayed truncation error disagrees with the numerical residual.
7. The final contour is not closed to within numerical and rendering tolerance.

## Next visual families after acceptance

1. Root-of-unity phasor cancellation and DFT orthogonality.
2. DFT sampling of the continuous DTFT, with moving sample markers.
3. Unitarity and Parseval through projection geometry and norm conservation.
4. Convolution as a sliding integral/sum with synchronized input and output signals.
5. Spectral leakage as a moving off-bin tone and changing window envelope.
6. FFT radix-2 butterfly network built recursively.
7. DPSS eigenvectors and time-frequency concentration.
8. Z-plane poles, zeros and explicitly shaded regions of convergence.

Each family must have its own scene choreography. Shared components are permitted; a universal slide layout is not.
