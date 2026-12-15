# SC04 delivery package

This package contains the numerical experiment, mathematical tests, ManimCE scene, storyboard, narration, scene manifest, transition contract, and a reproducible master-render command.

## Mathematical validation

- `PYTHONPATH=src pytest -q tests/test_scene04_math.py`: 8 passed.
- Both the numerical module and Manim scene pass Python syntax compilation.
- The SC03 boundary signal and its raw 129-bin rFFT are reconstructed from the committed seed contract and checked bit-for-bit.
- The Manim scene schedule is exactly 12,000 frames at 60 FPS, or 200 seconds.

## ManimCE master render

The old Matplotlib/FFmpeg review renderer and its MP4 have been removed. They were not Manim and are not scene deliverables.

From the repository root, with project `cinema` dependencies and native Manim dependencies installed, run:

```bash
bash production/manim/v5/render_scene04_master.sh
```

The command renders `Scene04PeriodogramWelch1Bit` through ManimCE at 1920x1080 and 60 FPS. It rejects incomplete output and validates the resulting MP4 for resolution, frame rate, exactly 12,000 frames, and exactly 200.000 seconds.

**Render status: not rendered.** ManimCE and its native dependencies are unavailable in the current authoring runtime, and package installation is blocked by unavailable network access. No Matplotlib preview is being passed off as a Manim render.
