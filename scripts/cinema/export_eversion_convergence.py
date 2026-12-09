"""Run spatial- and temporal-refinement diagnostics for Thurston's sphere eversion.

Example:
    python scripts/cinema/export_eversion_convergence.py --device cuda

This produces compact CSV/JSON evidence only; no mesh or source data is exported.
A passing finite sample study is not a formal proof of regularity between samples.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

from dft_studio.accelerators.gpu import cuda_report
from dft_studio.mathematics.thurston_eversion import (
    ThurstonEversionParameters,
    evaluate_eversion_mesh,
)

DEFAULT_RESOLUTIONS = ((17, 32), (25, 48), (31, 64), (41, 96))
DEFAULT_PHASE_TIMES = (0.0, 0.05, 0.10, 0.23, 0.40, 0.60, 0.80, 0.93, 0.97, 1.0)

FIELDNAMES = (
    "study",
    "resolution_id",
    "resolution_role",
    "resolution_decision",
    "u_samples",
    "azimuth_samples",
    "time_index",
    "time",
    "phase",
    "is_immersion_on_sample",
    "minimum_sine_angle",
    "minimum_area_jacobian",
    "maximum_area_jacobian",
    "violating_fraction",
    "gauss_degree",
    "gauss_nearest_integer",
    "gauss_integer_residual",
    "gauss_is_integer_degree",
)


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", choices=("cuda", "cpu"), default=None)
    parser.add_argument("--num-strips", type=int, default=8)
    parser.add_argument("--clock-law", default="linear")
    parser.add_argument("--temporal-samples", type=int, default=41)
    parser.add_argument("--minimum-sine-angle", type=float, default=0.45)
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/validation"))
    return parser.parse_args()


def _evaluate_grid(
    *,
    study: str,
    resolution_id: str,
    u_samples: int,
    azimuth_samples: int,
    times: tuple[float, ...],
    parameters: ThurstonEversionParameters,
) -> list[dict[str, object]]:
    rows = []
    for time_index, time_value in enumerate(times):
        mesh = evaluate_eversion_mesh(
            time_value,
            parameters=parameters,
            u_samples=u_samples,
            azimuth_samples=azimuth_samples,
        )
        rows.append(
            {
                "study": study,
                "resolution_id": resolution_id,
                "u_samples": u_samples,
                "azimuth_samples": azimuth_samples,
                "time_index": time_index,
                "time": mesh.time,
                "phase": mesh.phase.name,
                "is_immersion_on_sample": mesh.immersion.is_immersion_on_sample,
                "minimum_sine_angle": mesh.immersion.minimum_sine_angle,
                "minimum_area_jacobian": mesh.immersion.minimum_area_jacobian,
                "maximum_area_jacobian": mesh.immersion.maximum_area_jacobian,
                "violating_fraction": mesh.immersion.violating_fraction,
                "gauss_degree": mesh.gauss_map.degree,
                "gauss_nearest_integer": mesh.gauss_map.nearest_integer,
                "gauss_integer_residual": mesh.gauss_map.integer_residual,
                "gauss_is_integer_degree": mesh.gauss_map.is_integer_degree,
            }
        )
    return rows


def _summarize(rows: list[dict[str, object]], threshold: float) -> dict[str, object]:
    sine = np.asarray([float(row["minimum_sine_angle"]) for row in rows])
    area = np.asarray([float(row["minimum_area_jacobian"]) for row in rows])
    gauss_residual = np.asarray([float(row["gauss_integer_residual"]) for row in rows])
    degrees = np.asarray([float(row["gauss_degree"]) for row in rows])
    immersion_pass = all(bool(row["is_immersion_on_sample"]) for row in rows)
    gauss_pass = all(
        bool(row["gauss_is_integer_degree"]) and int(row["gauss_nearest_integer"]) == 1
        for row in rows
    )
    conditioning_margin_pass = bool(np.all(sine > threshold))
    area_pass = bool(np.all(area > 0.0))
    regularity_pass = immersion_pass and area_pass and gauss_pass
    return {
        "evaluations": len(rows),
        "minimum_sine_angle": float(np.min(sine)),
        "minimum_area_jacobian": float(np.min(area)),
        "minimum_gauss_degree": float(np.min(degrees)),
        "maximum_gauss_degree": float(np.max(degrees)),
        "maximum_gauss_integer_residual": float(np.max(gauss_residual)),
        "immersion_gate": immersion_pass,
        "conditioning_margin_gate": conditioning_margin_pass,
        "conditioning_status": (
            "WELL_CONDITIONED" if conditioning_margin_pass else "LOW_MARGIN_REVIEW"
        ),
        "positive_area_gate": area_pass,
        "gauss_degree_gate": gauss_pass,
        "regularity_status": "PASS" if regularity_pass else "FAIL",
        "status": "PASS" if regularity_pass else "FAIL",
    }


def main() -> int:
    args = _parse_args()
    if args.device is not None:
        os.environ["DFT_STUDIO_DEVICE"] = args.device
    if args.temporal_samples < 11:
        raise ValueError("--temporal-samples must be at least 11.")

    parameters = ThurstonEversionParameters(
        num_strips=args.num_strips,
        clock_law=args.clock_law,
    )
    rows: list[dict[str, object]] = []
    resolution_summaries = []

    # Hold temporal locations fixed while refining the spatial mesh.
    for index, (u_samples, azimuth_samples) in enumerate(DEFAULT_RESOLUTIONS, start=1):
        if u_samples % 2 == 0 or azimuth_samples % args.num_strips != 0:
            raise ValueError(
                "Each resolution must use odd u_samples and azimuth divisible by num_strips."
            )
        resolution_id = f"R{index}"
        grid_rows = _evaluate_grid(
            study="spatial_refinement",
            resolution_id=resolution_id,
            u_samples=u_samples,
            azimuth_samples=azimuth_samples,
            times=DEFAULT_PHASE_TIMES,
            parameters=parameters,
        )
        rows.extend(grid_rows)
        resolution_summaries.append(
            {
                "resolution_id": resolution_id,
                "u_samples": u_samples,
                "azimuth_samples": azimuth_samples,
                **_summarize(grid_rows, args.minimum_sine_angle),
            }
        )

    # R1 is retained as a deliberately coarse diagnostic baseline. R2-R4 are
    # acceptance grids; their degree and immersion gates must all pass.
    for index, item in enumerate(resolution_summaries):
        item["role"] = "coarse_diagnostic_reference" if index == 0 else "acceptance"
        item["decision"] = (
            "UNDERRESOLVED_REFERENCE"
            if index == 0 and item["status"] == "FAIL"
            else "ACCEPTED" if item["status"] == "PASS" else "REJECTED"
        )

    decision_by_resolution = {
        item["resolution_id"]: item for item in resolution_summaries
    }
    for row in rows:
        resolution = decision_by_resolution[row["resolution_id"]]
        row["resolution_role"] = resolution["role"]
        row["resolution_decision"] = resolution["decision"]

    refinement_deltas = []
    for previous, current in zip(
        resolution_summaries[:-1],
        resolution_summaries[1:],
        strict=True,
    ):
        previous_angle = float(previous["minimum_sine_angle"])
        previous_area = float(previous["minimum_area_jacobian"])
        refinement_deltas.append(
            {
                "from_resolution": previous["resolution_id"],
                "to_resolution": current["resolution_id"],
                "absolute_delta_minimum_sine_angle": abs(
                    float(current["minimum_sine_angle"]) - previous_angle
                ),
                "relative_delta_minimum_sine_angle": abs(
                    float(current["minimum_sine_angle"]) - previous_angle
                ) / max(abs(previous_angle), 1e-15),
                "absolute_delta_minimum_area_jacobian": abs(
                    float(current["minimum_area_jacobian"]) - previous_area
                ),
                "relative_delta_minimum_area_jacobian": abs(
                    float(current["minimum_area_jacobian"]) - previous_area
                ) / max(abs(previous_area), 1e-15),
                "absolute_delta_minimum_gauss_degree": abs(
                    float(current["minimum_gauss_degree"])
                    - float(previous["minimum_gauss_degree"])
                ),
                "absolute_delta_maximum_gauss_degree": abs(
                    float(current["maximum_gauss_degree"])
                    - float(previous["maximum_gauss_degree"])
                ),
            }
        )

    # Hold the finest spatial grid fixed while increasing temporal sampling.
    finest_u, finest_azimuth = DEFAULT_RESOLUTIONS[-1]
    temporal_times = tuple(float(t) for t in np.linspace(0.0, 1.0, args.temporal_samples))
    temporal_rows = _evaluate_grid(
        study="temporal_refinement",
        resolution_id=f"T{args.temporal_samples}",
        u_samples=finest_u,
        azimuth_samples=finest_azimuth,
        times=temporal_times,
        parameters=parameters,
    )
    rows.extend(temporal_rows)
    temporal_summary = _summarize(temporal_rows, args.minimum_sine_angle)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = args.output_dir / "eversion_convergence.csv"
    json_path = args.output_dir / "eversion_convergence_summary.json"
    with csv_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)

    accepted_resolutions = [
        item for item in resolution_summaries if item["role"] == "acceptance"
    ]
    spatial_status = bool(accepted_resolutions) and all(
        item["status"] == "PASS" for item in accepted_resolutions
    )
    summary = {
        "created_at_utc": datetime.now(UTC).isoformat(),
        "device_requested": args.device or "environment default",
        "runtime": cuda_report(),
        "parameters": {
            "radius": parameters.radius,
            "num_strips": parameters.num_strips,
            "clock_law": parameters.clock_law,
            "minimum_sine_angle_threshold": args.minimum_sine_angle,
            "phase_times": list(DEFAULT_PHASE_TIMES),
            "temporal_sample_count": args.temporal_samples,
        },
        "spatial_refinement": resolution_summaries,
        "acceptance_resolution_ids": [
            item["resolution_id"] for item in accepted_resolutions
        ],
        "coarse_reference_underresolved": resolution_summaries[0]["status"] != "PASS",
        "successive_refinement_deltas": refinement_deltas,
        "spatial_topology_stable_on_acceptance_grids": spatial_status,
        "temporal_refinement": temporal_summary,
        "status": (
            "PASS"
            if spatial_status and temporal_summary["regularity_status"] == "PASS"
            else "FAIL"
        ),
        "interpretation": (
            "R1 is retained as a coarse diagnostic reference and is not an acceptance grid. "
            "R2-R4 must pass sampled immersion, positive area Jacobian and degree +1 gates. "
            "The sine-angle threshold is a conditioning warning, not the rank-two criterion. "
            "Refinement deltas are descriptive and do not by themselves establish asymptotic "
            "convergence. This finite sample study is not a formal proof between samples."
        ),
        "artifacts": {
            "csv": csv_path.as_posix(),
            "summary_json": json_path.as_posix(),
        },
    }
    json_path.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False, allow_nan=False))
    return 0 if summary["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
