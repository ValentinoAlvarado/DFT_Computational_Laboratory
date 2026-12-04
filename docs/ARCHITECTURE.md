# DFT-STUDIO architecture

## Current boundary

The current increment is a numerical foundation for DFT and discrete-time LTI/Z-transform work, source-traceable experiments, and draft Manim production. It is not a general physics simulator, web service or SaaS.

## Responsibilities

- src/dft_studio/signals/fourier: finite DFT operations and spectral estimators.
- src/dft_studio/signals/z_transform: finite-sequence Z evaluation and causal LTI operations in z^-1 coefficient form.
- src/dft_studio/experiments: deterministic, explicitly labelled synthetic experiment runners.
- tests: numerical invariants, edge cases and API behaviour.
- docs/scientific: conventions, evidence status and case-study boundaries.
- production/manim: scene code only. Numerical calculations remain in the package.

## Scientific authority

Definitions, notation, algorithms, physical interpretations and publication claims must be checked against the research corpus and primary sources. The second NotebookLM audit is a candidate specification, not blanket validation of every formula it reports.

## Deferred

Symbolic inverse Z-transform, automatic ROC inference, general IIR design, the publication-specific naval THD estimator, the Tokamak MSE fitting routine, quaternion spectral processing, case-specific dataset reproduction and final film renders are not implemented. They require source-level equation review and independent validation.

## Design rules

Keep normalization, units and frequency conventions explicit. Do not infer an ROC from finite numeric evaluation. Do not treat zero-padding as extra observation time. Do not classify synthetic signals as experimental data. Add modules only for validated requirements.
