# DFT-STUDIO — Production report / Act I, Shot 1.4B

## Delivered workprint

**35.000 s · 840 frames · 1920×1080 · 24 fps · H.264 · AAC stereo 48 kHz.**  
Full FFmpeg decoding: PASS. This is a visual workprint, not the completed feature master.

## Scientific content

For a periodic square wave with amplitude A,

\[
S_N(\theta)=\frac{4A}{\pi}\sum_{\substack{1\le n\le N\\n\,\mathrm{odd}}}\frac{\sin(n\theta)}{n}.
\]

Parseval gives the exact full-period identity

\[
\int_{-\pi}^{\pi}|f-S_N|^2\,d\theta
=\frac{16A^2}{\pi}\sum_{n>M,\ n\text{ odd}}\frac{1}{n^2}
\longrightarrow0,
\]

where M is the largest odd harmonic no greater than N. The numerical L2 values in the chart use the Parseval tail, evaluated through a long finite sum and an integral remainder estimate. The symbolic identity is exact.

At the jump, the one-sided limit gives an essential-supremum lower bound

\[
\liminf_{N\to\infty}\|f-S_N\|_{\infty}\ge A>0.
\]

The derivative of the finite partial sum is

\[
S_N'(0)=\frac{2A(M+1)}{\pi}\propto N.
\]

This is the derivative of the finite trigonometric polynomial S_N; the discontinuous target f is not differentiated at the jump. The finite Gibbs crest excess is a separate quantity and is not conflated with the L-infinity lower bound.

## Measured finite-order values (A=1)

| N | S_N'(0) | Integrated squared error (approx.) | L2 norm (approx.) | L∞ lower bound | Gibbs crest excess |
|---:|---:|---:|---:|---:|---:|
| 5 | 3.819719 | 0.420625 | 0.648556 | 1.0 | 0.188357 |
| 15 | 10.185916 | 0.158949 | 0.398684 | 1.0 | 0.180284 |
| 50 | 31.830989 | 0.050923 | 0.225661 | 1.0 | 0.179113 |
| 200 | 127.323954 | 0.012732 | 0.112837 | 1.0 | 0.178988 |

## Visual direction

The opening 3D field displays the local jump neighbourhood using separate one-sided surfaces. A dedicated norm comparison follows after the field clears. A local 12× macro of S_N near theta=0 displays the increasing slope. The close view transitions through black into a Hilbert-space projection: approximation vector in V_N and orthogonal residual e_N. No osculating circle is drawn at the discontinuity.

Mathematical formulas use STIX/TeX in the reserved left gutter. The frame remains pure black RGB(0,0,0), and no formula overlays active geometry.

## Audio

Procedural recurring motif: nominal 41 Hz carrier, 3.2 Hz sinusoidal FM depth at a modulation rate of 1/18 Hz, with second/third harmonic partials. Measured dominant peak over 20–500 Hz: 38 Hz (FM sideband), RMS 0.28813, peak 0.51764, source WAV 48 kHz stereo. Encoded audio is AAC stereo 48 kHz. No narration is included.

## Quality gates

- Focused suite: 59 passed.
- Python compileall: PASS.
- ffprobe: 840 frames, 35.000 s, 1920×1080, 24 fps.
- Full FFmpeg decode: PASS.
- Contact sheet reviewed across the complete timeline.

## Reproduction

From the source-project root with Python dependencies and FFmpeg installed:

```powershell
$env:PYTHONPATH = "src"
0..17 | ForEach-Object {
    python production/shots/act_i_shot_1_4b.py --chunk-index $_
}
python production/shots/act_i_shot_1_4b.py --assemble
```

Each block contains up to 48 frames; the final block contains 24 frames.
