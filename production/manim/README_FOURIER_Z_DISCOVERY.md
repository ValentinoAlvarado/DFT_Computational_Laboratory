# Fourier / Z-transform discovery film

This production implements the twelve-scene NotebookLM screenplay in
`scenes/fourier_z_discovery.py`. The screenplay is the narrative and scientific
specification; the machine-readable scene register and explicit limitations are
recorded in `production/manifests/fourier_z_discovery.json`.

## Local preview

Run from the repository root in the project virtual environment:

```powershell
.\scripts\cinema\render_fourier_z_discovery.ps1 -Preview -Scene S01NautilusContour
.\scripts\cinema\render_fourier_z_discovery.ps1 -Preview -Scene S03CauchyLaurentResidues
.\scripts\cinema\render_fourier_z_discovery.ps1 -Preview -Scene S05MobiusDPSS
```

Render all twelve shortened previews:

```powershell
.\scripts\cinema\render_fourier_z_discovery.ps1 -Preview
```

Render the full 1080p60 sequence only after the preview and mathematical review:

```powershell
.\scripts\cinema\render_fourier_z_discovery.ps1
```

A single class can be selected with `-Scene`. The default device is CUDA;
`-Device cpu` is reserved for an intentional reference render or CI.

## Compute and render boundary

PyTorch executes the DFT/IDFT, unitary DFT matrix construction, DPSS prolate
eigenspectrum, complex-domain arithmetic, MAF frequency response, graph
eigenspectrum, k-space FFT/SVD and Stokes trajectory on the configured device.
Manim Cairo renders vector objects, surfaces, images and camera motion. Cairo is
not a CUDA renderer.

## Review policy

The PowerShell pipeline first runs `discovery_numerical_audit()`, then renders
the selected scenes and invokes the existing FFmpeg/ffprobe metadata and frame
extraction QA. That QA verifies the video container and sample extraction only.
It does not certify mathematics, continuity, composition, aliasing, scientific
validity or artistic approval. Review each MP4 and its `*-qa/contact_sheet.jpg`
manually.

The script does not silently fabricate missing empirical inputs. In particular:

- The Nautilus asset is a 2-D outer contour, not a 3-D shell reconstruction.
- The GEM/SEM curves and von Neumann amplification marker are schematic where
  the screenplay does not provide the paper's numerical operator or data.
- The directed graph is a Jordan-chain/cycle-closure model, not the geographic
  Midtown Manhattan network.
- The k-space object is a synthetic nine-scatterer phantom, not patient fMRI,
  SAR, CDI or measured optical data.
- The Stokes-sphere animation is a deterministic complex-pair demonstration,
  not a full quaternion FFT implementation or the cited FBG data.
- Five Drude spectral zones are not a five-dimensional Euclidean embedding.
  The screenplay does not specify a mathematically grounded R^5 embedding.

The screenplay's listed scene durations sum to 39:20, while its stated total is
39:30. Individual scene durations are preserved; the ten-second discrepancy is
not silently filled.
