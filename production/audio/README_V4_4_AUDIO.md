# DFT-STUDIO V4.4 — Narration and audio assets

Canonical source: `docs/source/DFT-STUDIO_Guion_Definitivo_v4_4.pdf`.

## Extract and prepare

Install the optional audio dependencies from the repository root:

```powershell
uv pip install --python .venv\Scripts\python.exe -r requirements\production-audio.txt
```

Generate the exact per-shot narration text, visual direction, equation references, word-count report, JSON manifest and estimated SRT:

```powershell
uv run python production/scripts/build_v4_4_audio_assets.py
```

Outputs are written to `outputs/v4_4_audio_assets/`.

## Optional neural Spanish voiceover

The default synthetic voice is `es-MX-DaliaNeural`. It requires internet connectivity and the `edge-tts` dependency. Generate 52 per-shot MP3 files, measure their durations with FFprobe and concatenate a narration-only master:

```powershell
uv run python production/scripts/build_v4_4_audio_assets.py --tts --voice es-MX-DaliaNeural --rate +0%
```

Alternative voice: `es-MX-JorgeNeural`.

The generated SRT after synthesis uses measured clip durations but distributes cue timing proportionally by word count; it is not forced-aligned and still requires listening/editing review.

## Runtime constraint

The PDF declares 6,384 narration words, 2,736 s of narration at 140 wpm, 240 s of demonstrations, 120 s of transitions, and a 3,096 s (51:36) target. The parser extracts all 52 quoted locutions and reports the raw token counts separately. It does not silently modify narration to force the official aggregate.

The existing V4.4 PDF gives global demonstration/transition budgets rather than an approved per-shot allocation. The generated SRT is a draft timing guide, not a locked EDL.

## Not the final film

This workflow creates narration source assets and, optionally, synthetic voiceover. It does not render or approve the 52 final visual sequences, allocate the 240 s demonstration budget, design the 12 scene transitions, mix music/effects, or export the final audiovisual master. Those remain separate production gates.
