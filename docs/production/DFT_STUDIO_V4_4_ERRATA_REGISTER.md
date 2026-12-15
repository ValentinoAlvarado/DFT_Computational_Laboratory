# DFT-STUDIO V4.4 — Errata Register

**Status:** Production correction record; the source PDF has not been replaced.

## M10.4 — Bibliographic attribution

The V4.4 PDF and its bibliography contain the attribution **“Ren, Wang & Burkholder (2019)”**. The NotebookLM source audit identifies the correct two-author attribution as **“Wang & Burkholder (2019)”**.

- **Required correction:** remove “Ren,” from the in-text attribution and bibliography entry.
- **Scope:** source PDF and bibliography metadata.
- **Current software disposition:** the Manim scene M104ComplexKSpaceBayesianReconstruction does not print the erroneous three-author citation on screen.
- **Status:** source-document correction pending. Do not invent or alter the article title, venue, DOI, or remaining metadata without checking the original source record.

## M10.5 — Bistatic vertical-wavenumber expression

The V4.4 PDF prints the second square-root argument without the subtraction before \(k_y^2\). The corrected expression is:

\[
\hat{k}_z =
\sqrt{k^2-k_{xt}^2}
+
\sqrt{k^2-k_{xr}^2-k_y^2}.
\]

- **Required correction:** restore the missing minus sign before \(k_y^2\).
- **Current software disposition:** M105MimoSarTerahertzImaging displays the corrected expression; mimo_sar_vertical_wavenumber evaluates the same two-root model.
- **Regression control:** tests/test_v4_4_manim_mathtex.py checks the visible equation, and tests/test_v4_4_models.py checks its numerical evaluation.
- **Status:** corrected in the V4.4 Manim source; source-PDF correction pending.

## Release rule

This register is not a replacement for a corrected, re-exported V4.4 PDF. Before final publication, reconcile the PDF, bibliography, on-screen equations, figure notes, and source register, then archive the corrected source version and its checksum.
