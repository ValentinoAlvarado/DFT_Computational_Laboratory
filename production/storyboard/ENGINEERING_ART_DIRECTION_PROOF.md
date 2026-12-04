# DFT-STUDIO — Engineering Art-Direction Proof

**Purpose:** validate the visual language before rebuilding the Fourier pilot.  
**Duration:** 12 seconds per independent camera pass.  
**Delivery:** four separate 1920×1080 / 60 FPS picture streams plus a synchronized four-view master.

## Camera architecture

The proof is not a four-panel arrangement drawn by one camera. It renders four different Manim MovingCameraScene classes into four separate MP4 files. Each render starts from the same deterministic 12-second time base and uses the same frame rate. FFmpeg validates the streams and composes their corresponding frames with xstack.

| Pass | Independent camera | Mathematical content |
|---|---|---|
| A | ArtDirectionCoefficientCamera | Complex plane, coordinate axes, coefficient, modulus, argument and orthogonal projections |
| B | ArtDirectionRotationCamera | Positive and negative frequency vectors with a common time base, reference circles and rotation direction |
| C | ArtDirectionTrajectoryCamera | Original parametric Fourier contour, adaptive sampling, temporal gradient, active endpoint and exponentially decaying segmented trail |
| D | ArtDirectionReconstructionCamera | Original curve, truncated reconstruction, residual vector and orthogonal projection |

## Engineering graphic language

Semantic palette is fixed across the four streams: original signal in cold white, positive-frequency vectors in cyan, negative-frequency vectors in amber, coefficients in gold, reconstruction in teal, residual/error in technical magenta, and construction geometry in desaturated blue-grey.

Line weight, dash pattern and opacity reinforce colour semantics. The sharp geometric core, endpoint marker, halo and historical trail are separate elements. No random colour or geometry is generated per frame.

## Curve fidelity

The sampler evaluates the original finite Fourier polynomial and recursively subdivides parameter intervals until both conditions pass:

- midpoint chord deviation is no greater than 0.30 screen pixels;
- chord length is no greater than 7 screen pixels.

The rendered curve uses the resulting dense samples as connected short line segments. No spline is fitted, so the interpolation cannot silently replace the mathematical locus with a different curve. Trail segments use the same analytic parameterization and an exponential age law.

## Temporal contract

Every camera pass is exactly 12 seconds and 60 FPS. Positive and negative vectors share one normalized parameter; their angular speeds are +omega_0 and -omega_0. Camera moves do not alter the frequency relation or pause one harmonic independently.

The trail attenuation is based on alpha(age) = exp(-lambda * age), with age measured in seconds. The 4-up master is a composition of corresponding frame indices, not four unrelated clips.

## Acceptance gate

The automated gate checks Python quality, unit tests, compilation, pass resolution, frame rate, exact duration tolerance, absence of audio in this visual test, and successful 4-up composition. Human inspection must additionally check edge definition, projection geometry, gradient/decay, camera movement, legibility and continuity.

**A passing render is evidence of reproducibility, not automatic visual approval.** The complete proof and every independent camera pass must be inspected before the same graphic language is propagated to the 72-second pilot or the 49-minute film.
