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
