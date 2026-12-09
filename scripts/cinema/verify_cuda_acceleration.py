"""Verify that DFT-STUDIO numerical kernels execute on the selected NVIDIA CUDA device.

Run from the repository root after installing requirements/gpu-cu128.txt:
    python scripts/cinema/verify_cuda_acceleration.py

This runs real CUDA tensor kernels across signal processing, complex fields,
camera projection, domain transitions and differential geometry. It is not
merely a torch.cuda availability check.
"""

from __future__ import annotations

import csv
import json
import platform
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

from dft_studio.accelerators.gpu import cuda_report, get_device, get_torch, synchronize
from dft_studio.cinema.camera import CameraKeyframe, KeyframedCameraRig
from dft_studio.cinema.complex_color import ComplexFieldColorMapper, ComplexFieldScale
from dft_studio.cinema.field_geometry import PerspectiveProjection
from dft_studio.cinema.transitions import LaplaceToZMap
from dft_studio.experiments.spectral_leakage import run_spectral_leakage_experiment
from dft_studio.mathematics.complex_domain import ComplexPlaneGrid
from dft_studio.mathematics.complex_projection import (
    complex_projection_frame,
    validate_complex_projection,
)
from dft_studio.mathematics.thurston_eversion import evaluate_eversion_mesh
from dft_studio.signals.fourier.dft import dft, idft
from dft_studio.signals.fourier.spectral import welch_psd
from dft_studio.signals.z_transform.finite import finite_sequence_z_transform


def timed(operation):
    synchronize()
    started = time.perf_counter()
    result = operation()
    synchronize()
    return result, time.perf_counter() - started


def _json_default(value):
    """Convert NumPy scalar/array and Path values into strict JSON primitives."""
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, Path):
        return str(value)
    raise TypeError(f"Object of type {type(value).__name__} is not JSON serializable.")


def _write_report_artifacts(report: dict[str, object]) -> dict[str, str]:
    """Persist the full diagnostic report and a normalized metric table."""
    output_dir = Path("outputs/validation")
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "cuda_benchmark.json"
    csv_path = output_dir / "cuda_benchmark.csv"

    rows: list[dict[str, str]] = []
    for key, value in report["runtime"].items():
        rows.append({"record_type": "runtime", "metric": key, "value": str(value), "unit": ""})
    for key, value in report["checks"].items():
        rows.append({"record_type": "check", "metric": key, "value": str(bool(value)), "unit": ""})
    for key, value in report["timings_seconds"].items():
        rows.append(
            {"record_type": "timing", "metric": key, "value": str(float(value)), "unit": "s"}
        )
    for key, value in report["max_errors"].items():
        rows.append(
            {
                "record_type": "numerical_error",
                "metric": key,
                "value": str(float(value)),
                "unit": "absolute",
            }
        )
    if "cuda_peak_memory_bytes" in report:
        rows.append(
            {
                "record_type": "memory",
                "metric": "cuda_peak_memory",
                "value": str(int(report["cuda_peak_memory_bytes"])),
                "unit": "bytes",
            }
        )

    report["artifacts"] = {
        "json": str(json_path).replace("\\", "/"),
        "csv": str(csv_path).replace("\\", "/"),
    }
    json_path.write_text(
        json.dumps(
            report,
            indent=2,
            ensure_ascii=False,
            default=_json_default,
            allow_nan=False,
        )
        + "\n",
        encoding="utf-8",
    )
    with csv_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=("record_type", "metric", "value", "unit"))
        writer.writeheader()
        writer.writerows(rows)
    return report["artifacts"]


