"""Measure multi-viewport frame throughput on the current workstation."""

from __future__ import annotations

import argparse
import json
import statistics
import time
from pathlib import Path

import numpy as np

from dft_studio.cinema.models import FrameContext
from multiview_fourier_dashboard import build_dashboard


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--frames", type=int, default=120)
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    parser.add_argument("--output", type=Path, default=Path("outputs/performance/multiview_benchmark.json"))
    args = parser.parse_args()
    if args.frames < 1:
        raise SystemExit("--frames must be positive.")
    resolution = (args.width, args.height)
    graph = build_dashboard(resolution)
    durations = []
    started = time.perf_counter()
    for frame_index in range(args.frames):
        context = FrameContext(
            frame_index,
            frame_index / 24.0,
            24,
            resolution,
        )
        frame_started = time.perf_counter()
        result = graph.render(context)
        durations.append(time.perf_counter() - frame_started)
        if result.shape != (args.height, args.width, 3) or result.dtype != np.uint8:
            raise RuntimeError("SceneGraph violated its output frame contract.")
    elapsed = time.perf_counter() - started
    ordered = sorted(durations)
    report = {
        "frames": args.frames,
        "resolution": list(resolution),
        "viewports": len(graph.viewports),
        "elapsed_seconds": elapsed,
        "throughput_fps": args.frames / elapsed,
        "mean_frame_ms": statistics.mean(durations) * 1000.0,
        "p95_frame_ms": ordered[min(len(ordered) - 1, int(0.95 * len(ordered)))] * 1000.0,
        "note": "Workstation benchmark only; compare with the same hardware, scene, dependencies and quality settings.",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
