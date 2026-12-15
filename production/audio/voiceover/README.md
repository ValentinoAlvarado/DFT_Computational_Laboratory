# DFT-STUDIO V4.4 — Voiceover asset contract

## Scope

The final programme target is 51:36 (3,096 s). This directory contains the ingest contract for 52 individual voice tracks, one per shot ID. A narration transcript or a word-count estimate is not an audio asset.

## Naming and media

Use the canonical pattern \`M1_1.wav\` ... \`M12_3.wav\`, preserving the shot IDs in the edit metadata. Record or convert source takes to PCM WAV, 48 kHz, 24-bit, mono. Keep the original take immutable. Do not normalize, denoise or time-stretch the only copy of the original.

## Required sidecar metadata

For each take record:
- \`shot_id\`, \`scene_id\`, source script revision and speaker/take identifier;
- actual duration measured from decoded media;
- sample rate, bit depth, channel count, codec and SHA-256;
- integrated loudness, true peak, peak sample and clipping/decode status;
- subtitle cue range and approved picture in/out timecodes;
- edit notes for breaths, pickups, room tone and any retakes.

## Ingest gates

Reject files that are missing, zero-length, undecodable, have the wrong channel/sample format, contain NaN/Inf after decode, or fail the project's approved loudness/true-peak limits. The exact loudness target and true-peak ceiling must be chosen by the mix engineer and recorded in the QC report; this contract does not invent them.

No voiceover file is marked RECORDED until the corresponding WAV exists and passes the ingest checks. No master is locked until all 52 takes, the approved edit decision list, all other stems, and the full-duration picture are reconciled.

## Stem layout

- \`voiceover/original/\`: immutable source takes;
- \`voiceover/edited/\`: edited shot-level takes;
- \`voiceover/qc/\`: machine-readable measurements and human review;
- \`voiceover/subtitles/\`: cue-level SRT/VTT generated from approved edit timing.

Music, ambience, foley, mathematical sonification and transitions remain independent stems. Mix them on the programme timeline; do not bake them into individual voiceover takes.
