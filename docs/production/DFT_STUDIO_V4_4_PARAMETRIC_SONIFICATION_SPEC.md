# DFT-STUDIO V4.4 — Parametric Mathematical Sonification

## Design correction

The previous twelve generic transition effects are superseded. Sound is now treated as a time-varying mathematical signal coupled to the visual variables in the score, not as decorative ambience.

## Complex-exponential carrier

The continuous carrier follows:

    z(t) = A(t) exp(j phi(t))
    f_hz(t) = 20 * (20000 / 20) ^ u(t)
    omega_rad_s(t) = 2*pi*f_hz(t)
    phi(t) = phi_0 + 2*pi*integral_0^t f_hz(tau) d tau

`f_hz` is always in cycles per second (Hz); `omega_rad_s` is angular frequency in radians per second. Phase is integrated from the instantaneous frequency. The main carrier sweeps once, continuously and logarithmically, from 20 Hz at the beginning of S01 to 20 kHz at the end of S12.

Audio is rendered at 48 kHz / 24-bit / stereo. Its 24 kHz Nyquist limit leaves a 4 kHz guard band above the 20 kHz sweep ceiling.

## Complex signal to stereo

    mid = Re(z)
    side = 0.15 * Im(z)
    left = mid + side
    right = mid - side

The imaginary component contributes phase-related stereo width. A mono fold-down retains the real component because the side channel cancels in the sum.

## Parameterization by scene

| Scene | Visual/mathematical source | Audible parameterization |
|---|---|---|
| S01 | Heat equation, Fourier-sine coefficients, Gibbs | Mode amplitudes decay as `exp(-alpha*n^2*u)`; mode index selects log-audible partials. |
| S02 | Complex Fourier coefficients, Hilbert projection, Parseval, phasor chain and ellipse condition | Paired +k/-k phasors begin as a degenerate segment and open into an ellipse as their magnitudes become unequal; signed mode and phase control rotation. Numeric gains/phases are audio-mapping controls, not measured c_k values. |
| S03 | Gaussian transform, Plancherel, LTI eigenfunction | Gaussian spectral envelope controls gain; `H(j omega)` controls response magnitude and phase. |
| S04 | Laurent poles, residues, SEM/GEM resonance | Pole frequencies are specified in Hz; Q controls bandwidth; residues control magnitude and phase. |
| S05 | Sampling comb, Nyquist-Shannon, aliasing, quantization | Input sweep is folded at `fs=10000 Hz`; the 7 kHz complex exponential aliases to −3 kHz, while its real cosine is indistinguishable from +3 kHz. Their complex phases are coherent at sample instants. |
| S06 | DFT bins, unitary matrix, FFT butterfly, windows, DPSS | Bin index maps to log-frequency; coefficient magnitude/argument and window concentration control partials. |
| S07 | Contour arc length, Frenet frame, curvature | Arc length drives progress; curvature modulates gain; tangent angle modulates phase. |
| S08 | Bode, FIR/IIR response, ROC and pole-zero structure | Actual complex FIR/IIR responses at `Omega=2*pi*f_hz/Fs` control gain and phase. |
| S09 | 60 Hz power-system example, harmonics and Stokes parameters | 60 Hz and selected harmonics remain literal Hz; Stokes parameters control energy and quadrature. This is a reference signal, not measured plant data. |
| S10 | EEG/SSVEP, one-bit crossings, k-space | EEG 8–40 Hz is explicitly transposed in order to 20 Hz–20 kHz; threshold-crossing density and k-space phase modulate the sound. |
| S11 | NLSE/TDSE, dispersion, Drude and wave propagation | Dispersion relation and wavepacket envelope control frequency trajectory, gain and phase. |
| S12 | Gabor-Heisenberg uncertainty and concentration | Gabor center frequency follows the global sweep; time/frequency widths control the envelope and spectral concentration. |

Full formulas, source pages and numeric data are machine-readable in `production/audio/sonification_profiles_v4_4.json`. A separate `sonification_normalization` block identifies audio-only gains, phase offsets, normalized coordinate ranges and placeholder window sizes; these must never be cited as measurements from the PDF.

## Physical Hz versus perceptual transposition

When the visual variable is already a physical or signal frequency in Hz (for example the 60 Hz electrical fundamental or the 7 kHz sampling example), that value is preserved literally. When the visual variable is dimensionless, geometric, spatial, or a rate outside the audible band (for example curvature, EEG band position, wavenumber, or Fourier-bin index), it is monotonically mapped to the audible band. The mapping preserves ordering and progression; the resulting audible Hz must not be misreported as the original physical quantity.

## Generation

Preview all 12 scenes (10 seconds each, with one continuous 120-second sweep):

    uv run python -m dft_studio.production.sonification_v4_4 --mode preview --out-dir outputs/v4_4_sonification_preview

Generate a draft full-duration bed using the current per-shot narration estimates:

    uv run python -m dft_studio.production.sonification_v4_4 --mode full --out-dir outputs/v4_4_sonification_full

