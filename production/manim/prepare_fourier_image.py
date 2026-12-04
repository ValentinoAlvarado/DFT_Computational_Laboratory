"""Prepare independent Fourier traces and reproducibility diagnostics from SVG art."""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import numpy as np

from dft_studio.visualization.fourier_image import (
    build_fourier_trace,
    load_svg_contours,
    write_fourier_manifest,
)

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = ROOT / "assets" / "illustrations" / "portrait_line_art.svg"
DEFAULT_OUTPUT = ROOT / "outputs" / "FOURIER_IMAGE_PIPELINE"


def prepare(source: Path, output: Path, samples: int, order: int) -> Path:
    if source.suffix.lower() != ".svg":
        raise ValueError("The first portrait pilot requires an editable SVG path source.")
    contours, view_box = load_svg_contours(source)
    traces = [
        build_fourier_trace(item, sample_count=samples, max_harmonic=order)
        for item in contours
    ]
    output.mkdir(parents=True, exist_ok=True)
    manifest = write_fourier_manifest(
        traces,
        output / "fourier_image_manifest.json",
        source_path=source.relative_to(ROOT) if source.is_relative_to(ROOT) else source,
        view_box=view_box,
        requested_max_harmonic=order,
    )
    shutil.copy2(source, output / "reference_input.svg")

    metrics = json.loads(manifest.read_text(encoding="utf-8"))["traces"]
    metrics_by_id = {entry["id"]: entry for entry in metrics}
    squared = 0.0
    count = 0
    maximum = 0.0
    max_path_rmse = 0.0
    for trace in traces:
        item = metrics_by_id[trace.contour_id]
        final = item["fourier_error_by_order"][str(trace.max_harmonic)]
        squared += final["rmse"] ** 2 * trace.periodic_sample_count
        count += trace.periodic_sample_count
        maximum = max(maximum, final["max_abs"])
        max_path_rmse = max(max_path_rmse, final["rmse"])
    report = {
        "source_type": "authored SVG paths; no raster extraction error is implied",
        "contours": len(traces),
        "closed_contours": sum(item.closed for item in traces),
        "open_contours": sum(not item.closed for item in traces),
        "samples_per_source_trace": samples,
        "max_harmonic": order,
        "aggregate_fourier_rmse_model_units": float(np.sqrt(squared / count)),
        "maximum_fourier_error_model_units": maximum,
        "maximum_per_trace_rmse_model_units": max_path_rmse,
        "metrics_scope": "Fourier truncation against arc-length-resampled SVG paths",
    }
    (output / "preparation_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--samples", type=int, default=320)
    parser.add_argument("--max-harmonic", type=int, default=40)
    args = parser.parse_args()
    prepare(args.input, args.output, args.samples, args.max_harmonic)


if __name__ == "__main__":
    main()
