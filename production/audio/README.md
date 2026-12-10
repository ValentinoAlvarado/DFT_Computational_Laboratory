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


## Procedural score and ambience

Generate the original continuous music and ambience stems from the approved 51:36 EDL with:

    uv run python -m dft_studio.production.procedural_audio_v4_4 --edl production/manifests/approved_edl_v4_4.json --output-dir outputs/v4_4_full_production/audio

The output consists of `V4_4_MUSIC_MASTER.wav` and `V4_4_AMBIENCE_MASTER.wav`, each 48 kHz / 24-bit stereo PCM WAV. Scene changes interpolate the harmonic roots without resetting phase. These controls are sound-design choices, not scientific measurements from the source dossier. The stems can be replaced by externally mixed stems by editing the approved EDL paths.
