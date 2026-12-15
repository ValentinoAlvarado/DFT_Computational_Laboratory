# DFT-STUDIO V4.4 — Final feature-film build

## Programme contract

- Target: 51:36 (3,096 s).
- Picture: 1920x1080, 60 fps, H.264/yuv420p.
- Master audio: stereo PCM WAV, 48 kHz, 24-bit.
- Scene/shot inventory: 6 acts, 12 scenes, 52 canonical Manim shots.
- Audio buses: 52 voiceover takes, continuous mathematical sonification, music, ambience and optional timecode-addressed foley.
- The final EDL owns every start time and duration. The PDF provides aggregate budgets, not approved per-shot timing.

## 1. Prepare source-derived assets and 52 picture renders

Run in Windows PowerShell from the repository root:

    .\production\scripts\build_v4_4_feature_film.ps1 -PrepareOnly

This renders the 52 Manim classes at 1080p60, verifies them with ffprobe, assembles an interim picture-only sequence, writes render_inventory.csv, and extracts the source-faithful narration text, shot metadata and estimated subtitle timing from the checksum-verified PDF.

The extraction creates text and timing estimates; it does not create voice recordings. The existing 6,414-versus-6,384 word discrepancy remains a release blocker.

The preparation command also renders 5 original mathematical demonstrations (48 seconds each, a provisional production allocation of the 240-second total budget) and 12 original mathematical scene bridges (10 seconds each). It validates their frame rate and duration and places them in outputs/v4_4_full_production/interludes. These durations are production design settings, not measured values asserted by the source PDF.

To reuse existing verified renders:

    .\production\scripts\build_v4_4_feature_film.ps1 -PrepareOnly -SkipRender

## 2. Record and place audio

Ingest 52 real or approved synthetic voiceover WAV files using the naming contract in production/audio/voiceover/README.md. Each take must be measured; the start time in the EDL is absolute programme time. Keep original and edited takes separate.

Provide these continuous full-duration stems:

- outputs/v4_4_sonification_full/V4_4_PARAMETRIC_SONIFICATION_MASTER.wav
- production/audio/music/music_master.wav
- production/audio/ambience/ambience_master.wav

Music and ambience must be 51:36, stereo, 48 kHz, 24-bit PCM WAV. The sonification master is generated from the approved EDL and retains the global phase-continuous S01-S12 mathematical carrier. Optional foley events are stored separately and positioned by programme timecode. Do not reset ambience or the complex carrier to silence at scene boundaries.

Create an approved Spanish subtitle file at:

    production/audio/voiceover/subtitles/v4_4_master.srt

The estimated SRT generated from word counts is not a final subtitle track; align final cues to the recorded voice and approved edit.

## 3. Complete the EDL

Copy:

    production/manifests/approved_edl_v4_4.example.json

to:

    production/manifests/approved_edl_v4_4.json

Fill programme_segments in actual playback order. The approved timeline must contain:

- 52 shot segments, in canonical shot order, totalling 2,736 seconds;
- demonstration segments totalling 240 seconds, each assigned to an exact scene and position;
- 12 transition segments of 10 seconds each, totalling 120 seconds;
- contiguous, non-overlapping, frame-aligned start/duration values at 60 fps;
- a picture file and picture-in point for every demonstration and transition segment. Shot picture files are resolved from the verified render inventory unless an explicit file is supplied.

Every shot segment references its shot_id and scene_id. All 52 voiceover records need a real file and measured absolute start time. The EDL must set approved to true only after the source discrepancy, timing, transitions and media placements have been reviewed.

The current 30-word difference in the extracted narration must be reconciled before locking the 2,736-second narration budget. Do not silently delete words, invent take durations, or time-stretch speech to force the target.

## 4. Validate and render the final MP4

Generate the continuous sonification master from the approved programme EDL:

    uv run python -m dft_studio.production.sonification_v4_4 --mode full --edl production/manifests/approved_edl_v4_4.json --out-dir outputs/v4_4_sonification_full

Preflight every asset without encoding:

    uv run python -m dft_studio.production.feature_film_v4_4 --edl production/manifests/approved_edl_v4_4.json --inventory outputs/v4_4_full_production/render_inventory.csv --validate-only

Build the complete feature:

    .\production\scripts\build_v4_4_feature_film.ps1 -SkipRender -SkipNarrationExtraction -SkipSonification -SkipInterludes

Expected outputs:

- outputs/v4_4_final/DFT_STUDIO_V4_4_picture_master.mp4
- outputs/v4_4_final/DFT_STUDIO_V4_4_audio_master.wav
- outputs/v4_4_final/DFT_STUDIO_V4_4_MASTER.mp4
- outputs/v4_4_final/feature_film_manifest.json

The assembler refuses to export if shot coverage, media durations, the 51:36 runtime, 48 kHz stereo stems, voiceover placement, subtitles or EDL budgets do not validate. It mixes voiceover, sonification, ducked music, ambience and optional foley, then muxes Spanish soft subtitles.

## Release gate

A successful command means technical assembly and machine checks passed. It does not replace human visual review of all 52 shots, scientific review of the final frames, critical listening, subtitle proofing, rights clearance for music/SFX, and final audio QC.


## Continuous procedural music and ambience

The full build creates two additional independent stems from the approved scene clock:

- `V4_4_MUSIC_MASTER.wav`: original harmonic score with smoothly changing scene roots and analytically integrated phase.
- `V4_4_AMBIENCE_MASTER.wav`: low-level inharmonic air-bed generated directly from absolute programme time.

Both are written in chunks as stereo PCM 48 kHz / 24-bit WAV for the complete 3,096-second programme. This is original sound design, not a transcription of measured physical quantities. The EDL points to these generated files by default; replace either path with an externally composed, length-matched stem when preferred.

The master PowerShell script generates them automatically after the mathematical sonification, unless `-SkipProceduralAudio` is passed.
