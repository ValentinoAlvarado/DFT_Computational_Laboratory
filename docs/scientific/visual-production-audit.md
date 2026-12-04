# DFT-STUDIO — Visual production audit

**Canonical target:** *EL ESPECTRO Y EL PLANO COMPLEJO*, 49:00, six acts, ten scenes and 41 timed planes.

## Current repository finding

The repository has two different production generations. The legacy 48-clip / 30-minute catalogue and eight chapter wrappers remain in the tree for provenance, but they delegate to the generic \`film_support.render_clip()\` layout. They are not the canonical 49-minute production and must not be used to render the new film.

The new source of truth is \`production/manifests/scene_manifest.json\`. It defines all six acts, ten scenes, 41 planes, figure IDs and their exact durations. \`src/dft_studio/validation/scene_manifest.py\` checks the IDs, membership, contiguous intervals and all timing sums against exactly 2940 seconds / 176400 frames at 60 FPS.

## Pilot status

The Fourier epicycle pilot is a separate Manim scene with:
- signed positive/negative harmonics;
- a deterministic complex-valued synthetic contour (S1);
- progressive reconstructions at \(K=1,3,9,32\);
- a moving endpoint and trace;
- computed sampled RMSE and a Parseval prediction from the same coefficients;
- an orthographic construction followed by a short 3D reveal;
- mathematical labels and figure IDs only.

It is a visual prototype for planes P04–P06, not a completed four-minute scene. The prior revision failed the quality gate because of a missing \`UR\` import and Ruff line-length findings. This revision removes prose titles/subtitles/conclusion cards and rewrites the composition around mathematical objects. The next workflow run must demonstrate lint, tests, the manifest validator, Manim rendering and uploaded inspection frames before any visual approval.

## Scientific caveats carried forward

- The synthetic Fourier polynomial is finite and closes by construction. Its residual does not establish a universal Fourier convergence claim.
- The source coefficients are complex and do not have conjugate symmetry. Do not use a real-signal symmetry argument for this example.
- A value of RMSE is derived from the numerical samples. Its Parseval counterpart is valid for the same finite coefficient model and normalization.
- The DPSS multitaper variance reduction is not labelled as an exact \(1/K\) law.
- \(z=e^{sT_s}\) is periodic in \(\operatorname{Im}s\), hence not globally injective. Do not call it a global one-to-one conformal coordinate change.
- The zero of the MAF at \(z=1\) is cancelled; \(H_{\mathrm{MAF}}(1)=1\).
- Von Neumann stability is spatial Fourier-mode analysis, not a Z-transform application.
- [A]/[B]/[C] classifications are kept distinct from S1/R2. The figure register records storyboard classifications but leaves primary-source verification and reproduction status pending.

## Not approved / not implemented

- No preview from the current revision has yet been inspected.
- No FFT butterfly, exact Dirichlet-versus-sinc, DPSS/multitaper, Z-plane/ROC or scientific 3D application pilot is approved.
- The 41-plane traceability register is structurally initialized, not yet complete at equation/page/units/raw-data level.
- The generic \`film_support.py\` renderer is not accepted as the final visual direction.
- The 49-minute film, six acts, ten scenes, individual planes, narration synchronization and final exports do not yet exist.

## Next acceptance gate

1. Python quality and unit tests pass.
2. 49-minute manifest validates exactly.
3. Fourier pilot renders independently.
4. Extracted frames/contact sheet are reviewed for clipping, overlap, scale and trajectory continuity.
5. The full preview MP4 is watched before the pilot is marked approved.


## Cinematic revision of the Fourier pilot

The previous preview is rejected as a visual reference. It relied on graph paper, small static composition, thin mechanical-looking circles, a severe camera rotation and a full-scene FadeOut. The revised direction removes the Cartesian grid, uses sparse moving particles and curved depth filaments, increases the scale of the complex contour, layers vector light, introduces harmonic activation continuously, and uses a two-layer endpoint trail with finite dissipation time. The camera orbit is deliberately small. The final contour remains visible after the trail fades; the film must not end on a blank image.

The preview generator now extracts one frame every 0.5 seconds and makes a denser 4×4 contact sheet. It also removes stale frame PNGs before rendering so inspection cannot accidentally include frames from an earlier version.

This revision still requires review of the complete MP4. It is not visual approval until the whole animation and dense contact sheet have been inspected.


## Final review-render settings

The review master is now rendered at 1280×720 / 30 FPS. Frame extraction uses FFmpeg \`fps=2\`, i.e. one frame every 0.5 s, not one frame every two seconds. The contact sheet is a 7×9 grid. The composition was enlarged and the target contour's cyan stroke/glow were strengthened after inspection showed the object was too small and too dim against the atmospheric field.
