# DFT-STUDIO — Recovery branch status

**Branch:** `production/dft-studio-v3-recovery`  
**Base:** `production/dft-z-discovery-v1`  
**Date:** 2026-12-09

## Production authority and conflict resolution

The active narrative authority recorded in the continuity handoff is `DFT-STUDIO_Guion_Definitivo_v2.pdf`: six acts, twelve scenes and 45 integrated planes. The 49:00 / ten-scene / 41-plane `scene_manifest.json`, the older 36-plane declaration and the separate 45-heading catalog are distinct historical/version states. They must not be silently merged.

The 12-scene Fourier/Z discovery manifest (`fourier_z_discovery.json`, 40:43 estimated) is a separate technical cut / workprint specification, not the canonical full-film timeline. Its 6% preview is an inspection render, not the production duration.

## Duration policy

Do not pad to 40:43 or 49:00. Production duration is the sum of the final approved Spanish narration, recorded delivery pauses, and shot transitions. The old PDF declared approximately 6,030 words; the extracted catalog carries 5,233 words and still requires editorial reconciliation against the v2 PDF. The V3 45-shot render catalog currently estimates about 2,343 seconds (39:03) using its own extracted per-shot values; it is an estimate, not a locked edit. No final duration is claimed until narration is proofread and timed.

## Visual direction

Use `docs/art_direction/DFT_STUDIO_CINEMATIC_BIBLE_V3.md` as the visual norm: a single mathematical protagonist per shot, progressive construction, equation typography rendered via Manim MathTex, semantic line weights and colors, camera movements motivated by mathematical operations, no persistent dashboard, no generic split-screen, no decorative grids, and no meaningless repeated sweeps.

The current V3 renderer `production/manim/scenes/full_film_v3.py` still uses a common 3D complex-field surface plus two orthographic projections for every shot. This may be suitable for selected complex-field shots, but it is not automatically an appropriate representation for all 45 visual families. Review and replace the generic representation with family-specific visual constructions before artistic approval.

## Audio

Keep score/sonification separate from narration. The current audio paths can produce a synthetic score-only workprint, but this is not a final mix. Voiceover remains pending until a human recording is supplied or explicitly authorized. Keep 48 kHz stereo, align picture and audio using shot timecodes, use controlled loudness/dynamics and verify mux drift.

## Release gates

1. Reconcile v2 PDF narration against all 45 shot IDs, preserving every scientific application and evidence label.
2. Verify all 45 formula-bank entries against primary sources and conventions. The current formula bank is explicitly a draft.
3. Implement family-specific art direction; no universal same-surface template.
4. Run unit tests, lint, compile, mathematical preflight and manifest validation.
5. Render a representative low-resolution shot pilot per distinct visual family; inspect actual MP4 and frames before the full render.
6. Render 6 acts at 1920x1080 / 60 fps with resumable, checksum-validated act outputs.
7. Generate score-only workprint and narration guide; conform recorded voice separately.
8. Decode the complete master, verify duration/frame count/fps/audio sample rate/synchronization, inspect all contact sheets and transitions, and obtain human artistic/scientific approval.
9. Only then mark the master final.

## Explicit non-claims

A green quality CI is not a full film render. A successful numerical preflight is not scientific source review. A decodable MP4 is not cinematic approval. No corrected V3 full-length MP4 is currently claimed.
