> **HISTORICAL RECORD — superseded as editorial authority by V4 (2026-12-09).** This file documents the prior V2 recovery. The active source is now `DFT-STUDIO_Guion_Definitivo_v4.pdf`, transcribed in `production/manifests/dft_studio_v4_52shot.csv` and `production/manifests/dft_studio_v4_52shot.json`. Keep this V2 record for traceability; do not use its 49-shot inventory as the current shot list.

# DFT-STUDIO — Recovery and synchronization decisions

**Branch:** `production/dft-studio-v3-recovery`  
**Date:** 2026-12-09  
**Repository:** `ValentinoAlvarado/DFT_Computational_Laboratory`

## Narrative authority and plan-count reconciliation

The supplied NotebookLM production report is based on `DFT-STUDIO_Guion_Definitivo_v2.pdf` and names six acts, twelve scenes and 45 integrated plans in its header. Its complete plan-by-plan body, however, contains **49 distinct plan IDs** distributed as follows:

| Act | Plan IDs | Count |
|---|---|---:|
| I | 1.1–1.4B, 2.1–2.3, 3.1–3.2 | 9 |
| II | 4.1–4.3, 5.1–5.2, 6.1–6.5 | 10 |
| III | 7.1–7.6 including B/C variants | 10 |
| IV | 8.1–8.4 | 4 |
| V | 9.1–9.5, 10.1–10.5, 11.1–11.3B | 13 |
| VI | 12.1–12.3 | 3 |
| **Total** | | **49** |

The report itself identifies the erroneous 45-plan table total. The source manifest for this recovery is now `production/manifests/dft_studio_v2_49shot.json`. The old 45-shot `film_v3_shot_catalog.json` was extracted from a different, older PDF and is not to be used as the active v2 catalog.

## Duration reconciliation — unresolved, not padded

The 49 individual timing rows sum to **30:18**. The declared act subtotals sum to **29:53**, a difference of **25 seconds**. The report also cites a base estimate of 26:35 and an extended runtime up to approximately 42:15. These estimates are not equivalent and none is a locked master duration.

Per-act sums from individual rows: I 4:37; II 5:30; III 6:53; IV 2:12; V 9:26; VI 1:40. The report's declared subtotals differ in Acts II, III and V. Final duration must derive from proofread narration, measured delivery, intentional pauses and transitions; do not add empty holds to reach 40 or 49 minutes.

## Nautilus framing — illustrative example only

The user clarified that the Nautilus is **only a worked example for Fourier epicycles**, not the film's protagonist or narrative center. Act III should therefore be framed as an application/case study: a real closed 2D contour makes coefficient amplitude, phase, positive/negative harmonics, reconstruction bandwidth and residual error visible. Do not expand the Nautilus into a biological documentary or let it dominate the overall mathematical argument.

Use it only when a concrete contour is mathematically helpful. In the rest of the film prefer equation-derived signals, abstract complex-plane trajectories, spectra, operators, poles/zeros, time-frequency structures and the actual application systems under discussion. Preserve the strict 2D evidence boundary; no invented shell volume, internal anatomy, spiral laws or unsupported mask measurements. The exact mask and coefficient arrays are not in the current repository tree, so reported mask-derived values remain pending reproduction.

## Production profile from the supplied report

- Manim Community 0.22.1.
- Picture target: 1920×1080, constant 24 fps.
- Audio target: PCM, 48 kHz, 24-bit, stereo; integrated loudness −16 LUFS, true peak no higher than −1.5 dBTP.
- Voiceover sidechain: attenuate mathematical sonification by 6–9 dB under speech; restore in intentional pauses.
- Render profiles must be chosen by mathematical content. Use ThreeDScene only where the geometry has meaningful depth; use MovingCameraScene for 2D/macroscopic work. Precompute heavy arrays to `.npz` before constructing Manim mobjects.
- Anti-dashboard: at most two synchronized views; a brief multi-panel synthesis is allowed only for plan 10.5. No persistent monitoring layout.
- Mathematical typography: at least 28 pt at 1080p; test final screen-space bounds and collisions.
- Camera motion must reveal a mathematical relation or dimension; no decorative orbit.
- Nautilus is an illustrative 2D contour for epicycle reconstruction only; no inferred 3D anatomy or unsupported mask-derived measurements.

## Open scientific and data issues

1. Plan 1.4B contains an incomplete parameter range: `N ∈` has no values.
2. The report identifies competing DFT sign conventions in `Fourier.pdf` §87 and an engineering article; declare a single forward/inverse convention and test it.
3. Do not claim zero-padding improves physical Rayleigh resolution; distinguish denser DTFT grid sampling from physical separability.
4. The mapping `z = exp(s T_s)` is periodic in the imaginary coordinate and not globally one-to-one.
5. Multitaper variance reduction proportional to `1/K` is conditional/approximate, not a universal exact law.
6. Nautilus coefficients, curvature statistics, polar-ray multiplicities and RMSE are recorded as user-supplied measurements in the report, but exact source masks, full coefficient arrays and checksums must be matched before independent verification.
7. Reproduction-of-paper claims and page ranges remain pending direct source-by-source verification. The manifest preserves provenance labels; it does not certify the publications.

## What this branch now contains

- `production/manifests/dft_studio_v2_49shot.json`: 49 plan records, all eight production fields, timing rows and explicit discrepancy/audit metadata.
- `production/manifests/fourier_z_discovery.json`: legacy twelve-scene technical cut; not the canonical full-film timeline.
- `production/manifests/scene_manifest.json`: legacy 49-minute / ten-scene / 41-plane revision; preserved for provenance.
- `production/manim/film_v3_shot_catalog.json`: older 45-heading catalog; superseded pending source reconciliation.
- `docs/art_direction/DFT_STUDIO_CINEMATIC_BIBLE_V3.md`: visual standard, to be applied without the universal same-surface template in the current renderer.

## Release gates

1. Reconcile the 49 IDs and narration against the actual v2 PDF; settle the count and incomplete plan 1.4B.
2. Verify formulas and article data at cited source pages, keeping demonstrations, synthetic data, article reproduction and user measurements separate.
3. Build family-specific scenes from the new 49-plan manifest, not from the older generic 45-shot catalog or twelve-scene cut.
4. Run manifest validator, scientific tests, lint, format, compilation and a pilot render across distinct visual families.
5. Inspect the MP4, contact sheets, typography, collisions, transitions, audio peaks, loudness and sync.
6. Render the six acts at the locked duration once the voiceover is timed; assemble and decode the full master.
7. Mark visual and scientific approval only after actual review. Green CI is not artistic approval.

## Explicit non-claims

This branch has a reconciled source manifest; it does **not** yet have a corrected 49-plan Manim render, a final soundtrack, recorded narration or an approved full-length MP4.
