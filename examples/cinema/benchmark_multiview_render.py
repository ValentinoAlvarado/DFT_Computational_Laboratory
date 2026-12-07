"""Measure cold and warm multi-viewport frame throughput on the current workstation."""

from __future__ import annotations

import argparse
import json
import statistics
import time
from pathlib import Path

import numpy as np

from multiview_fourier_dashboard import build_dashboard

from dft_studio.cinema.models import FrameContext


def render_one(graph, frame_index: int, resolution: tuple[int, int]) -> np.ndarray:
    context = FrameContext(frame_index, frame_index / 24.0, 24, resolution)
    result = graph.render(context)
    if result.shape != (resolution[1], resolution[0], 3) or result.dtype != np.uint8:
        raise RuntimeError("SceneGraph violated its output frame contract.")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--frames", type=int, default=120, help="Measured frames after warm-up.")
    parser.add_argument("--warmup-frames", type=int, default=8)
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("outputs/performance/multiview_benchmark.json"),
    )
    args = parser.parse_args()
    if args.frames < 1 or args.warmup_frames < 0:
        raise SystemExit("--frames must be positive and --warmup-frames non-negative.")

    resolution = (args.width, args.height)
    graph = build_dashboard(resolution)

    cold_started = time.perf_counter()
    render_one(graph, 0, resolution)
    cold_frame_seconds = time.perf_counter() - cold_started

    for frame_index in range(1, args.warmup_frames):
        render_one(graph, frame_index, resolution)

    durations = []
    started = time.perf_counter()
    for offset in range(args.frames):
        frame_started = time.perf_counter()
        render_one(graph, args.warmup_frames + offset, resolution)
        durations.append(time.perf_counter() - frame_started)
    elapsed = time.perf_counter() - started

    ordered = sorted(durations)
    p95 = ordered[min(len(ordered) - 1, int(0.95 * len(ordered)))]
    cache = graph.static_cache_stats
    report = {
        "frames_measured": args.frames,
        "warmup_frames": max(1, args.warmup_frames),
        "resolution": list(resolution),
        "viewports": len(graph.viewports),
        "cold_first_frame_ms": cold_frame_seconds * 1000.0,
        "warm_elapsed_seconds": elapsed,
        "warm_throughput_fps": args.frames / elapsed,
        "warm_mean_frame_ms": statistics.mean(durations) * 1000.0,
        "warm_median_frame_ms": statistics.median(durations) * 1000.0,
        "warm_p95_frame_ms": p95 * 1000.0,
        "static_raster_cache": {
            "hits": cache.hits,
            "misses": cache.misses,
            "evictions": cache.evictions,
            "entries": cache.entries,
            "bytes_used": cache.bytes_used,
        },
        "note": (
            "Workstation benchmark only. Compare identical hardware, scene, dependencies, "
            "resolution, frame rate and quality. No speedup multiplier is implied without "
            "a measured baseline under matching conditions."
        ),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
