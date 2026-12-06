# DFT-STUDIO — Act I / Shot 1.4B

**Anatomía diferencial de Gibbs — convergencia L² frente a fallo en L∞**

- Duration: 35.000 s / 840 frames
- Workprint: 1920×1080 / 24 fps / H.264
- Audio: AAC stereo / 48 kHz
- QA: 59 tests passed; compileall PASS; full FFmpeg decode PASS

## Deliverables

- MP4: `DFT_STUDIO_ACT_I_SHOT_1_4B_GIBBS_NORMS_1080p24.mp4`
- Source score WAV: `DFT_STUDIO_ACT_I_SHOT_1_4B_SCORE.wav`
- Renderer: `production/shots/act_i_shot_1_4b.py`
- Norm model: `src/dft_studio/mathematics/gibbs_norms.py`
- Tests: `tests/cinema/test_gibbs_norms.py`
- QA: `qa/SHOT_1_4B_QA_REPORT.json`, `qa/SHOT_1_4B_FINAL_PROBE.json`
- Contact sheet: `qa/ACT_I_SHOT_1_4B_CONTACT_SHEET.jpg`

The renderer composes the opening local error surface, the L²/L∞ norm comparison, a 12× local macro of the partial sums around theta=0 and a through-black transition to orthogonal projection in a Hilbert subspace.

## Reproduction

From the project root:

```powershell
$env:PYTHONPATH = "src"
0..17 | ForEach-Object {
    python production/shots/act_i_shot_1_4b.py --chunk-index $_
}
python production/shots/act_i_shot_1_4b.py --assemble
```

The last block (index 17) contains 24 frames. Re-run any chunk independently.
