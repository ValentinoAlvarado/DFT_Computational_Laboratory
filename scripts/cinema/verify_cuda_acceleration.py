"""Verify that DFT-STUDIO numerical kernels execute on the selected NVIDIA CUDA device.

Run from the repository root after installing requirements/gpu-cu128.txt:
    python scripts/cinema/verify_cuda_acceleration.py

This is a real CUDA execution smoke test, not merely a torch.cuda availability check.
"""

from __future__ import annotations

import json
import time

import numpy as np

from dft_studio.accelerators.gpu import cuda_report, get_device, get_torch, synchronize
from dft_studio.mathematics.complex_domain import ComplexPlaneGrid
from dft_studio.mathematics.complex_projection import (
    complex_projection_frame,
    validate_complex_projection,
)
from dft_studio.signals.fourier.dft import dft, idft
from dft_studio.signals.fourier.spectral import welch_psd


def timed(label: str, operation):
    synchronize()
    started = time.perf_counter()
    result = operation()
    synchronize()
    return result, time.perf_counter() - started


def main() -> int:
    torch = get_torch()
    device = get_device()
    if device.type != "cuda" or not torch.cuda.is_available():
        raise RuntimeError(
            "CUDA verification requires DFT_STUDIO_DEVICE=cuda and a visible NVIDIA GPU."
        )

    report: dict[str, object] = {
        "runtime": cuda_report(),
        "device_assertion": "PASS",
        "checks": {},
        "timings_seconds": {},
    }

    rng = np.random.default_rng(20261209)
    samples = (
        rng.standard_normal(32768) + 1j * rng.standard_normal(32768)
    ).astype(np.complex128)

    transformed, elapsed = timed("dft", lambda: dft(samples))
    reference = np.fft.fft(samples)
    dft_error = float(np.max(np.abs(transformed - reference)))
    reconstructed, inverse_elapsed = timed("idft", lambda: idft(transformed))
    roundtrip_error = float(np.max(np.abs(reconstructed - samples)))
    report["checks"]["dft_matches_numpy_reference"] = dft_error <= 2e-10
    report["checks"]["idft_roundtrip"] = roundtrip_error <= 2e-10
    report["timings_seconds"]["dft_32768_complex128"] = elapsed
    report["timings_seconds"]["idft_32768_complex128"] = inverse_elapsed
    report["max_errors"] = {
        "dft_vs_numpy": dft_error,
        "idft_roundtrip": roundtrip_error,
    }

    real_signal = rng.standard_normal(65536).astype(np.float64)
    (frequencies, psd), welch_elapsed = timed(
        "welch_psd",
        lambda: welch_psd(
            real_signal,
            sample_rate_hz=48000.0,
            nperseg=4096,
            noverlap=2048,
            window="hann",
            detrend=True,
        ),
    )
    report["checks"]["welch_psd_finite"] = bool(
        np.isfinite(frequencies).all()
        and np.isfinite(psd).all()
        and np.all(psd >= 0.0)
    )
    report["checks"]["welch_psd_expected_shape"] = len(frequencies) == 2049 and len(psd) == 2049
    report["timings_seconds"]["welch_65536_nperseg_4096"] = welch_elapsed

    grid = ComplexPlaneGrid(
        real_min=-0.8,
        real_max=0.8,
        imag_min=-np.pi,
        imag_max=np.pi,
        columns=65,
        rows=49,
    )
    frame, frame_elapsed = timed(
        "complex_projection_frame",
        lambda: complex_projection_frame("complex_phasors", grid, 0.37),
    )
    projection_report = validate_complex_projection(frame)
    report["checks"]["complex_projection_invariants"] = projection_report["status"] == "PASS"
    report["projection_validation"] = projection_report
    report["timings_seconds"]["complex_projection_65x49"] = frame_elapsed

    synchronize()
    report["cuda_peak_memory_bytes"] = int(torch.cuda.max_memory_allocated(device))
    report["all_checks_passed"] = all(report["checks"].values())
    print(json.dumps(report, indent=2, ensure_ascii=False))

    if not report["all_checks_passed"]:
        raise SystemExit("CUDA numerical verification failed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
