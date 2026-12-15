# DFT-STUDIO — Branch continuity

**Canonical production branch:** `production/dft-studio-v4-4-render-audit`

**Integration target:** `main`

**Consolidation pull request:** [#9 — DFT-STUDIO V4.4: consolidate canonical production line and render gates](https://github.com/ValentinoAlvarado/DFT_Computational_Laboratory/pull/9)

## Policy

- Continue all V4.4 production work on `production/dft-studio-v4-4-render-audit`.
- Keep `main` as the default integration branch. Do not use it for direct production work.
- `production/dft-studio-v4-4-master` is superseded by the canonical production branch. Its open PR #6 is retired in favour of PR #9; after PR #6 and the internal PR #7 are closed, the old master branch is safe to delete.
- Do not recreate obsolete V3 recovery, Z-discovery, Act-I pilot, or image-portrait branches unless a specific artifact is intentionally recovered.

## Production truth

The canonical branch contains the V4.4 6-act / 12-scene / 52-shot production line. The preview renders are not final 1080p60 masters, and a rendered shot is not visually or scientifically approved.

The latest render gate identified ten shots whose animation durations exceed their exact-frame allocations. They remain failed until corrected and rerendered. The 6,414-word extracted shot timeline also remains 30 words / 12.857 seconds above the official 6,384-word script estimate; the 240-second demonstration budget and voiceover timing are not audio-locked.

No release-complete status is valid until all render, visual-review, scientific-review, narration, EDL, sound and final-master gates are evidenced.


## Reproducible code quality

The development dependency pins Ruff to `0.17.6`, matching `uv.lock`. The `format-canonical-v44` workflow applies that exact formatter to the canonical branch and commits formatting-only changes; CI then verifies lint, formatting, tests and compilation.
