"""Export per-time geometric diagnostics for the sampled Thurston sphere eversion.

Run from the repository root:
    python scripts/cinema/export_eversion_sweep.py

The CSV is a numerical QA artifact, not a formal proof of regularity between
sample points. Surface derivatives are evaluated by the configured PyTorch
device; mesh connectivity and CSV serialization are host-side operations.
"""

from __future__ import annotations

import argparse
import csv
import json
from datetime import UTC, datetime
from pathlib import Path

from dft_studio.mathematics.thurston_eversion import (
    ThurstonEversionParameters,
    evaluate_eversion_mesh,
    validate_eversion_sweep,
)

DEFAULT_TIMES = (0.0, 0.05, 0.10, 0.23, 0.40, 0.60, 0.80, 0.93, 0.97, 1.0)

FIELDNAMES = (
    "sample_index",
    "time",
    "phase",
    "phase_local_time",
    "effective_time",
    "is_immersion_on_sample",
    "minimum_sine_angle",
    "minimum_area_jacobian",
    "maximum_area_jacobian",
    "violating_fraction",
    "gauss_degree",
    "gauss_nearest_integer",
    "gauss_integer_residual",
    "gauss_is_integer_degree",
    "sweep_status",
    "endpoint_error_start",
    "endpoint_error_end",
)


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", choices=("cuda", "cpu"), default=None)
    parser.add_argument("--u-samples", type=int, default=31)
    parser.add_argument("--azimuth-samples", type=int, default=64)
    parser.add_argument("--num-strips", type=int, default=8)
    parser.add_argument("--clock-law", default="linear")
    parser.add_argument("--endpoint-tolerance", type=float, default=5e-2)
    parser.add_argument("--times", type=float, nargs="+", default=DEFAULT_TIMES)
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/validation"))
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.device is not None:
        import os

        os.environ["DFT_STUDIO_DEVICE"] = args.device

    parameters = ThurstonEversionParameters(
        num_strips=args.num_strips,
        clock_law=args.clock_law,
    )
    times = tuple(float(value) for value in args.times)
    sweep = validate_eversion_sweep(
        parameters=parameters,
        times=times,
        u_samples=args.u_samples,
        azimuth_samples=args.azimuth_samples,
        endpoint_tolerance=args.endpoint_tolerance,
    )

    args.output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = args.output_dir / "eversion_sweep.csv"
    summary_path = args.output_dir / "eversion_sweep_summary.json"

    rows = []
    for index, time_value in enumerate(times):
        mesh = evaluate_eversion_mesh(
            time_value,
            parameters=parameters,
            u_samples=args.u_samples,
            azimuth_samples=args.azimuth_samples,
        )
        rows.append(
            {
                "sample_index": index,
                "time": mesh.time,
                "phase": mesh.phase.name,
                "phase_local_time": mesh.phase.local_time,
                "effective_time": mesh.phase.effective_time,
                "is_immersion_on_sample": mesh.immersion.is_immersion_on_sample,
                "minimum_sine_angle": mesh.immersion.minimum_sine_angle,
                "minimum_area_jacobian": mesh.immersion.minimum_area_jacobian,
                "maximum_area_jacobian": mesh.immersion.maximum_area_jacobian,
                "violating_fraction": mesh.immersion.violating_fraction,
                "gauss_degree": mesh.gauss_map.degree,
                "gauss_nearest_integer": mesh.gauss_map.nearest_integer,
                "gauss_integer_residual": mesh.gauss_map.integer_residual,
                "gauss_is_integer_degree": mesh.gauss_map.is_integer_degree,
                "sweep_status": sweep.status,
                "endpoint_error_start": (
                    sweep.endpoint_error_start if index == 0 else ""
                ),
                "endpoint_error_end": (
                    sweep.endpoint_error_end if index == len(times) - 1 else ""
                ),
            }
        )

    with csv_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)

    summary = {
        "created_at_utc": datetime.now(UTC).isoformat(),
        "device_requested": args.device or "environment default",
        "status": sweep.status,
        "parameters": {
            "radius": parameters.radius,
            "num_strips": parameters.num_strips,
            "clock_law": parameters.clock_law,
            "u_samples": args.u_samples,
            "azimuth_samples": args.azimuth_samples,
            "endpoint_tolerance": args.endpoint_tolerance,
        },
        "times": list(sweep.times),
        "phases": list(sweep.phases),
        "minimum_sine_angle": sweep.minimum_sine_angle,
        "minimum_area_jacobian": sweep.minimum_area_jacobian,
        "gauss_degrees": list(sweep.gauss_degrees),
        "endpoint_error_start": sweep.endpoint_error_start,
        "endpoint_error_end": sweep.endpoint_error_end,
        "failed_checks": list(sweep.failed_checks),
        "interpretation": (
            "Finite numerical sampling only; this report is not a formal proof "
            "of regularity between sampled parameter values."
        ),
        "artifacts": {
            "csv": csv_path.as_posix(),
            "summary_json": summary_path.as_posix(),
        },
    }
    summary_path.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False, allow_nan=False))
    return 0 if sweep.status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
