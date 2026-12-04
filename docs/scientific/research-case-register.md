# Research case register

This register records candidates from the second NotebookLM audit. It is not a claim that the cited algorithms have been reproduced.

| Candidate | Domain / method | Current status | Evidence boundary |
|---|---|---|---|
| Naval power quality | DFT / ST-FFT; MAF-based adaptive THD estimation | Candidate for a later source-specific experiment | Synthetic reproduction is S1; raw ship measurements are not included in the cited PDF |
| Tokamak MSE | Off-bin spectral fitting and complex least squares | Candidate; source-specific fitter deferred | Synthetic tones are S1; DIII-D data access and protocol need verification |
| Bearing diagnostics | Quaternion spectral analysis | Research candidate; quaternion algebra and dataset need independent review | Synthetic is S1; test-bench records are not attached |
| SSVEP BCI | Zero-padded FFT features and CNN | Candidate using public BETA benchmark | Zero-padding densifies the grid; it does not improve physical observation-time resolution |
| One-bit PSD | Stochastic binary-sign quantization | Specialized DFT/PSD candidate | Synthetic source experiment is S1 |
| Optical RASM | FFT-based resampled angular spectrum | Candidate in computational optics | Synthetic numerical case; not a Z-transform application |
| Moving-average notch | FIR transfer function in z^-1 | Generic FIR primitive implemented | Current demo is S1 and is not the complete naval THD estimator |
| Direct-drive identification | Rational discrete LTI response fitting | Z-domain research candidate | R2 only after data, sampling and identification protocol are verified |
| NLSE split-step | Pseudo-spectral FFT | Reclassify under DFT/FFT and numerical PDEs | Not a Z-transform case |
| von Neumann stability | Spatial Fourier modes / amplification matrix | Reclassify under numerical stability | Not a Z-transform case |

Source identifiers carried from the NotebookLM audit include Terriche et al. (2022), DOI 10.1016/j.apenergy.2021.118151; Makowski & Victor (2021), DOI 10.1063/5.0043325; and Egole Rikam et al. (2022), DOI 10.1016/j.ymssp.2021.108656. Verify each primary paper and its datasets before implementing publication-specific claims.

No raw field datasets were identified as attached to the reviewed PDFs. A synthetic signal is not a measurement. A published parameter table alone does not make a reimplementation an R1 reproduction.
