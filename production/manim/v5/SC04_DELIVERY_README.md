# SC04 delivery bundle

This package contains the scene-local implementation, mathematical tests, ManimCE scene source, storyboard, narration, scene manifest, and continuity contract.

## Validation executed

- `PYTHONPATH=src pytest -q tests/test_scene04_math.py`: 8 passed.
- `python -m compileall -q src tests production/manim/v5/scene_04_periodogram_welch_1bit.py render_scene04_preview.py`: passed.
- Both JSON manifests parse successfully.
- The SC03 outgoing record (seed 2026, 256 N(0,1) samples, raw `abs(rfft(x))`, 129 bins) is reconstructed bit-for-bit and checked by `test_sc03_boundary_state_is_preserved_bit_for_bit`.
- Frame budget: 12,000 frames at 60 FPS (200 seconds).

## Preview versus master render

`SC04_preview_S1_640x360_2fps.mp4` is a complete 200-second S1 review preview produced with Matplotlib/FFmpeg from the actual numerical arrays. It is not the ManimCE 1920x1080/60fps master. ManimCE is unavailable in the authoring runtime; no master render is claimed.

## Rendering

`production/manim/v5/scene_04_periodogram_welch_1bit.py` is the cinematic ManimCE scene source and expects the project `cinema` extra. The separate `render_scene04_preview.py` is a low-resolution data-review renderer, not a replacement for the Manim master.