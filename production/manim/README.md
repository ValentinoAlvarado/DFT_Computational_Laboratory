> **LEGACY / DOCUMENTACIÓN HISTÓRICA.** Este archivo describe la generación anterior de 30 minutos, 48 clips y ocho capítulos. No es la especificación vigente de DFT-STUDIO.
> La fuente canónica actual es README.md, junto con production/manifests/scene_manifest.json y el storyboard production/storyboard/DFT_STUDIO_49MIN_41_PLANES.md.
> Conserva este archivo como procedencia histórica; no uses sus recuentos ni sus comandos como instrucciones actuales.

# DFT-STUDIO — Scientific Film Production

## Production target

- Main feature target: 30:00.
- 48 independent clips of 37.5 seconds.
- 8 chapters of 3:45.
- Final delivery target: 1920×1080, 60 FPS, H.264, yuv420p.
- Final-quality Manim render: `-qh`.
- FFmpeg concatenation is performed only after the individual clips pass duration and visual review checks.

## Visual development policy

The 48-entry catalogue is not proof of 48 finished scenes. The legacy chapter wrappers still call the generic `film_support.render_clip()` composition. New mathematical families must be implemented as independent scenes and reusable visual components under `dft_visuals/`.

Do not render the complete feature while the pilot families are still under visual review.

## Pilot workflow

Render one low-resolution prototype from the existing project environment:

```bash
uv sync --locked --extra dev --extra cinema
uv run pytest
uv run python production/manim/render_course.py --validate-only
uv run python production/manim/preview_prototypes.py --prototype fourier-epicycles --quality l
```

The prototype renderer writes:

- A low-resolution MP4.
- Individual inspection frames sampled through the clip.
- A contact sheet for rapid composition review.

The command does not invoke `render_course.py` without `--validate-only`, does not render the 48 clips and does not assemble the feature.

Use `--quality m` only after the low-resolution preview has passed its first inspection. Final production resolution and frame rate are applied in a later, explicitly authorized production render.

## Current visual pilot

`FourierEpicyclesPilot` demonstrates a closed complex curve through signed rotating harmonics, a progressive endpoint trace, a controlled camera orbit, a (K=2) truncation and a continuous morph that adds the higher harmonics. The displayed relative RMS error is computed from the same sampled curve shown in the scene.

The source curve is deterministic synthetic geometry (S1). It is not a paper reproduction, measurement or experimental dataset.

See `production/storyboard/VISUAL_STORYBOARD_PILOT.md` and `docs/scientific/visual-production-audit.md`.

## Full feature gate

The GitHub Actions workflow now runs catalogue validation and the low-resolution pilot on changes to `main`. The 48-clip production job is manual and requires the `render_full_film` input to be explicitly enabled.

A successful render process is not visual approval. Inspect the preview MP4, all extracted frames and contact sheet before authorizing full production.

## Scientific evidence and narration

- Keep DFT, DTFT, FFT, QFT, GFT and the Z-transform mathematically distinct.
- S1 denotes a deterministic synthetic demonstration; it is not experimental evidence.
- R2 denotes a reimplementation only when source equations, parameters and accessible data or an independently verifiable protocol support it.
- Do not upgrade S1 to R2 or R1 merely because an animation resembles a paper figure.
- Each application must show the phenomenon, model, processing method and output, while preserving source traceability.
- The rendered MP4 is silent. The synchronized narration script is prepared separately for recording and audio post-production.
