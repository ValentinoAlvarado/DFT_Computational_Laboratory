# DFT-STUDIO — Visual production audit and acceptance gates

**Audit target:** `main` at the 2026-12-04 production consolidation  
**Scope:** repository-visible code, catalogue, storyboard, workflows and tracked outputs  
**Not inspected:** the user's local working tree, local render cache or untracked media files

## Executive finding

The current production data contains 48 clip records arranged in eight chapters, but the 48 records do not correspond to 48 individually art-directed scenes.

All eight chapter modules delegate to `film_support.render_clip()`. That shared function applies one fixed composition: title, subtitle, generic visual, equation, three explanatory panels and a conclusion. The visual selector has ten generic kinds: waveform, spectrum, comparison, unit circle, matrix, flow, heatmap, surface, pole-zero plane and network.

There are four separate draft Manim scenes under `production/manim/scenes/`. The catalogue wrappers and the four drafts should not be conflated: the feature renderer uses the chapter wrappers, not those four independent drafts.

The README explicitly states that the scenes had not been rendered or visually validated. No preview, chapter or final MP4 is tracked in the inspected repository tree. Therefore, the existing repository does not establish that a 30-minute film has been visually approved.

## Findings

| ID | Finding | Impact | Required correction |
|---|---|---|---|
| VP-01 | 48 scene classes share one generic renderer | Repetitive visual grammar | Replace generic delegation progressively with scene-specific choreography |
| VP-02 | `film_support.py` owns geometry, layouts, text and scene timing | High coupling and poor test isolation | Move reusable responsibilities into small visual modules |
| VP-03 | No preview/inspection-frame pipeline existed | Compile success could be mistaken for visual success | Render prototypes at low quality and inspect sampled frames |
| VP-04 | No frame-containment audit existed | Text and objects can leave the composition | Add safe-frame checks to scene composition |
| VP-05 | 3D camera use was limited and inconsistent | 3D objects and text can be distorted | Keep typography camera-fixed and control camera motion per scene |
| VP-06 | Research evidence is embedded in free-text descriptions | Difficult to audit or filter evidence programmatically | Separate evidence level, document class, source IDs and implementation status |
| VP-07 | The render workflow listened for pushes to `bootstrap/foundation` | Pushes to the canonical `main` branch did not trigger the workflow | Trigger validation and prototype preview on `main`; gate the full render manually |

## Scientific case coverage

The 48-record catalogue already contains the principal application topics requested for the film: naval microgrid power quality and THD; ST-FFT/Hankel estimation; Tokamak MSE; quaternion spectral motor/bearing diagnosis; EEG-SSVEP; one-bit PSD; FBG sensors; drive identification; road spectra and suspensions; 3D MIMO-SAR; diffraction tomography; CDI; GRAPPA; RASM; optical diffraction; NLSE; position-dependent-mass Schrödinger models; Maxwell; von Neumann stability; and graph Fourier methods.

This is catalogue coverage, not proof of an implemented algorithm or a dedicated animation. The research register itself distinguishes deferred reimplementations from currently implemented numerical primitives. The application scenes must retain those limits.

## Evidence and document taxonomy

The catalogue contains S1/R2 wording in evidence descriptions, but the field is free text rather than a validated enumeration. R1 must not be inferred. The inspected register does not provide a structured `[A]/[B]/[C]` document-class field or enough explicit classification rules to assign those categories safely.

Treat these as independent dimensions:

- **Evidence level:** S1 / R2 / R1, only when the source register supports the assignment.
- **Document class:** [A] / [B] / [C], assigned from the authoritative corpus classification, not guessed from a clip title.
- **Implementation status:** not implemented / synthetic demonstration / reimplementation / independently validated.

Until the definitions and source-to-class mapping are imported from the corpus, retain the existing source text and mark document class as pending. Do not fabricate classifications.

## Modular target

The first increment creates independent numerical and visual responsibilities:

- `src/dft_studio/visualization/fourier_curves.py`: numerical coefficient estimation, reconstruction and truncation error.
- `production/manim/dft_visuals/geometry/complex_plane.py`: complex-to-scene coordinate mapping.
- `production/manim/dft_visuals/fourier/epicycles.py`: rotating-vector chains and radius circles.
- `production/manim/dft_visuals/composition/safe_frame.py`: frame containment checks and safe fitting.
- `production/manim/scenes/fourier_epicycles_pilot.py`: independent mathematical scene.
- `production/manim/preview_prototypes.py`: low-resolution render and frame extraction.

The existing generic renderer remains in place during the transition; it is not declared refactored or production-ready by this increment.

## Visual acceptance protocol

A scene passes only after all of the following:

1. Numerical tests validate its coefficients, normalization and error metrics.
2. The scene imports and renders independently.
3. The preview MP4 plays from beginning to end.
4. Extracted frames are inspected for clipping, overlap, perspective distortion, discontinuities and incorrect geometry.
5. The displayed formulas agree with the actual computation.
6. The visual narrative is specific to the mathematical phenomenon, not a recycled slide template.
7. Evidence labels and source IDs remain visible or traceable in the production metadata.
8. Only after approval should the scene be rendered at final quality and integrated into a chapter.

## Current gate

The Fourier epicycles pilot is implemented in source, but it remains **VISUAL REVIEW PENDING** until the Manim preview, extracted frames and contact sheet are inspected. No complete-film render is authorized by this audit.
