"""Command-line entry point for DFT-STUDIO."""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="dft-studio")
    parser.add_argument("--version", action="version", version="%(prog)s 0.1.0")
    commands = parser.add_subparsers(dest="command")
    leakage = commands.add_parser("demo-spectral-leakage")
    leakage.add_argument("--sample-rate", type=float, default=1024.0)
    leakage.add_argument("--samples", type=int, default=128)
    leakage.add_argument("--bin-index", type=float, default=10.25)
    leakage.add_argument("--zero-padding-factor", type=int, default=8)
    commands.add_parser("demo-moving-average")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "demo-spectral-leakage":
        from dft_studio.experiments.spectral_leakage import (
            run_spectral_leakage_experiment,
        )

        result = run_spectral_leakage_experiment(
            sample_rate_hz=args.sample_rate,
            sample_count=args.samples,
            bin_index=args.bin_index,
            zero_padding_factor=args.zero_padding_factor,
        )
        payload = {
            "evidence": "S1 - synthetic demonstration",
            "sample_rate_hz": result.sample_rate_hz,
            "sample_count": result.sample_count,
            "observation_time_s": result.observation_time_s,
            "tone_frequency_hz": result.tone_frequency_hz,
            "original_bin_spacing_hz": result.original_bin_spacing_hz,
            "zero_padded_bin_spacing_hz": result.zero_padded_bin_spacing_hz,
            "note": (
                "Zero-padding densifies the sampled frequency grid; "
                "it does not extend observation time."
            ),
        }
        print(json.dumps(payload, indent=2))
    elif args.command == "demo-moving-average":
        from dft_studio.experiments.moving_average_cascade import (
            run_moving_average_cascade_experiment,
        )

        result = run_moving_average_cascade_experiment()
        print(
            json.dumps(
                {
                    "evidence": "S1 - synthetic FIR demonstration",
                    "stage_lengths": result.stage_lengths,
                    "coefficient_count": int(result.coefficients.size),
                    "unit_circle_zero_count": int(result.unit_circle_zeros.size),
                    "note": "Generic moving-average cascade; not the full naval THD estimator.",
                },
                indent=2,
            )
        )
    return 0
