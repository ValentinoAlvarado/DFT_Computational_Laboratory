# DFT-STUDIO

Scientific Computing · Engineering · Scientific Cinema

## Canonical production — V4.4

**Work:** *EL ESPECTRO Y EL PLANO COMPLEJO*  
**Master:** V4.4 · six acts · 12 scenes · 52 shots  
**Target runtime:** 51:36 at 140 words/minute (45:36 narration + 4:00 active demonstrations + 2:00 transitions)  
**Narration:** 6,384 dense words; alternatives: 55:06 at 130 wpm and 48:34 at 150 wpm  
**Master format:** 1920×1080 · 60 FPS · H.264 / yuv420p  
**Screen language:** mathematical objects, equations, symbols, units, brief labels and figure references only. Narration is a separate audio track.

The V4.4 source-of-truth manifest is `production/manifests/scene_manifest_v4_4.json`. Validate it with:

    uv run python -m dft_studio.production.v4_4_manifest
    uv run pytest

The previous `production/manifests/scene_manifest.json` remains the V3 baseline (49:00, 10 scenes, 41 planes) for provenance; it is not the V4.4 timeline.

Render the cinematic low-resolution prototype and dense inspection frames:

    uv sync --extra dev --extra cinema
    uv run python production/manim/preview_prototypes.py --prototype fourier-epicycles --quality m


Validate the engineering art direction before rebuilding the full Fourier pilot:

    uv run python production/manim/render_art_direction_proof.py --quality h --fps 60

This renders four independent 1080p60 camera passes on the same 12-second timeline,
then composes the synchronized four-view master with FFmpeg. Review the individual
camera passes and the four-camera contact sheet before authorizing further production.

A successful render is not visual approval. Review the entire MP4 and its dense contact sheet for continuous motion, trail dissipation, camera stability, composition and final-frame integrity before increasing render quality or implementing additional scenes.

## Numerical foundation

- DFT / inverse DFT with explicit normalization conventions.
- DFT matrix and frequency-bin construction.
- Periodogram and Welch PSD with density or spectrum scaling.
- Finite-support numerical evaluation of the bilateral Z-transform.
- Causal LTI difference-equation filtering and rational frequency response.
- Moving-average FIR coefficients, cascade response and unit-circle zeros.
- Synthetic demonstrations of spectral leakage, moving-average notches and complex Fourier epicycles.
- Tests for signed Fourier coefficients, truncation error and the finite-model Parseval identity.

Zero-padding densifies the sampled frequency grid; it does not extend observation time or create physical resolving power. Synthetic geometry and signals are labelled S1, not measurements or paper reproductions.

## V4.4 Manim prototypes

The current production module is `production/manim/scenes/v4_4_critical_scenes.py`. It contains one initial Manim class for each V4.4 shot:

- **Act I — Fourier foundations:** `M11HeatEquation`, `M12RealAndComplexFourier`, `M13DirichletAndGibbs`, `M14GibbsL2LInf`.
- **Act II — Hilbert and analytic Fourier:** `M21HilbertL1L2`, `M22OrthogonalProjection`, `M23BesselParseval`, `M24ComplexFasorChain`, `M25BilateralEllipses`, `M31ContinuousFourierLimit`, `M32PlancherelAndDistributions`, `M33FourierOperationalProperties`, `M34LtiComplexEigenfunction`, `M41LaurentHolomorphy`, `M42JordanLemmaContours`.
- **Act III — sampling, DFT and windows:** `M51DiracCombSpectralReplication`, `M52SamplingAliasing`, `M53QuantizationSqnrDtft`, `M61DftConjugateSymmetry`, `M62UnitaryFourierMatrix`, `M63CooleyTukeyButterfly`, `M64SpectralLeakageWindows`, `M65OverlapAddStft`, `M66DPSSMultitaper`.
- **Act IV — geometry and Z transform:** `M71NautilusMaskBoundary`, `M72NautilusCentroidsArcLength`, `M73NautilusFrenetCurvature`, `M74NautilusBilateralFourierReconstruction`, `M81SPlaneToZPlane`, `M82RocBiboCrossing`, `M83BodeFirIirStateSpace`, `M84MovingAverageCascade`.
- **Act V — applications:** `M91NavalMicrogridAdaptiveSpectrum`, `M92MseSincLeakageCorrection`, `M93QuaternionStokesBearingDiagnosis`, `M94FbgGeneratorSubbandMonitoring`, `M95PmsmChirpIdentification`, `M96WindSpectrumAndRfWakeFields`, `M101BciEegSchrodingerWavelets`, `M102OneBitDitherCrossings`, `M103RoadIfftAndMrSuspension`, `M104ComplexKSpaceBayesianReconstruction`, `M105MimoSarTerahertzImaging`, `M106CoherentDiffractionRasmOam`, `M111NlseTdseFractionalDiffusion`, `M112DrudeAndVonNeumann`, `M113ResiduesWaterWavesAndStructures`, `M114DirectedGraphFourierPhase`.
- **Act VI — limits and synthesis:** `M121GaborHeisenberg2DConcentration`, `M122ScientificTransparencyInventory`, `M123UnifiedRepresentationOrbit`.

The V4.4 shot manifest records **52/52 prototypes implemented**, but still records **0 rendered and 0 visually approved**. The dedicated Actions workflow renders all 52 at low quality and uploads MP4/contact-sheet artifacts. A successful render does not constitute scientific or visual approval.

Scientific boundaries are encoded in the manifest and implementation-status document: source-reported values are kept distinct from synthetic demonstration parameters; the Nautilus contour calculations use the repository's simplified SVG, not a claim to reproduce the original mask; M4.3 remains qualitative S1 because the pole/residue table required for numerical reproduction is absent.

See `docs/production/DFT_STUDIO_V4_4_CRITICAL_MANIM_SCENES.md` and `docs/scientific/implementation-status.md`.

## Legacy material

The former `film_data.json` (48 clips / 30 minutes), eight chapter wrappers and `film_support.py` are retained for provenance. They use a generic composition and are **not** approved V4.4 scenes. Do not render or present them as the V4.4 production.

## Scientific evidence

See:
- \`docs/scientific/research-case-register.md\`
- \`docs/scientific/mathematical-conventions.md\`
- \`docs/scientific/visual-production-audit.md\`
- \`docs/scientific/implementation-status.md\`
- \`production/manifests/figure_traceability.json\`

The evidence classes [A]/[B]/[C] are separate from reproduction classes S1/R2. No R1 reproduction is claimed. Figure-level source locations, units, conventions, raw-data availability and reproduction status remain open until checked against each primary source.

## Environment

Python 3.13 is the project target; use the existing project environment.

    uv sync --extra dev
    uv run pytest
    uv run dft-studio --version

The layout-validation tests also require the optional visual-engineering toolchain:

    uv pip install -r requirements/visual-engineering.txt
    uv run pytest

Manim is optional:

    uv sync --extra dev --extra cinema

## Intellectual property

This repository follows a mixed IP strategy. No blanket open-source license is granted. See \`IP_POLICY.md\`.
