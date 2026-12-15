# DFT-STUDIO V4.4 — Production Completion Status

**Status:** Production pipeline scaffolded; final film not yet delivered.

## Verified source inventory

- 6 acts, 12 scenes, 52 shots.
- 52 Manim scene classes are declared in production/manim/scenes/v4_4_critical_scenes.py.
- The V4.4 scene manifest records the prototypes as implemented and prior low-quality preview renders as produced, with visual review still pending.
- The authoritative 24-page source PDF has been received and verified locally (320,307 bytes; SHA-256 3c2b9e041f731d75b263da60e393e6f7f85ed6134dc1b0e3093093097c1b490d). It is not yet present as a binary blob in the GitHub branch; production/scripts/add_v4_4_source_pdf.ps1 performs a checksum-verified local copy, commit and push.
- The repository does not contain V4.4 per-shot narration recordings or a complete V4.4 narration script.
- The existing Fourier Epicycles markdown and SRT describe a separate 72-second pilot, not the V4.4 feature-film narration.

## Timing constraints from the V4.4 manifest

- Target runtime: 3,096 s (51:36).
- Dense narration: 6,384 words at 140 wpm = 2,736 s (45:36).
- Active demonstrations: 240 s.
- Transitions: 120 s.
- The current draft timeline has 6,414 extracted words and 3,108.857 s total, a 12.857 s variance from target.
- The 240 s demonstration budget is explicitly unallocated by shot.
- Actual voiceover duration and final render duration remain unknown.

The draft is not an approved edit decision list and must not be treated as final per-shot timing.

## Render and picture-only assembly

Run from the repository root in PowerShell:

    .\production\scripts\render_and_assemble_v4_4.ps1

The script renders the 52 classes at 1920x1080/60 fps with Cairo, validates each output with ffprobe, writes render_inventory.csv, and concatenates the 52 clips in manifest order into:

    outputs/v4_4_full_production/DFT_STUDIO_V4_4_picture_only.mp4

This output is explicitly a picture-only assembly with hard cuts. It is not the 51:36 final film and contains no narration, allocated demonstrations, designed transitions, music, subtitles, or final mix.

To reuse existing high-quality renders rather than rendering again:

    .\production\scripts\render_and_assemble_v4_4.ps1 -SkipRender

## Remaining release gates

1. Recover and version the authoritative 24-page V4.4 source PDF and reconcile errata.
2. Approve a 52-shot edit decision list, allocate the 240 s demonstration budget, and resolve the 30-word / 12.857 s discrepancy.
3. Author and scientifically review the full Spanish narration against the source PDF; record or synthesize 52 timed voiceover segments.
4. Render all 52 shots at final quality, review every shot visually, and revise failed or scientifically inaccurate scenes.
5. Assemble picture, narration, demonstrations, 120 s of designed transitions, licensed/original music, subtitles, credits, and final mix; export and verify the 51:36 master.

No release-complete claim is valid until all five gates are evidenced by artifacts and media inspection.