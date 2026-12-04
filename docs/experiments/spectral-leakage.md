# Experiment EXP-DFT-001 — Off-bin spectral leakage

## Objective

Demonstrate how a sinusoid whose frequency is not an integer DFT-bin multiple distributes energy across bins under finite rectangular observation, and compare that display with a Hann-windowed record.

## Method

Generate a cosine with bin index k + alpha, where alpha is nonzero. Compute the rFFT of the finite record with a rectangular window, with a Hann window, and with zero-padding.

## Controlled inputs

Sample rate, record length, fractional bin offset and zero-padding factor are user-controlled demonstration inputs. The generated waveform is synthetic.

## Required interpretation

The observation time is N/fs. The original DFT bin spacing is fs/N. The zero-padded grid spacing is fs/M, where M is the padded transform length. Padding samples the same finite-record spectrum more densely; it does not increase the information contained in the record or extend observation time.

## Evidence

S1 — synthetic demonstration. Not a paper reproduction or physical measurement.
