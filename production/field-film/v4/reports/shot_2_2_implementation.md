# DFT-STUDIO — II/2.2 implementation report

## Source and objective

The authoritative V3 script passage is pages 6–7. It specifies a 28-second demonstration of Parseval: compare mean temporal energy under |f(t)|² with modal bars |c_n|²; both must agree when the orthonormal exponential basis is complete. The narration frames this as Bessel's inequality becoming equality for a complete basis.

## Mathematical implementation

ParsevalEnergyModel reuses the exact deterministic pedagogical S1 coefficient sequence already used in II/2.1. It converts the normalized Hilbert-basis coefficients a_n into Fourier-series coefficients c_n=a_n/sqrt(2*pi), so the convention is explicit:

(1/(2*pi)) integral[-pi,pi] |f(t)|² dt = sum_n |c_n|².

The periodic grid uses 4096 samples without duplicating the endpoint. The model provides full and truncated signals, energy density, modal energy, cumulative energy and residual energy. The numerical closure check runs before any frame is rendered. S1 is synthetic pedagogy, not measured research data.

## Cinematic implementation

The render uses the committed V5.1 SceneGraph and does not create another plotting/compositing system. Five synchronized viewports show: the identity, time-domain density and partial sums, spectral bars, cumulative captured energy against a fixed total, and residual energy. An asymmetric 3x2 MosaicLayout transitions to HeroWithInsetsLayout between 15 and 21 seconds. The number and arrangement of views follow the proof rather than a fixed text/image split.

## Performance and continuity

Numerical arrays are precomputed and stored using ArrayArtifactCache. Cache identity includes model parameters, renderer revision and source coefficient hashes. Fourteen 48-frame chunks are planned. Chunk outputs live in a fingerprint-specific directory, are validated with FFprobe and can be resumed without mixing outputs from a different renderer revision. The scene clock uses local frame time, while the recurring 41 Hz score begins at absolute film time 190 seconds to continue after II/2.1. The 880 Hz click at local second 24 is an editorial sound cue for the final equality, not a scientific measurement. No voiceover is synthesized or claimed.

## Current verification boundary

- Five isolated Parseval model tests passed under Python 3.13.5, NumPy 2.3.5 and pytest 9.0.2.
- Renderer Python syntax compilation passed in the isolated staging workspace.
- The repository-wide current-head test suite, Ruff and GitHub Actions still require verification.
- No MP4, contact sheet, FFprobe result, full decode, or ZIP package is claimed by this implementation report. Those become deliverables only after the renderer is run and all associated QA passes.


## Actual render execution — user workstation

The user executed the committed PowerShell launcher on Windows PowerShell 5.1 using the repository .venv (Python 3.13, NumPy 2.5.5, Pillow 13.0.0, Matplotlib 3.11.2).

Pre-render gates:
- Parseval model tests: 5 passed (0.24 s).
- Camera/transition package tests: 3 passed (0.40 s).
- Renderer archive restored and verified against SHA-256 ee512801d048a1f63decc6a370df93375809931d43ca75d44059d906f9becdd7.

Render:
- 14/14 chunks rendered, 0 resumed, two workers, 33.05 s.
- Cache fingerprint: ebfd48c0750675da92beb8965996583ddca09cac4b72bf904f4e8aa40b3d2d26.
- MP4 SHA-256: c28cf7e26e7cfddf8883669b07ff4f437bf54f1a96d496461faf71a92d625e39.
- H.264, 1920×1080, 24/1 fps, 672 frames, 28.000 s, 2,929,996 bytes.
- FFprobe: PASS. Full FFmpeg decode: PASS.
- Audio source WAV SHA-256: 7e6c52176ff718ebd4a5aec53a83c4c26427d397e86492ff9e49515134fc2bb4; AAC output stereo 48 kHz; measured dominant peak 44.0357 Hz in 20–500 Hz; RMS 0.2882; peak 0.6212.
- ZIP integrity: PASS. Package SHA-256: cddb4d662ff96874134cc3c699859f11ddc52a8b186cc1a5d46b5fd79595babd.
- Contact sheet generated at qa/shot_2_2/ACT_II_SHOT_2_2_ebfd48c07506_CONTACT_SHEET.jpg; SHA-256 4f9a8dc8c6196b9db98bfc34f5988775f7d0feb4a18c035172bba485b18a3c9.

## QA boundary and editorial status

This is a real, technically validated visual workprint. Human visual inspection is still pending because the contact sheet remains on the user's workstation and has not been attached for review. Do not mark visual approval or add II/2.2 to completed_shots until the contact sheet is checked for clipping, collisions, readability, scientific consistency and composition. The full repository test suite and GitHub Actions are not reported as green.
