"""Extract independent raster contours and prepare Fourier coefficient data."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from dft_studio.visualization.fourier_drawing import (
    contour_error_metrics,
    drawing_to_json,
    extract_raster_contours,
    fit_fourier_contour,
    save_drawing_json,
    write_drawing_svg,
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--mode", choices=("canny", "threshold"), default="canny")
    parser.add_argument("--canny-low", type=int, default=45)
    parser.add_argument("--canny-high", type=int, default=130)
    parser.add_argument("--threshold", type=int, default=150)
    parser.add_argument("--blur-kernel", type=int, default=3)
    parser.add_argument("--min-perimeter", type=float, default=18.0)
    parser.add_argument("--simplify-epsilon", type=float, default=1.0)
    parser.add_argument("--samples", type=int, default=1024)
    parser.add_argument("--order", type=int, default=32)
    args = parser.parse_args()

    paths, source_metadata = extract_raster_contours(
        args.input,
        mode=args.mode,
        canny_low=args.canny_low,
        canny_high=args.canny_high,
        threshold=args.threshold,
        blur_kernel=args.blur_kernel,
        min_perimeter=args.min_perimeter,
        simplify_epsilon_px=args.simplify_epsilon,
    )
    if not paths:
        raise RuntimeError("No contours survived the extraction filters.")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    models = [fit_fourier_contour(path, sample_count=args.samples) for path in paths]
    metrics = [
        contour_error_metrics(path, model, order=args.order)
        for path, model in zip(paths, models, strict=True)
    ]
    data = drawing_to_json(paths, models, source_metadata=source_metadata)
    data["fourier_order"] = args.order
    data["error_metrics"] = metrics
    save_drawing_json(data, args.output_dir / "fourier_contours.json")
    write_drawing_svg(paths, args.output_dir / "contours_target.svg")
    (args.output_dir / "extraction_report.json").write_text(
        json.dumps(
            {
                "source": source_metadata,
                "contour_count": len(paths),
                "per_contour_metrics": metrics,
                "image_extraction_ground_truth_error": None,
                "image_extraction_ground_truth_note": (
                    "Unavailable unless a corresponding ground-truth vector drawing is supplied."
                ),
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Prepared {len(paths)} independent contours in {args.output_dir}")


if __name__ == "__main__":
    main()
