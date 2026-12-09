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

Initial critical-scene implementations are in `production/manim/scenes/v4_4_critical_scenes.py`: `M11HeatEquation` (M1.1), `M12RealAndComplexFourier` (M1.2), `M13DirichletAndGibbs` (M1.3), `M14GibbsL2LInf` (M1.4), `M21HilbertL1L2` (M2.1), `M22OrthogonalProjection` (M2.2), `M23BesselParseval` (M2.3), `M24ComplexFasorChain` (M2.4) and `M25BilateralEllipses` (M2.5), `M43SEMGEMStoryboard` (M4.3), `M52SamplingAliasing` (M5.2), `M53QuantizationSqnrDtft` (M5.3), `M61DftConjugateSymmetry` (M6.1), `M62UnitaryFourierMatrix` (M6.2), `M63CooleyTukeyButterfly` (M6.3), `M64SpectralLeakageWindows` (M6.4), `M66DPSSMultitaper` (M6.6), `M82RocBiboCrossing` (M8.2), `M83BodeFirIirStateSpace` (M8.3) and `M84MovingAverageCascade` (M8.4). M4.3 is explicitly an S1 qualitative storyboard, not a numerical reproduction; exact complex poles and residues are still required for R2. DPSS tapers and eigenvalues are computed from the prolate concentration matrix rather than manually illustrated. See `docs/production/DFT_STUDIO_V4_4_CRITICAL_MANIM_SCENES.md` and the `v4-4-critical-scenes` GitHub Actions render gate.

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

Manim is optional:

    uv sync --extra dev --extra cinema

## Intellectual property

This repository follows a mixed IP strategy. No blanket open-source license is granted. See \`IP_POLICY.md\`.
