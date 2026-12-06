# Production report — DFT-STUDIO V5 / Act I, Shot 1.4

## Result

The visual workprint is complete: 30.000 s, 720 frames, 1920×1080 at 24 fps, H.264 video and AAC stereo audio at 48 kHz. The MP4 passed a full FFmpeg decode.

## Scientific model

The square-wave Fourier partial sum retains only odd harmonics up to cutoff (N):

\[
S_N(\theta)=\frac{4}{\pi}\sum_{\substack{1\le n\le N\\n\text{ odd}}}\frac{\sin(n\theta)}{n}.
\]

The finite first positive crest is evaluated at \(\theta_{\max}=\pi/(M+1)\), where \(M\) is the largest odd harmonic not exceeding the cutoff. The chosen cutoffs are \(N=5,15,50,200\). Their overshoots, measured relative to the full jump, are approximately 9.41785%, 9.01421%, 8.95566%, and 8.94940% respectively.

The script's asymptotic relation is

\[
\lim_{N\to\infty}S_N\!\left(\frac{\pi}{N}\right)
=\frac{2}{\pi}\int_0^{\pi}\frac{\sin u}{u}\,du
=1.178979744472\ldots
\]

The universal excess above the plateau is \(0.178979744472\ldots\) of one-side amplitude, i.e. **8.948987223608% of the complete jump**. The distinction is preserved: finite-cutoff values are not claimed to equal the asymptotic constant.

## Visual treatment

A perspective-projected scalar surface visualizes the partial sums across angle and harmonic cutoff. Height and a fixed diverging palette encode signed real amplitude (blue below zero, neutral at zero, amber above zero); no phase color scale is used. Four finite-order crests are highlighted. The angular domain then deforms continuously to the scaled coordinate \(u=(M+1)\theta\), aligning the first crests and exposing the universal profile. Formula panels use STIX/TeX in a reserved black gutter and transition through black to avoid formula-on-formula overlap.

## Audio

The recurring procedural sonic identity continues on absolute film time 93 s: 41 Hz carrier, 3.2 Hz sinusoidal FM depth at 1/18 Hz, plus second and third harmonic partials. The rendered WAV has a measured dominant peak of 38.0 Hz within 20–500 Hz (the FM sidebands are part of the signature), RMS 0.28813 and peak 0.52002. It is not recorded narration.

## Verification

- 53 focused Python tests passed (Python 3.13.5 / pytest 9.0.2).
- Python bytecode compilation passed for the cinema and mathematics packages and shot scripts.
- MP4: 1920×1080, 24 fps, 720 frames, 30.000 s.
- Audio: AAC, 48 kHz, stereo, 30.000 s.
- Full FFmpeg decode: PASS.
- Contact sheet reviewed across the complete shot, including the final rescaled field.

## Production boundary

This is a completed visual workprint, not the full documentary master. Recorded narration, film-wide mix/master, 60 fps master conform, timeline reconciliation and remaining shots are pending.
