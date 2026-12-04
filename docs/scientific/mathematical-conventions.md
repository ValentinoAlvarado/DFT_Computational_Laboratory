# Mathematical conventions

## DFT

The forward convention is X[k] = sum from n=0 to N-1 of x[n] exp(-j 2 pi k n / N). The default inverse convention includes 1/N. The package delegates normalization to NumPy and exposes its backward, ortho and forward modes explicitly.

The frequency grid is in hertz and uses the supplied sample rate. Centered order is a display convention; it does not change the transform.

## Spectral estimates

Density scaling uses |FFT(x w)|^2 divided by fs sum(w^2). Spectrum scaling uses |FFT(x w)|^2 divided by |sum(w)|^2. Real one-sided spectra double positive-frequency bins except DC and, for even FFT lengths, Nyquist.

Welch estimates average segment periodograms. Window convention, overlap, FFT length and detrending must be reported with results.

## Z-transform

The finite-sequence routine evaluates a finite Laurent sum at nonzero complex z. It does not establish convergence of an infinite series, identify an ROC, or perform symbolic inversion.

LTI coefficient arrays are interpreted in descending powers of z^-1: B(z) = b[0] + b[1] z^-1 + ... and A(z) = a[0] + a[1] z^-1 + .... The difference-equation filter assumes initial rest.

## Evidence and resolution

Synthetic demonstrations are S1. R2 requires verifiable source conditions and suitable accessible data. No R1 reproduction is claimed. Zero-padding increases the density of sampled frequency bins but does not extend the observation interval.
