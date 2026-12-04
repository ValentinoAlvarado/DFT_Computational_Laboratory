# Primary-source verification log — DFT-STUDIO

**Audit date:** 2026-12-04  
**Scope:** targeted verification of storyboard planes P27–P29.  
**Rule:** this log supplements, but does not overwrite, the NotebookLM storyboard transcription. Corrections are explicit so the original proposal remains auditable.

## P27 — EEG / BETA:SSVEP

**Primary source:** Gao et al. (2022), *A Zero-Padding Frequency Domain Convolutional Neural Network for SSVEP Classification*, DOI [10.3389/fnhum.2022.815163](https://doi.org/10.3389/fnhum.2022.815163). [Publisher full text](https://www.frontiersin.org/articles/10.3389/fnhum.2022.815163/full).

Verified in Sections 2.2.1 and 2.3.1, the feature extraction/results section, Table 2 and Figure 6:

- BETA contains 70 subjects and 40 targets. The method's BETA data are downsampled to 250 Hz.
- The model uses nine electrodes and a feature map of \(80\times9\).
- At a 1.0 s time window, the reported mean classification accuracy is 89.99% and the paper's narrative gives ITR 167.36 bit/min.
- Figure 6 is the confusion matrix from one of the ten-fold cross-validation folds, not a pooled ten-fold aggregate.

**Presentation restrictions:** the article body writes bit/min, whereas the table column header uses bpm; preserve the publication's unit notation explicitly. The 80×9 tensor is a model feature input, not a raw EEG array. Zero-padding samples the spectrum more densely but does not add observation time or new measured information.

**Evidence status:** [A] for the dataset/method/results stated above. Reproduction class remains not_assessed: no BETA files were downloaded or run in this implementation.

## P28 — Vehicle road-spectrum identification

**Primary source:** Qiu & Jettanasen (2026), *A Method for Road Spectrum Identification in Real-Vehicle Tests by Fusing Time-Frequency Domain Features*, *Computation* 14(2), 36, DOI [10.3390/computation14020036](https://doi.org/10.3390/computation14020036). [Publisher full text](https://www.mdpi.com/2079-3197/14/2/36).

Verified in Eqs. (16)–(17), Sections 4.1, 4.3 and 6, Tables 6–7 and the Data Availability Statement:

- The real-vehicle acceleration test used 512 Hz sampling and 20 km/h.
- The simulation for PSD comparison used the same 512 Hz and a 60 s interval.
- Three levels of db4 decomposition yield a low-frequency approximation band of 0–32 Hz, covering the stated 0–26.7 Hz target band.
- Surrogate optimization: 30 Latin-hypercube initial samples (10 times three design variables), radial-basis-function surrogate, 200 iterations, maximum 500 function evaluations, tolerance \(10^{-4}\). The article reports about 12 s per 60 s simulation and about 40 min for the optimization run.
- Table 6: \(G_a=0\), \(G_s=32\times10^{-6}\,\mathrm{m/cycle}\), \(G_e=0.8819\times10^{-6}\,\mathrm{m^3/cycle}\).
- Table 7: RMS-acceleration relative errors are +1.15% (unsprung) and −7.39% (sprung); the dominant-frequency error is −14.97%.

### Mandatory equation correction

The article's Eq. (17) states the road PSD amplitude relation as

\[
G_q(f)=\frac{2}{T}|X_g(f)|^2,
\]

where \(T\) is the total sampling time. The NotebookLM storyboard transcribes \(1/T\); that is missing a factor of two under the article's stated convention. Do not animate the uncorrected coefficient.

### Mandatory metric qualification

The storyboard's broad phrase “error RMS <15%” is too broad. It applies only to selected core quantities: sprung/unsprung RMS acceleration and dominant frequency. Table 7 also reports much larger discrepancies, including −38.14% for a peak acceleration and +53.95% for the sprung-mass maximum PSD. The film must show the selected metric names beside their values and must not imply that every feature is within 15%.

The Data Availability Statement says the original contributions are included in the article and further inquiries can be directed to the corresponding author. Do not claim that the raw binary field acceleration files are an open downloadable dataset. The film must distinguish measured sprung/unsprung vehicle acceleration from the road profile reconstructed from the identified PSD by IFFT.

**Evidence status:** [A] for the paper's published equations, conditions and reported table values. Reproduction class remains not_assessed; no raw acceleration records or optimization run are included here.

## P29 — Frequency-domain control for semi-active MR suspension

**Primary source:** Wang, Guo & Pan (2026), *A novel frequency-domain control strategy for semi-active suspensions with reduced hardware demands*, *Mechanical Systems and Signal Processing* 242, article 113600, DOI [10.1016/j.ymssp.2025.113600](https://doi.org/10.1016/j.ymssp.2025.113600). [Publisher article page](https://www.sciencedirect.com/science/article/pii/S0888327025013019).

Verified in Section 4.2 (controller implementation), Section 6.1 (experimental configuration) and Table 5:

- Sensor sampling is \(f_0=100\,\mathrm{Hz}\).
- The controller damping-update frequency is compared at 100, 10 and 1 Hz.
- STFT uses a 10 s stored acceleration history, a 2 s Hamming window and zero overlap; stated frequency resolution is 0.39 Hz.
- \(f_s=1.64\,\mathrm{Hz}\) and \(\omega_s=10.31\,\mathrm{rad/s}\) in the experimental configuration are the suspension's natural frequency, not the sensor sampling frequency.
- The MR damper is driven over 0–0.5 A, and the reported minimum/maximum damping are approximately 2000–4000 N/(m/s).
- At 1 Hz controller execution, the article reports improvements of at least 31.6% in sprung-mass acceleration (SMA), 46.3% in suspension working space (SWS) and 20.7% in dynamic tire deformation (DTD) over the five classical semi-active strategies.

**Mandatory storyboard correction:** label the quantities separately as \(f_0=100\,\mathrm{Hz}\) (sensor sampling), \(f_n=1.64\,\mathrm{Hz}\) and \(\omega_n=10.31\,\mathrm{rad/s}\) (suspension natural frequency), and \(f_c=1\,\mathrm{Hz}\) (controller update in the low-rate experiment). Do not use one generic \(f_s\) label for all three.

**Evidence status:** [A] for the published controller/STFT settings and reported experimental configuration/results. Reproduction class remains not_assessed; raw test files were not downloaded.

## Open audit queue

This verification pass does not certify P22–P26 or P30–P41. In particular, the following storyboard claims remain blocked from production until their respective primary sources are checked:

- QFT/Stokes normalization, machine currents and diagnostic metrics (P24).
- FBG sampling, operating point and generator-state attribution (P25).
- Naval MAF timing/frequency mapping and transient claims (P22).
- DPSS eigenvalues and transition counts for the chosen \(N,W\), calculated in SciPy rather than copied as decorative constants (P16–P17).
- The Z-plane examples' exact poles, reduced transfer functions and ROCs (P18–P21).
- BGRAPPA residuals and the scope of any alias suppression claim (P30).
- NLSE scheme stability (P35); no unconditional-stability statement is approved without a proof for the exact discretization.
- MIMO-SAR, FBP, CDI, RASM, TDSE, Maxwell–Drude, von Neumann and directed-graph claims (P31–P39).
- The convention-dependent time-frequency uncertainty bound and CDI conditioning law (P40).

The original NotebookLM storyboard is preserved separately in production/storyboard/DFT_STUDIO_49MIN_41_PLANES.md; corrections must remain visible in this log and in figure-specific traceability metadata.
