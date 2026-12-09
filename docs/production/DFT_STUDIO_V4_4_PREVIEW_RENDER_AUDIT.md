# V4.4 preview-render evidence

- Workflow run: [48418448813](https://github.com/ValentinoAlvarado/DFT_Computational_Laboratory/actions/runs/48418448813)
- Rendered commit: `ebd552d2b34c6343e680c78b525c561e6fb85d19`
- Result: **52/52 MP4 preview files** found in the downloaded artifact.
- Coverage report: `expected=52`, `rendered=52`, `missing_classes=[]`.
- Artifact: `DFT-STUDIO-V4.4-CRITICAL-SCENES-LOW-QUALITY` (11,440,698 bytes; retention until 2027-01-08).
- Render profile: Manim low quality, 480p15. These are previews, not final 1080p60 masters.
- Contact sheets: 26/52 present in the artifact. The other 26 MP4 previews exist, but corresponding contact sheets were not produced or not packaged.
- Visual review: **pending for all 52 shots**. Render success is not visual/scientific approval.

## Review boundary

This evidence establishes file-level render coverage from the artifact inventory and `render_coverage.json`. It does not establish visual correctness, mathematical correctness frame-by-frame, narration synchronization, audio, final color, or final-master quality. The workflow's per-shot render steps use `continue-on-error: true`; the final coverage gate is therefore the fail-closed protection for missing outputs. A future hardening pass should also persist per-shot exit status and distinguish renderer errors from incomplete outputs.
