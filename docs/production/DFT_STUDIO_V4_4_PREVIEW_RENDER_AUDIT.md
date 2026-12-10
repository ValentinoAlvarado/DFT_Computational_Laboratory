# V4.4 preview-render evidence

- Workflow run: [48418448813](https://github.com/ValentinoAlvarado/DFT_Computational_Laboratory/actions/runs/48418448813)
- Rendered commit: `ebd552d2b34c6343e680c78b525c561e6fb85d19`
- Result: **52/52 MP4 preview files** found in the downloaded artifact.
- Coverage report: `expected=52`, `rendered=52`, `missing_classes=[]`.
- Artifact: `DFT-STUDIO-V4.4-CRITICAL-SCENES-LOW-QUALITY` (11,440,698 bytes; retention until 2027-01-08).
- Render profile: Manim low quality, 480p15. These are previews, not final 1080p60 masters.
- Contact sheets: 26/52 present in the artifact. The other 26 MP4 previews exist, but corresponding contact sheets were not generated. The job logs identify a truncated path (for example, `utputs/...`) caused by inherited shell `IFS` state in the null-delimited read loop.
- Visual review: **pending for all 52 shots**. Render success is not visual/scientific approval.

## OpenGL renderer compatibility

The local OpenGL smoke test exposed two direct `VMobject()` constructions in the V4.4 scene module. Both helpers now use Manim's renderer-aware `get_vectorized_mobject_class()` factory. A focused test exercises `_curve` and `_nautilus_curve` under both Cairo and OpenGL configurations. This addresses the observed Cairo/OpenGL class mismatch; a local OpenGL render is still required to verify actual RTX dispatch and scene compatibility.

## Follow-up fix prepared

The audit branch replaces the fragile shell loop with Python `pathlib` traversal and `subprocess.run`, checks every MP4 before processing, and requires every generated contact sheet to be non-empty. The coverage validator checks both rendered MP4s and contact sheets. This repair is committed in this branch but still requires a new Actions execution; it is not yet validated. The V4.4 target branch now includes this workflow in its pull-request branch filter so PR #7 can trigger the check.

## Review boundary

This evidence establishes file-level render coverage from the downloaded artifact inventory and `render_coverage.json`. It does not establish visual correctness, mathematical correctness frame-by-frame, narration synchronization, audio, final color, or final-master quality. The baseline shot-list CSV is kept unchanged; the branch adds a separate render-state snapshot.
