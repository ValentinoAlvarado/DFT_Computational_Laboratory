"""Isolated Python bridge to the official VBench custom_input API."""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path


SUPPORTED_CUSTOM_DIMENSIONS = {
    "subject_consistency",
    "background_consistency",
    "motion_smoothness",
    "dynamic_degree",
    "aesthetic_quality",
    "imaging_quality",
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--dimensions", nargs="+", required=True)
    parser.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    parser.add_argument("--full-info-json", type=Path)
    args = parser.parse_args()

    invalid = sorted(set(args.dimensions) - SUPPORTED_CUSTOM_DIMENSIONS)
    if invalid:
        parser.error(f"VBench custom_input does not support: {invalid}")
    spec = importlib.util.find_spec("vbench")
    if spec is None or spec.origin is None:
        raise RuntimeError("VBench is not installed in the configured Python interpreter.")
    import torch
    from vbench import VBench

    package_dir = Path(spec.origin).resolve().parent
    full_info = args.full_info_json or package_dir / "VBench_full_info.json"
    if not full_info.is_file():
        raise FileNotFoundError(
            "VBench_full_info.json was not found beside the installed vbench package. "
            "Pass --full-info-json with the official file."
        )
    if args.device == "auto":
        device = "cuda" if torch.cuda.is_available() else "cpu"
    else:
        device = args.device
    if device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA was requested but is not available in the VBench environment.")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    name = args.video.stem + "_dft_studio"
    evaluator = VBench(device, str(full_info), str(args.output_dir))
    evaluator.evaluate(
        videos_path=str(args.video),
        name=name,
        dimension_list=args.dimensions,
        mode="custom_input",
    )
    output = args.output_dir / f"{name}_eval_results.json"
    if not output.is_file():
        raise RuntimeError(f"VBench completed without writing its expected result: {output}")
    data = json.loads(output.read_text(encoding="utf-8"))
    payload = {
        "status": "PASS",
        "device": device,
        "dimensions": args.dimensions,
        "results_path": str(output),
        "results": data,
    }
    print(json.dumps(payload, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
