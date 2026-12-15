# DFT-STUDIO V4.4 — Production Master Ingestion

## Source of truth

`DFT-STUDIO_Guion_Definitivo_v4_4.pdf` (24 pages), supplied for this production update. This is the creative and scientific specification for the new production line: 6 acts, 12 scenes, 52 shots, 6,384 dense narration words, and a 51:36 aggregate runtime at 140 words/minute (45:36 narration + 4:00 active mathematical demonstrations + 2:00 conceptual transitions).

## Repository integration

`production/manifests/scene_manifest_v4_4.json` contains the 12 source scene headings and all 52 shot IDs/titles, with explicit act/scene associations. Pure numerical kernels for the M1.1 heat profile and M1.4 square-wave Fourier series live in `src/dft_studio/production/v4_4_models.py`; they are shared by the Manim scenes and independently tested. The older `production/manifests/scene_manifest.json` remains the V3-era 49:00 / 10-scene / 41-plane record and is preserved for provenance; it is not silently overwritten.

## Timing policy

The global runtimes are transcribed from the PDF (duration audit, page 22). V4.4 does not supply a frame-accurate per-shot timeline. The new manifest therefore leaves per-shot timing unassigned instead of inventing equal durations or deriving them from word counts. A separate shot list must allocate the 240 seconds of demonstrations and 120 seconds of transitions and distribute narration against the approved recording.

## Scientific production constraints

V4.4 is the authoritative technical contract, including (not limited to): DTFT in `l²(Z)`; noncausal infinite-support sinc interpolation; DPSS concentration matrix diagonal `B[n,n]=2W`; exact FIR phase-linear symmetry conditions; Terriche's ST-DFT/True-RMS MAF cascade without PLL/FLL; corrected sampling/units and formulations across M9–M11; and explicit `[LAGUNA DEL CORPUS]` disclosure.

Do not upgrade synthetic demonstrations (S1) to paper reproductions (R2/R1) without verified source equations, assumptions, parameter derivations and accessible data/benchmarks. A successful Manim render is not visual approval; inspect full video, motion continuity, labels, composition, contact sheets and final-frame integrity.

## Implementation status

This change ingests and validates the V4.4 production specification. It does **not** claim that all 52 shots are implemented, rendered, or visually approved. Existing Fourier epicycle assets remain a prototype and the other visual families require individual implementation and review.
