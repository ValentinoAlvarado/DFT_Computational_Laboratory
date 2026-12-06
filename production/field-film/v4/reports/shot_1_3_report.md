# Production report — DFT-STUDIO V5 / Act I, Shot 1.3

## Result

The visual workprint is complete: 28.000 s, 672 frames, 1920×1080 at 24 fps, H.264 video and AAC stereo audio at 48 kHz. The video passed a full FFmpeg decode.

## Mathematical scope

The demonstrated periodic square wave is integrable and has bounded variation over one period (total variation 4 for unit amplitude). Its Fourier partial sum is

\[
S_N(\theta)=\frac{4}{\pi}\sum_{\substack{1\le n\le N\\n\text{ odd}}}\frac{\sin(n\theta)}{n}.
\]

At the continuity point \(\theta=\pi/2\), the partial sums converge to \(f(\pi/2)=1\). At the jump \(\theta_0=0\), the one-sided limits are -1 and +1, and every odd partial sum is exactly zero at the jump; this is the arithmetic midpoint prescribed by Dirichlet's theorem. The overshoot height and its universal ratio are deliberately reserved for Shot 1.4 (Gibbs).

## Visual treatment

A 3D scalar surface \(S_N(\theta,N)\) grows as harmonic order increases. Height and a diverging signed-amplitude palette encode the real partial sum. The jump track and a continuity-point track are highlighted independently. The camera performs a continuous approach to the jump midpoint, then pulls back so the entire field remains inside the active viewport at the final frame. STIX/TeX equations stay in a separate left gutter over pure black.

## Audio

The recurring low-frequency signature continues from the prior shots: 41 Hz fundamental with sinusoidal FM depth 3.2 Hz at a modulation rate of 1/18 Hz, plus second and third harmonic partials. The track is rendered on the absolute film timeline starting at 65 s. Its measured dominant spectral peak over 20–500 Hz is approximately 44.04 Hz; RMS is 0.2881 and peak amplitude 0.5202. This is procedural score, not recorded narration.

## Verification

- 43 focused Python tests passed (Python 3.13.5 / pytest 9.0.2).
- Package bytecode compilation passed.
- MP4 probe: 1920×1080, 24 fps, 672 video frames, 28.000 s; AAC stereo, 48 kHz.
- Full FFmpeg decode: PASS.
- Contact sheet reviewed for start, development, convergence and final macro.

## Production boundary

This is a completed visual workprint, not the completed film. Recorded narration, film-wide master mix, master frame-rate conform and remaining shots are pending.
