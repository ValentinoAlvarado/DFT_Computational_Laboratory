# GPU compute policy

## Production invariant

DFT-STUDIO selects CUDA by default through `DFT_STUDIO_DEVICE=cuda`. A missing
CUDA runtime is a hard error; numerical code must not silently fall back to CPU.
Use `DFT_STUDIO_DEVICE=cpu` only for CPU-only CI, reference runs, and explicit
diagnostics.

Install the Windows CUDA 12.8 runtime in the existing project environment:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements\gpu-cu128.txt
python -m scripts.cinema.probe_render_environment
```

## Compute / graphics separation

- PyTorch CUDA: array-heavy numerical kernels, DFT/FFT, complex fields, SO(4)
  embeddings and projections, fractal fields, batched geometry and signal analysis.
- OpenGL renderer: Manim scene rasterization and GPU drawing.
- CPU by design: Python orchestration, filesystem/network I/O, SymPy symbolic
  manipulation, TeX/dvisvgm, ContourPy's current isoline extraction, and
  FFmpeg/libx264 unless a separately validated hardware encoder is selected.

Manim's OpenGL backend does not move NumPy/SciPy computations to CUDA. These
are separate execution paths and both must be configured and reported.

## Precision and validation

Scientific array kernels use float64/complex128 unless an individual algorithm
has a documented precision budget and test evidence for a lower precision.
CUDA output is copied to NumPy only at API boundaries required by Manim,
Matplotlib/ContourPy, serialization, or existing public interfaces.

Every migrated kernel must retain a CPU reference test and run the same
mathematical invariants in CUDA mode on a CUDA-capable workstation. CI's
CPU-only runner sets `DFT_STUDIO_DEVICE=cpu`; this is an explicit test override,
not the production default.

## Current rollout

The central strict device policy is in `src/dft_studio/accelerators/gpu.py`.
The primary rendering path and core numerical modules are being migrated in
stages; do not mark the entire repository CUDA-complete until the accelerator
audit covers every numerical module and a full GPU render has been observed.

## CUDA-enabled numerical modules

The following numerical paths now use the shared device policy and execute
their tensor kernels on CUDA by default:

- Fourier DFT/IDFT, DFT matrices, frequency bins, periodograms and batched Welch PSD.
- Fourier contour spectra, partial-sum reconstruction, contour RMSE and spectral tail metrics.
- Finite Z-transforms, finite Laurent models, LTI frequency responses and difference-equation filters.
- Complex-plane grids, polynomial evaluation/root extraction, domain coloring and phase gradients.
- Time-dependent complex-field frames: DFT/Z evaluation, SO(4) Givens rotations, projections, Julia escape textures and RGBA shading.
- Bessel projections, Dirichlet/Fourier/Gibbs/Parseval models, phasors and time-law interpolation.
- Regular-homotopy primitives: sphere parameterizations, corrugations, immersion diagnostics and Gauss-map degree.
- Fourier curve reconstruction/analysis and drawing-contour resampling, FFT fitting, distance and error kernels.

Public interfaces continue to return NumPy arrays where existing renderers,
tests and serialized contracts require them. The conversion happens after the
tensor computation; it does not mean the numerical kernel ran on the CPU.

## Explicit CPU boundaries

Not every line of a scientific-cinema repository is a GPU kernel. The current
CPU boundaries are deliberate and visible:

- Arbitrary user-supplied Python/NumPy callbacks in complex-field sampling and
  periodic-curve source evaluation.
- SciPy complex special functions and the current Sobol point generator.
- Exact SymPy symbolic expressions/residue proofs.
- ContourPy isoline extraction and OpenCV raster contour extraction.
- Manim scene orchestration, Python control flow, file/network I/O, JSON/SVG
  serialization, TeX/dvisvgm, and FFmpeg/libx264 encoding.
- Small static constants, validation and metadata handling.

Manim drawing uses the separately selected OpenGL renderer. CUDA accelerates
numerical tensor kernels; it does not replace OpenGL or automatically convert
SciPy, SymPy, ContourPy, OpenCV, TeX or FFmpeg operations.

## Local hardware verification

After pulling the branch and installing the pinned runtime, execute:

```powershell
$env:DFT_STUDIO_DEVICE = "cuda"
python scripts/cinema/verify_cuda_acceleration.py
```

The verifier performs a CUDA DFT/IDFT round-trip, a batched Welch PSD, a
time-dependent complex 4D projection and invariant checks. It reports the
selected GPU, CUDA/PyTorch versions, timing, peak allocated device memory and
maximum numerical errors. A successful package import alone is not accepted as
proof of GPU execution.

## Remaining rollout gate

The repository is not labelled “every Python instruction runs on GPU”.
A module is considered GPU-migrated only when its numerical tensor operations
use the shared device selector and preserve their CPU-reference mathematical
tests. CPU-only callback/native-library stages must remain documented. The
final workstation gate is a passing CUDA verification report and a complete
OpenGL preview render on the target NVIDIA device.

## Additional CUDA-enabled cinema modules

- `cinema.complex_color`: complex phase/magnitude normalization and HSV-to-RGB conversion.
- `cinema.field_geometry`: camera-space projection, depth/visibility and diverging field palettes.
- `cinema.camera`: keyframe interpolation and smoothstep pose evaluation.
- `cinema.transitions`: exponential Laplace-to-Z mapping.
- `experiments.spectral_leakage`: synthetic signal, windows, zero-padded FFT and frequency grids.

CPU-only visual boundaries include Pillow rasterization/compositing, adaptive curve
sampling driven by arbitrary Python callbacks, TeX/SVG/JSON serialization, and
render-farm/file orchestration.
