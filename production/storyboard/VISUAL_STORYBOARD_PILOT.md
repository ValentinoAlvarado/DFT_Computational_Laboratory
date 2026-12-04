> **LEGACY / PROTOTIPO HISTÓRICO.** Este storyboard corresponde al piloto Fourier anterior y no define el montaje vigente.
> Para la producción actual consulta FOURIER_EPICYCLES_FILM_PILOT.md y production/manifests/scene_manifest.json.

# DFT-STUDIO — Visual Pilot: complex Fourier epicycles

**Prototype:** signed harmonics, progressive truncation and endpoint tracing  
**Figures:** \`[2.a]\`, \`[2.b]\`, \`[2.c]\`  
**Evidence:** S1 — deterministic synthetic complex Fourier polynomial  
**Status:** prototype, not the complete four-minute scene

## Mathematical object

\[
z(t)=\sum_{k\in\{0,1,-2,4,6,11,19,26,32\}}c_ke^{j2\pi kt},
\qquad 0\le t\le1.
\]

The coefficient set is synthetic and explicitly non-real. No conjugate symmetry is imposed. The normalized parameter makes the curve periodic with period one. The coefficient estimate uses 4096 equally spaced samples and harmonics from -32 through 32.

## Screen language

The frame contains only:
- a restrained atmospheric field with sparse parallax particles and curved depth filaments;
- the target contour and its progressively refined reconstruction;
- luminous rotating coefficient vectors and partial direction arcs;
- the moving endpoint, layered glow and a continuously dissipating trail;
- the defining Fourier equation;
- the compact figure reference;
- the truncation order \(K\) and computed \(\operatorname{RMSE}(K)\).

There are no slide titles, subtitles, paragraphs, slogans or explanatory panels. Scientific explanation belongs to the independent narration track.

## Choreography

1. \`[2.a]\`: show \(k=+1\) and \(k=-2\) as signed modes. Positive and negative angular velocities retain their respective directions.
2. \`[2.b]\`: concatenate the vectors head-to-tail; the endpoint traces the partial contour.
3. \`[2.c]\`: compare the reconstructions for \(K=1,3,9,32\), with the sampled RMSE and the Parseval prediction shown using the same coefficient normalization.
4. The full finite polynomial closes after one normalized period. This is an exact property of this finite synthetic series, not a universal finite-term reconstruction claim.
5. A restrained oblique camera reveal adds depth without flattening the complex plane; mathematical labels remain camera-fixed.
6. Harmonics fade into the chain continuously across the order transitions; the moving endpoint never snaps between shapes.

## Numerical contract

- \(c_k=N^{-1}\sum_{n=0}^{N-1}z[n]e^{-j2\pi kn/N}\), with \(N=4096\) samples.
- \(z_K[n]=\sum_{|k|\le K}c_ke^{j2\pi kn/N}\).
- \(\operatorname{RMSE}(K)=\sqrt{N^{-1}\sum_n|z[n]-z_K[n]|^2}\).
- Parseval prediction: \(\sqrt{\sum_{|k|>K}|c_k|^2}\), over the estimated coefficient set.
- The code compares direct sampled RMSE and Parseval within numerical tolerance.
- The curve is S1; no field data, article benchmark or R2 reproduction is claimed.

## Acceptance

Reject overlap, clipping, detached endpoints, incorrect signed rotation, abrupt harmonic pop-in, a hard-ended trail, an RMSE/Parseval mismatch, a non-closing trace, an edge-on camera, a blank final frame, or any explanatory prose appearing in the frame. A successful render is not visual approval; inspect the entire MP4 and critical frames.
