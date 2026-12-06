# DFT-STUDIO — Act I / Shot 1.4 (Gibbs)

## Render

From the repository root with `PYTHONPATH=src` and FFmpeg installed:

\`\`\`powershell
$env:PYTHONPATH = "src"
0..14 | ForEach-Object {
    python production/shots/act_i_shot_1_4.py --chunk-index $_
}
python production/shots/act_i_shot_1_4.py --assemble
\`\`\`

Each 48-frame H.264 chunk can be rerendered independently. The assembly step joins the 15 chunks without video recoding and adds the stereo procedural score.

## Reproducibility

- Duration: 30 seconds / 720 frames
- Workprint: 1920×1080 / 24 fps
- Source: `DFT-STUDIO_Guion_Definitivo_v3.pdf`, pages 5–6
- Numerical model: `src/dft_studio/mathematics/gibbs.py`
- Reusable projection/palette: `src/dft_studio/cinema/field_geometry.py`
- Renderer: `production/shots/act_i_shot_1_4.py`
- Tests: `tests/cinema/test_gibbs.py`, `tests/cinema/test_field_geometry.py`

`N` is the highest retained harmonic cutoff; only odd harmonics are included. The last odd harmonic is `M`, and the exact finite first crest is at `pi/(M+1)`. The universal 8.948987... percent is measured against the complete jump and is an asymptotic value.
