# DFT-STUDIO V4.4 — Audio production assets

This directory contains programme-level audio assets and contracts for the V4.4 film.

- \`sonification_profiles_v4_4.json\`: mathematically traceable S01-S12 mapping profiles. Distinguish source data from perceptual mappings and mix-only controls.
- \`voiceover/README.md\`: 52-shot narration recording, naming, metadata and ingest contract.
- \`voiceover/original/\`, \`voiceover/edited/\`, \`voiceover/qc/\`, \`voiceover/subtitles/\`: runtime-created folders for immutable takes, edit copies, QC measurements and subtitle files.
- \`music/\`, \`ambience/\`, \`foley/\`, \`transitions/\`: independent stems; never destructively mix these into the sonification or narration sources.

## Programme constraints

The official runtime target is 51:36 (3,096 s). The target is not an assertion that a final soundtrack exists. Voiceover takes must be recorded or ingested and measured; the 240-second active-demo budget and 12 transition placements must be allocated in an approved EDL. A 120-second preview or a provisional full-length sonification bed is not the final mixed soundtrack.

## Master delivery

48 kHz / 24-bit stereo PCM WAV, isolated stems, approved EDL, machine-readable manifest, QC report and a picture-synchronized review encode. Check duration and sync against the final picture with ffprobe.
