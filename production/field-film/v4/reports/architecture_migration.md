# DFT-STUDIO V5 architecture migration checkpoint

## Why this migration exists

The first approved shots were built with long shot-specific scripts. That is suitable for a prototype but not for a 41–49 minute technical film with multiple mathematical domains, rendering engines and transitions. The production is being moved incrementally to typed, composable POO services.

## Implemented source packages

### Mathematical domain

- `ComplexPlaneGrid`: typed rectangular sampling of a complex domain.
- `ComplexPolynomial`: polynomial evaluation and roots in C.
- `FiniteZTransform`: finite bilateral Laurent polynomial with explicit ROC membership, including the singularity at z=0.
- `ConjugateFourierPair`: real cosine/sine harmonic represented by positive and negative complex phasors.
- `FiniteFourierSeries`: real series composed from those pairs, including an odd-harmonic square-wave partial sum.

### Cinematic engine

- Protocol contracts for mathematical models, complex fields, simulations, visual layers, camera rigs, transitions, audio motifs, render backends and validation rules.
- Abstract `BaseShot` and `BaseTransition`.
- Typed frame/shot/time/rectangle values.
- `ComplexFieldColorMapper`: wrapped phase hue and fixed-scale modulus separated.
- `CollisionEngine`: measured safe-area placement with explicit failure on collisions.
- `KeyframedCameraRig`: camera sampling on absolute timeline time.
- `LaplaceToZMap`: exact exponential mapping z=exp(s Ts).
- `FrequencySignature`: continuous absolute-time oscillator phase, fixed gain and harmonic partials, with optional sinusoidal FM.
- `MathematicalGutter` and `FrameCompositor`: reusable STIX/TeX composition and layout checks.
- `CinematicTimeline`: validates gaps, overlaps, frame-rate consistency and shot lookup.
- `CompositionalShotRenderer`: dependency-injected render backend and output-frame contract.

## Pilot migration: Act I / Shot 1.2

The Python source now consumes `ConjugateFourierPair` for the positive/negative phasor geometry, `FiniteFourierSeries` for the odd-harmonic reconstruction, `FrequencySignature` for the recurring FM sound bed, and the shared typography/composition classes.

**Important:** the existing 30-second MP4 is still the previously approved workprint. It has not been re-rendered after this source migration. A new render and visual/audio equivalence QA remain mandatory before the migrated renderer is treated as fully validated.

## CI and QA state

A dedicated GitHub Actions workflow runs the focused tests, Ruff on the engine packages, and bytecode compilation. An earlier CI attempt reported failures. Its log endpoint was unavailable, so no claim of passing tests is made here. The workflow now preserves a verbose test log as an artifact on subsequent runs.

## Next work

1. Obtain a fresh CI result for the current branch head.
2. Correct any engine/test/lint defects.
3. Re-render Shot 1.2 from the migrated source and compare the result to the approved workprint.
4. Build Shot 1.3 (Dirichlet conditions and pointwise convergence) using the same engine.
5. Continue chronologically through the script, adding transitions only when their mathematical mapping is explicit and validated.