Full mode provisionally distributes the global 240-second demonstration budget as 20 seconds per scene and the 120-second transition budget as 10 seconds per scene. This is an explicit engineering placeholder, not an approved creative allocation. The current word-count discrepancy makes the draft runtime 51:48.857 rather than the official 51:36.

## Outputs and scope

- `S01_parametric.wav` through `S12_parametric.wav`: scene stems with globally continuous frequency sweep.
- `V4_4_PARAMETRIC_SONIFICATION_MASTER.wav`: concatenated sonification bed.
- `sonification_manifest.json`: frequencies, sample format, scene durations and shot-to-scene mapping.

The master is a mathematical sound-design stem, not narration, music, or a final mix. Voice is recorded separately. It replaces the old generic 12 x 10-second effects as the primary sound-design concept; do not layer those old generic effects over these stems by default.


## Source traceability and provisional constants

Every shot mapping in `sonification_manifest.json` must be joined by `shot_id` to the PDF extraction manifest. It carries the source page, the PDF's visual/camera direction and the PDF's verified equation/data field. This gives the audio mapping an explicit link to the actual visual material rather than only to a scene title.

The twelve profiles carry `parameter_provenance`. Several numeric values in the first implementation (resonance centers/Q values in S04, FIR/IIR coefficients in S08, illustrative Stokes modulation in S09, normalized dispersion constants in S11 and the Gabor window range in S12) are **provisional sonification parameters**, not claimed measurements from the PDF. They must be replaced or confirmed against the exact figure/equation/data and recorded in the profile before final approval. Do not present mapped or illustrative Hz as measured source frequencies.

## Continuous S01-S12 boundary behaviour

The complex carrier's integrated phase is evaluated against absolute programme time. For the M5.2 example, the complex alias sign is negative: (e^{j2\pi 7000n/10000}=e^{-j2\pi 3000n/10000}); the real cosine sequence is the same as a 3 kHz cosine. At each 50 ms scene boundary the scene-specific modulation returns smoothly to the same global carrier, rather than fading to silence and restarting. Only the beginning and end of the complete programme receive a programme-level fade. The tests assert this boundary condition.

## Sub-audio variables and quantization transparency

Physical rates below the nominal audible threshold (for example 12 Hz SSVEP, 1.64 Hz vehicle-body resonance, and 10–15 Hz unsprung-mass modes) modulate the audible carrier envelope. Their rates remain in the physical equations and are heard as sidebands/tremolo around an audible carrier; they are not emitted as low-frequency pure tones.

M5.3 provides the symbolic quantization equations (\Delta=V_{FSR}/2^B), (P_e=\Delta^2/12) and (SQNR\approx6.02B+1.76\,\mathrm{dB}). The source does not specify (B) or (V_{FSR}), so the sonification does not invent a quantization-noise floor or bit-depth sound.


## Full-programme audio integration — 51:36 target

The edit is one continuous 3,096-second programme, not twelve isolated sound effects. All stems share one programme timebase and are addressed by shot ID and EDL timecode.

### Dedicated stems

1. **Voiceover:** 52 independent shot-level WAV takes, from \`M1_1.wav\` through \`M12_3.wav\`. The PDF narration text is a script, not a recording. Each take must be recorded or ingested, measured, checked for clipping, true peak and loudness, aligned to picture, and linked to cue-level subtitles. Text-derived duration is never accepted as actual recording duration.
2. **Mathematical sonification:** retain S01-S12 parametric profiles and globally integrated carrier phase. Source scientific quantities remain distinct from perceptual transposition and sound-design gains.
3. **Music and ambience:** dedicated continuous stereo stems, with automation and crossfades at scene changes. Do not inject silence or restart the carrier at boundaries.
4. **Foley and technical effects:** discrete events linked to \`shot_id\` and programme timecode, routed to their own bus.
5. **Master:** voiceover, sonification, music, ambience, foley and transition bus combined with timecode-based gain, EQ, pan and ducking automation.

### Runtime and acceptance gates

- \`51:36\` (3,096 seconds) is the official target, not a measured completed duration.
- Reconcile the 6,414-versus-6,384 word discrepancy against the source PDF and approved edit. Do not silently delete, add or time-stretch narration to force the target.
- Keep the 240-second demonstration budget unallocated until assigned to exact shot IDs in the approved EDL.
- Keep 12 x 10-second transitions provisional until their actual placement and design are approved.
- Validate every source WAV, decoded duration, sample continuity, clipping/true peak, loudness, subtitle alignment, picture sync and final \`ffprobe\` duration.
- Deliver a 48 kHz / 24-bit stereo WAV master, isolated stems, EDL/manifest, QC report and picture-synchronized review encode.

A 120-second sonification preview proves neither a complete 51:36 soundtrack nor picture lock. Existing \`--mode full\` generation is a provisional sound-design-bed render; it is not narration or the finished film mix.
