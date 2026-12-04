# Experiment EXP-Z-001 — Moving-average FIR cascade

## Objective

Inspect the coefficients and unit-circle frequency response of a cascade of causal moving-average FIR stages.

## Model

A length-L stage has b[n] = 1/L for n = 0,...,L-1 and B(z) = (1/L)(1-z^-L)/(1-z^-1), with removable singularities interpreted by continuity. A cascade is the convolution of the stage coefficient sequences and the product of their transfer functions.

## Outputs

The experiment returns the combined numerator coefficients, response over 0 <= omega <= pi and a concatenated list of each stage's nontrivial unit-circle zeros. Coincident zeros across stages may therefore occur more than once.

## Scope and evidence

S1 — generic synthetic FIR demonstration. This is not the complete Terriche et al. adaptive L-TPAS / THD estimator. It does not implement adaptive frequency tracking, quadrature demodulation, true-RMS processing or publication-specific transient claims.
