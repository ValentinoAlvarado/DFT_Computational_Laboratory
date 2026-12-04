"""Extract independent image paths and calculate reproducible Fourier coefficients."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from dft_studio.visualization.fourier_image import (
    VectorContour,
    build_fourier_trace,
    load_svg_contours,
    write_fourier_manifest,
)
from dft_studio.visualization.raster_contours import (
    RasterExtractionConfig,
    extract_raster_contours,
    write_vector_svg,
)

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = ROOT / "assets" / "illustrations" / "portrait_line_art.svg"
DEFAULT_OUTPUT = ROOT / "outputs" / "FOURIER_IMAGE_PIPELINE"
TARGET_EXTENT = 7.0


def _relative_source_path(source: Path) -> str:
    resolved = source.resolve()
    try:
        return str(resolved.relative_to(ROOT))
    except ValueError:
        return str(resolved)


def _svg_source_metadata(
    source: Path, contours: list[VectorContour]
) -> dict[str, Any]:
    return {
        "source_image": str(source),
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "source_type": "vector-svg",
        "topology_policy": "one Fourier trace per SVG path; open and closed preserved",
        "contour_count": len(contours),
        "closed_contours": sum(item.closed for item in contours),
        "open_contours": sum(not item.closed for item in contours),
        "grayscale_segmentation": "not applicable to vector input",
    }


def prepare(
    source: Path,
    output: Path,
    samples: int,
    order: int,
    raster_config: RasterExtractionConfig = RasterExtractionConfig(),
) -> Path:
    source = source.resolve()
    if not source.is_file():
        raise FileNotFoundError(f"Image reference does not exist: {source}")
    if source.suffix.lower() == ".svg":
        contours, view_box = load_svg_contours(source)
        source_metadata = _svg_source_metadata(source, contours)
    else:
        contours, source_metadata = extract_raster_contours(
            source,
            config=raster_config,
        )
        view_box = (
            0.0,
            0.0,
            float(source_metadata["image_width"]),
            float(source_metadata["image_height"]),
        )
        source_metadata["source_type"] = "raster-line-art"

    simplification_errors = source_metadata.get(
        "simplification_error_max_by_contour_px", {}
    )
    traces = [
        build_fourier_trace(
            contour,
            view_box=view_box,
            target_extent=TARGET_EXTENT,
            sample_count=samples,
            max_harmonic=order,
        )
        for contour in contours
    ]
    output.mkdir(parents=True, exist_ok=True)
    write_vector_svg(
        contours,
        output / "extracted_contours.svg",
        view_box,
    )
    manifest = write_fourier_manifest(
        traces,
        output / "fourier_image_manifest.json",
        source_path=_relative_source_path(source),
        view_box=view_box,
        requested_max_harmonic=order,
        source_metadata=source_metadata,
        simplification_errors=simplification_errors,
    )

    payload = json.loads(manifest.read_text(encoding="utf-8"))
    weighted_squared_error = 0.0
    weighted_sample_count = 0
    maximum_error = 0.0
    maximum_trace_rmse = 0.0
    for trace, metadata in zip(traces, payload["traces"], strict=True):
        final_metrics = metadata["fourier_error_by_order"][str(trace.max_harmonic)]
        weight = trace.periodic_sample_count
        weighted_squared_error += final_metrics["rmse"] ** 2 * weight
        weighted_sample_count += weight
        maximum_error = max(maximum_error, final_metrics["max_abs"])
        maximum_trace_rmse = max(maximum_trace_rmse, final_metrics["rmse"])

    report = {
        "source": _relative_source_path(source),
        "source_type": source_metadata["source_type"],
        "vector_export": str((output / "extracted_contours.svg").relative_to(ROOT)),
        "manifest": str(manifest.relative_to(ROOT)),
        "contours": len(traces),
        "closed_contours": sum(trace.closed for trace in traces),
        "open_contours": sum(not trace.closed for trace in traces),
        "sample_count_per_trace": samples,
        "max_harmonic": order,
        "aggregate_fourier_rmse_model_units": float(
            np.sqrt(weighted_squared_error / weighted_sample_count)
        ),
        "maximum_fourier_error_model_units": maximum_error,
        "maximum_per_trace_rmse_model_units": maximum_trace_rmse,
        "simplification_error_max_px": source_metadata.get(
            "simplification_error_max_px"
        ),
        "metrics_scope": (
            "Fourier truncation after extraction and simplification; "
            "not conflated with raster extraction or simplification error"
        ),
        "topology_warning": source_metadata.get("junction_warning"),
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
    parser.add_argument("--threshold", type=int)
    parser.add_argument(
        "--invert-foreground",
        action=argparse.BooleanOptionalAction,
        default=None,
    )
    parser.add_argument("--blur-kernel", type=int, default=3)
    parser.add_argument("--min-component-area", type=int, default=7)
    parser.add_argument("--min-path-length-px", type=float, default=12.0)
    parser.add_argument("--simplify-epsilon-px", type=float, default=1.15)
    parser.add_argument("--min-samples", type=int, default=48)
    parser.add_argument("--max-samples", type=int, default=512)
    args = parser.parse_args()
    raster_config = RasterExtractionConfig(
        threshold=args.threshold,
        invert=args.invert_foreground,
        blur_kernel=args.blur_kernel,
        min_component_area=args.min_component_area,
        min_path_length_px=args.min_path_length_px,
        simplify_epsilon_px=args.simplify_epsilon_px,
        min_samples=args.min_samples,
        max_samples=args.max_samples,
    )
    prepare(
        args.input,
        args.output,
        args.samples,
        args.max_harmonic,
        raster_config=raster_config,
    )


if __name__ == "__main__":
    main()
