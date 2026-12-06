# DFT-STUDIO — Production report / Act II, Shot 2.1

## Delivered workprint

**32.000 s · 768 frames · 1920×1080 · 24 fps · H.264 · AAC stereo 48 kHz.** Full FFmpeg decode and ZIP integrity verified.

## Mathematical content

The complex Hilbert-space product is \(\langle f,g\rangle=\int_{-\pi}^{\pi}f(t)\overline{g(t)}\,dt\). The normalized exponentials \(e_n(t)=e^{int}/\sqrt{2\pi}\) form an orthonormal family in \(L^2(-\pi,\pi)\). For \(V_N=\operatorname{span}\{e_{-N},\ldots,e_N\}\), the approximation is \(S_N=P_{V_N}f\), residual \(r_N=f-S_N\perp V_N\), and Bessel's inequality is \(\sum_{n=-N}^{N}|\langle f,e_n\rangle|^2\leq\|f\|_{L^2}^2\).

The deterministic coefficient sequence is synthetic pedagogical data (S1), not an experimental measurement taken from the research sources.

## Visual direction

The shot continues from the orthogonal residual at the end of Shot 1.4B. The camera reveals a representative 3D projection diagram, a 90° marker, and a fixed-total energy ledger. Cyan denotes captured projection energy; amber denotes residual energy. The 3D plane is explicitly an illustrative slice: the actual subspace V_N remains abstract and may have dimension greater than three.

The total energy reference remains fixed while the selected order increases. The final energy ledger continues from N=4, then advances to N=24; it does not restart the count after the previous plot.

## Audio

The recurring 41 Hz nominal motif continues on absolute film time 158 s, with 3.2 Hz sinusoidal FM at 1/18 Hz and second/third harmonic partials. A short 880 Hz click marks the right-angle event at 12.7 s of this shot. Procedural score only; no narration is recorded.

## Quality gates

- Bessel model tests: 5 passed.
- Full focused cinema suite: 64 passed.
- Python compileall: PASS.
- ffprobe: 768 frames, 32.000 s, 1920×1080, 24 fps.
- Full FFmpeg decode: PASS.
- Contact sheet reviewed; ZIP testzip: PASS.

## Reproduction

From project root, with Python dependencies and FFmpeg installed:

```powershell
$env:PYTHONPATH = "src"
0..15 | ForEach-Object { python production/shots/act_ii_shot_2_1.py --chunk-index $_ }
python production/shots/act_ii_shot_2_1.py --assemble
```


## Reproduction

Run chunks 0–15 using `production/shots/act_ii_shot_2_1.py --chunk-index N`, then run `--assemble`. The renderer source can be restored from the `.py.gz.b64` source archive using the checked-in restore helper.
