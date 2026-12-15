# Scene 06 — native Manim QFT master

PELICULA-06 · 17:06–20:31 · exactly 205.000 s / 12,300 frames · 1920×1080 at 60 FPS.

The native scene `Scene06QFTStokesBearings(ThreeDScene)` is in `production/manim/v5/scene_06_qft_stokes_bearings.py`. Vectorised Concordia, right-sided j-axis QFT, QPSD/Stokes, LDA and sinc concentration routines are separated into `src/dft_studio/experiments/scene_06_qft_stokes_bearings.py`.

The five shot allocations are 34, 38, 38, 44 and 51 seconds. Published Egole Rikam et al. values remain distinct from synthetic S1 outputs. NFFT=512 at 4 kHz has 7.8125 Hz spacing and cannot resolve a 1 Hz band around 54 Hz; the scene makes this explicit.

This is the V5/41m36 QFT Scene 6 between SC05 (MSE) and SC07 (Slepian). The repository's different V4.4 DFT/FFT/STFT/DPSS SC06 is not modified.

The push workflow installs the locked ManimCE cinema extra, runs tests, renders with Manim Cairo, validates codec / dimensions / fps / frames / duration and fully decodes the MP4 before uploading the artifact.
