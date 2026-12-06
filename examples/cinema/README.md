# Multi-view composition example

The example builds four concurrent analytical views: a waveform with quadrature, Fourier magnitude bars, a complex-plane trajectory and truncation error.

From the repository root:

```powershell
$env:PYTHONPATH = "src;examples/cinema"
python examples/cinema/multiview_fourier_dashboard.py --preset grid
python examples/cinema/multiview_fourier_dashboard.py --preset hero
python examples/cinema/benchmark_multiview_render.py --frames 120
```

The benchmark writes measured throughput, mean frame time and p95 frame time for the current workstation. It does not assume a fixed speedup; compare identical hardware, scene and quality settings.
