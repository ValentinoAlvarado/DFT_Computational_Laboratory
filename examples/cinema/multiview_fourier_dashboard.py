"""Reference four-view scientific composition for DFT-STUDIO.

Run from the repository root:
    python examples/cinema/multiview_fourier_dashboard.py --preset grid
    python examples/cinema/multiview_fourier_dashboard.py --preset hero
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image

from dft_studio.cinema.layouts import GridLayout, HeroWithInsetsLayout
from dft_studio.cinema.models import FrameContext
from dft_studio.cinema.scene_graph import BarChartNode, PlotNode, PlotSeries, SceneGraph


def build_dashboard(resolution: tuple[int, int]) -> SceneGraph:
    samples = np.linspace(0.0, 1.0, 1200, dtype=np.float64)
    waveform = np.sin(2.0 * np.pi * 6.0 * samples)
    quadrature = np.cos(2.0 * np.pi * 6.0 * samples + 0.25)
    spectrum = np.abs(np.fft.rfft(waveform))
    spectrum /= max(float(spectrum.max()), 1e-12)
    phase = np.unwrap(np.angle(np.fft.fft(waveform)[:120]))
    order = np.arange(1, 121, dtype=np.float64)
    error = 1.0 / np.sqrt(order)

    content = {
        "waveform": (
            PlotNode(
                "waveform",
                (
                    PlotSeries("signal", samples, waveform, (245, 204, 126), 2),
                    PlotSeries("quadrature", samples, quadrature, (97, 202, 244), 2),
                ),
                title="TIME-DOMAIN SIGNAL",
                x_label="normalized time",
                y_label="amplitude",
            ),
        ),
        "spectrum": (
            BarChartNode(
                "spectrum",
                spectrum[:64],
                labels=tuple(str(i) for i in range(64)),
                title="FOURIER MAGNITUDE",
                color=(96, 202, 241),
                y_max=1.0,
            ),
        ),
        "complex-plane": (
            PlotNode(
                "complex-plane",
                (
                    PlotSeries(
                        "complex trajectory",
                        np.cos(phase),
                        np.sin(phase),
                        (245, 204, 126),
                        2,
                    ),
                ),
                title="COMPLEX-PHASE TRAJECTORY",
                x_label="Re",
                y_label="Im",
                x_limits=(-1.1, 1.1),
                y_limits=(-1.1, 1.1),
            ),
        ),
        "error": (
            PlotNode(
                "error",
                (PlotSeries("truncation", order, error, (122, 217, 188), 2),),
                title="TRUNCATION ERROR",
                x_label="harmonic order",
                y_label="relative error",
                x_limits=(1.0, 120.0),
                y_limits=(0.0, 1.0),
            ),
        ),
    }
    return SceneGraph.from_layout(
        resolution,
        GridLayout(columns=2, gap=0.022, margin=0.04),
        content,
        background=(0, 0, 0),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Render a four-view DFT-STUDIO scientific dashboard.")
    parser.add_argument("--preset", choices=("grid", "hero"), default="grid")
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    parser.add_argument("--output", type=Path, default=Path("outputs/examples/fourier_multiview_dashboard.png"))
    args = parser.parse_args()
    resolution = (args.width, args.height)
    graph = build_dashboard(resolution)
    if args.preset == "hero":
        content = {viewport.viewport_id: viewport.nodes for viewport in graph.viewports}
        graph = SceneGraph.from_layout(
            resolution,
            HeroWithInsetsLayout("complex-plane"),
            content,
            background=(0, 0, 0),
        )
    frame = FrameContext(0, 0.0, 24, resolution)
    image = graph.render(frame)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(image, "RGB").save(args.output)
    print(f"Rendered {len(graph.viewports)} independent viewports to {args.output}")


if __name__ == "__main__":
    main()