def main() -> int:
    torch = get_torch()
    device = get_device()
    if device.type != "cuda" or not torch.cuda.is_available():
        raise RuntimeError(
            "CUDA verification requires DFT_STUDIO_DEVICE=cuda and a visible NVIDIA GPU."
        )

    report: dict[str, object] = {
        "metadata": {
            "started_at_utc": datetime.now(UTC).isoformat(),
            "python_version": sys.version.split()[0],
            "platform": platform.platform(),
            "numpy_version": np.__version__,
            "random_seed": 20261209,
        },
        "runtime": cuda_report(),
        "device_assertion": "PASS",
        "checks": {},
        "timings_seconds": {},
        "max_errors": {},
    }

    rng = np.random.default_rng(20261209)
    samples = (rng.standard_normal(32768) + 1j * rng.standard_normal(32768)).astype(np.complex128)
    transformed, elapsed = timed(lambda: dft(samples))
    reference = np.fft.fft(samples)
    dft_error = float(np.max(np.abs(transformed - reference)))
    reconstructed, inverse_elapsed = timed(lambda: idft(transformed))
    roundtrip_error = float(np.max(np.abs(reconstructed - samples)))
    report["checks"]["dft_matches_numpy_reference"] = dft_error <= 2e-10
    report["checks"]["idft_roundtrip"] = roundtrip_error <= 2e-10
    report["timings_seconds"]["dft_32768_complex128"] = elapsed
    report["timings_seconds"]["idft_32768_complex128"] = inverse_elapsed
    report["max_errors"]["dft_vs_numpy"] = dft_error
    report["max_errors"]["idft_roundtrip"] = roundtrip_error

    real_signal = rng.standard_normal(65536).astype(np.float64)
    (frequencies, psd), welch_elapsed = timed(
        lambda: welch_psd(
            real_signal,
            sample_rate_hz=48000.0,
            nperseg=4096,
            noverlap=2048,
            window="hann",
            detrend=True,
        )
    )
    report["checks"]["welch_psd_finite"] = bool(
        np.isfinite(frequencies).all() and np.isfinite(psd).all() and np.all(psd >= 0.0)
    )
    report["checks"]["welch_psd_expected_shape"] = len(frequencies) == 2049 and len(psd) == 2049
    report["timings_seconds"]["welch_65536_nperseg_4096"] = welch_elapsed

    z_points = np.asarray(
        [0.75 + 0.2j, 1.0 + 0.1j, 1.35 - 0.25j],
        dtype=np.complex128,
    )
    z_sequence = np.asarray([1.0, -0.5, 0.25, 0.125], dtype=np.complex128)
    (z_values, z_elapsed) = timed(lambda: finite_sequence_z_transform(z_sequence, z_points))
    exponents = np.arange(z_sequence.size, dtype=np.float64)
    z_reference = np.sum(
        z_sequence[:, None] * z_points[None, :] ** (-exponents[:, None]),
        axis=0,
    )
    z_error = float(np.max(np.abs(z_values - z_reference)))
    report["checks"]["finite_z_transform_matches_reference"] = z_error <= 2e-12
    report["timings_seconds"]["finite_z_transform"] = z_elapsed
    report["max_errors"]["finite_z_transform"] = z_error

    leakage, leakage_elapsed = timed(run_spectral_leakage_experiment)
    report["checks"]["spectral_leakage_outputs_finite"] = bool(
        np.isfinite(leakage.signal).all()
        and np.isfinite(leakage.boxcar_magnitude).all()
        and np.isfinite(leakage.hann_magnitude).all()
        and np.isfinite(leakage.padded_magnitude).all()
    )
    report["checks"]["spectral_leakage_padding_grid"] = (
        leakage.padded_frequency_hz.size == leakage.sample_count * 8 // 2 + 1
    )
    report["timings_seconds"]["spectral_leakage_experiment"] = leakage_elapsed

    complex_field = (rng.standard_normal((128, 128)) + 1j * rng.standard_normal((128, 128))).astype(
        np.complex128
    )
    (color_result, color_elapsed) = timed(
        lambda: ComplexFieldColorMapper(ComplexFieldScale(-2.0, 2.0)).map(complex_field)
    )
    report["checks"]["complex_color_cuda_shape_and_mask"] = (
        color_result.rgb.shape == (128, 128, 3)
        and color_result.valid_mask.all()
        and np.isfinite(color_result.normalized_magnitude).all()
    )
    report["timings_seconds"]["complex_field_color_128x128"] = color_elapsed

    axis = np.linspace(-0.5, 0.5, 64, dtype=np.float64)
    xx, yy = np.meshgrid(axis, axis, indexing="xy")
    world_points = np.stack((xx, yy, np.zeros_like(xx)), axis=-1)
    camera_state = {"position": (0.0, -5.0, 2.0), "target": (0.0, 0.0, 0.0)}
    (projected, projection_elapsed) = timed(
        lambda: PerspectiveProjection((640.0, 360.0)).project(world_points, camera_state)
    )
    report["checks"]["perspective_projection_cuda"] = bool(
        projected.pixels.shape == (64, 64, 2)
        and np.isfinite(projected.pixels).all()
        and projected.visible.all()
    )
    report["timings_seconds"]["perspective_projection_64x64"] = projection_elapsed

    camera_rig = KeyframedCameraRig(
        (
            CameraKeyframe(0.0, (0.0, -5.0, 2.0), (0.0, 0.0, 0.0)),
            CameraKeyframe(2.0, (2.0, -5.0, 2.0), (1.0, 0.0, 0.0)),
        )
    )
    (camera_pose, camera_elapsed) = timed(lambda: camera_rig.sample(1.0))
    report["checks"]["camera_keyframe_interpolation_cuda"] = np.allclose(
        camera_pose["position"], (1.0, -5.0, 2.0)
    ) and np.allclose(camera_pose["target"], (0.5, 0.0, 0.0))
    report["timings_seconds"]["camera_keyframe_interpolation"] = camera_elapsed

    laplace_s = np.asarray([-1.0 + 0.0j, 0.0 + 2.0j, 1.0 + 0.0j])
    (z_mapping, mapping_elapsed) = timed(lambda: LaplaceToZMap(0.1).evaluate(laplace_s))
    report["checks"]["laplace_to_z_region_mapping_cuda"] = bool(
        abs(z_mapping[0]) < 1.0 and np.isclose(abs(z_mapping[1]), 1.0) and abs(z_mapping[2]) > 1.0
    )
    report["timings_seconds"]["laplace_to_z_mapping"] = mapping_elapsed

    grid = ComplexPlaneGrid(
        real_min=-0.8,
        real_max=0.8,
        imag_min=-np.pi,
        imag_max=np.pi,
        columns=65,
        rows=49,
    )
    (frame, frame_elapsed) = timed(lambda: complex_projection_frame("complex_phasors", grid, 0.37))
    projection_report = validate_complex_projection(frame)
    report["checks"]["complex_projection_invariants"] = projection_report["status"] == "PASS"
    report["projection_validation"] = projection_report
    report["timings_seconds"]["complex_projection_65x49"] = frame_elapsed

    (eversion_mesh, eversion_elapsed) = timed(
        lambda: evaluate_eversion_mesh(
            0.5,
            u_samples=9,
            azimuth_samples=32,
        )
    )
    report["checks"]["thurston_eversion_cuda_mesh"] = bool(
        eversion_mesh.vertices.ndim == 2
        and eversion_mesh.vertices.shape[1] == 3
        and np.isfinite(eversion_mesh.vertices).all()
        and np.isfinite(eversion_mesh.normals).all()
        and eversion_mesh.faces.ndim == 2
        and eversion_mesh.faces.shape[1] == 3
    )
    report["timings_seconds"]["thurston_eversion_mesh_9x32"] = eversion_elapsed

    synchronize()
    report["cuda_peak_memory_bytes"] = int(torch.cuda.max_memory_allocated(device))
    report["all_checks_passed"] = bool(all(report["checks"].values()))
    artifacts = _write_report_artifacts(report)
    print(json.dumps(report, indent=2, ensure_ascii=False, default=_json_default, allow_nan=False))
    print(f"CUDA benchmark artifacts: {artifacts['csv']} | {artifacts['json']}")

    if not report["all_checks_passed"]:
        raise SystemExit("CUDA numerical verification failed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
