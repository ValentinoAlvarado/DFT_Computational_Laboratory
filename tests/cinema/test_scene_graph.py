import numpy as np
import pytest

from dft_studio.cinema.layouts import GridLayout, HeroWithInsetsLayout, NormalizedRect
from dft_studio.cinema.models import FrameContext
from dft_studio.cinema.scene_graph import (
    BarChartNode,
    HeatmapNode,
    PlotNode,
    PlotSeries,
    RasterImageNode,
    SceneGraph,
    TextNode,
    ViewportSpec,
)


def _frame(width: int = 960, height: int = 540, time: float = 1.0) -> FrameContext:
    return FrameContext(24, time, 24, (width, height))


def _plot(name: str, phase: float = 0.0) -> PlotNode:
    x = np.linspace(0.0, 1.0, 200)
    y = np.sin(2 * np.pi * (x + phase))
    return PlotNode(name, (PlotSeries(name, x, y),), title=name, x_label="t", y_label="f(t)")


def test_scene_graph_renders_four_charts_on_one_canvas() -> None:
    content = {
        "waveform": (_plot("waveform"),),
        "spectrum": (_plot("spectrum", 0.1),),
        "phase": (_plot("phase", 0.2),),
        "residual": (_plot("residual", 0.3),),
    }
    graph = SceneGraph.from_layout((960, 540), GridLayout(columns=2), content)
    output = graph.render(_frame())
    assert output.shape == (540, 960, 3)
    assert output.dtype == np.uint8
    assert int(output.sum()) > 0


def test_hero_layout_composites_insets_above_main_plot() -> None:
    content = {
        "hero": (_plot("main complex field"),),
        "spectrum": (_plot("spectrum"),),
        "phase": (_plot("phase"),),
    }
    graph = SceneGraph.from_layout((960, 540), HeroWithInsetsLayout("hero"), content)
    output = graph.render(_frame())
    assert output.shape == (540, 960, 3)
    assert np.any(output[0:120, 700:950] != 0)


def test_freeform_scene_allows_multiple_graphs_and_floating_equation() -> None:
    from dft_studio.cinema.layouts import FreeformLayout, ViewportPlacement

    layout = FreeformLayout((
        ViewportPlacement("main", NormalizedRect(0.0, 0.0, 0.7, 1.0), 0),
        ViewportPlacement("side", NormalizedRect(0.72, 0.04, 0.26, 0.44), 1),
        ViewportPlacement("equation", NormalizedRect(0.72, 0.54, 0.26, 0.40), 1),
    ))
    content = {
        "main": (_plot("field"),),
        "side": (_plot("spectrum"),),
        "equation": (TextNode("formula", "F(z) = sum c[k] z^k", (0.04, 0.08)),),
    }
    output = SceneGraph.from_layout((960, 540), layout, content).render(_frame())
    assert output.shape == (540, 960, 3)
    assert output.sum() > 0


def test_plot_node_rejects_non_finite_series() -> None:
    with pytest.raises(ValueError, match="non-finite"):
        PlotSeries("invalid", np.array([0.0, 1.0]), np.array([0.0, np.nan]))


def test_scene_graph_rejects_missing_independent_camera() -> None:
    viewport = ViewportSpec("main", NormalizedRect(0, 0, 1, 1), (_plot("one"),), camera_id="missing")
    graph = SceneGraph((960, 540), (viewport,))
    with pytest.raises(KeyError, match="camera"):
        graph.render(_frame())



def test_scene_graph_renders_heatmap_bars_and_source_raster_in_parallel() -> None:
    heatmap = HeatmapNode("field", np.linspace(-1, 1, 100).reshape(10, 10), (-1, 1))
    bars = BarChartNode("energy", np.array([0.8, 0.4, 0.25, 0.1]), labels=("0", "1", "2", "3"))
    source = RasterImageNode("source", np.full((24, 32, 3), 180, dtype=np.uint8))
    content = {"heat": (heatmap,), "bars": (bars,), "source": (source,)}
    graph = SceneGraph.from_layout((960, 540), GridLayout(columns=3), content)
    output = graph.render(_frame())
    assert output.shape == (540, 960, 3)
    assert output.sum() > 0


def test_scene_graph_accepts_dynamic_layout_transition_sample() -> None:
    from dft_studio.cinema.layouts import LayoutTransition

    content = {"main": (_plot("main"),), "small": (_plot("small"),)}
    start = GridLayout(columns=2).resolve(content)
    end = HeroWithInsetsLayout("main").resolve(content)
    transition = LayoutTransition(start, end)
    graph = SceneGraph.from_layout((960, 540), GridLayout(columns=2), content)
    positions = transition.sample(0.8)
    output = graph.render(_frame(), positions)
    assert output.shape == (540, 960, 3)



def test_scene_graph_caches_static_node_raster_between_frames() -> None:
    content = {"main": (_plot("static"),)}
    graph = SceneGraph.from_layout((960, 540), GridLayout(columns=1), content)
    first = graph.render(_frame(time=0.0))
    second = graph.render(_frame(time=1.0))

    assert np.array_equal(first, second)
    assert graph.static_cache_stats.misses == 1
    assert graph.static_cache_stats.hits == 1
    assert graph.static_cache_stats.entries == 1


def test_scene_graph_does_not_cache_time_revealed_plots() -> None:
    x = np.linspace(0.0, 1.0, 100)
    node = PlotNode(
        "revealed",
        (PlotSeries("line", x, np.sin(2*np.pi*x)),),
        reveal_start_seconds=0.0,
        reveal_end_seconds=2.0,
    )
    graph = SceneGraph.from_layout((960, 540), GridLayout(columns=1), {"main": (node,)})
    graph.render(_frame(time=0.5))
    graph.render(_frame(time=1.5))

    assert graph.static_cache_stats.entries == 0
    assert graph.static_cache_stats.hits == 0
    assert graph.static_cache_stats.misses == 0


def test_static_raster_cache_respects_memory_limit() -> None:
    graph = SceneGraph.from_layout(
        (320, 180),
        GridLayout(columns=1),
        {"main": (_plot("static"),)},
        static_cache_max_bytes=1024,
    )
    graph.render(_frame(320, 180))
    graph.render(_frame(320, 180, time=1.0))

    assert graph.static_cache_stats.entries == 0
    assert graph.static_cache_stats.bytes_used == 0


def test_polyline_reveal_starts_empty_and_rejects_incomplete_timing() -> None:
    from dft_studio.cinema.layouts import NormalizedRect
    from dft_studio.cinema.scene_graph import PolylineNode, SceneGraph, ViewportSpec

    line = PolylineNode(
        "revealed-line",
        np.array([[0.0, 0.5], [0.5, 0.1], [1.0, 0.5]]),
        reveal_start_seconds=2.0,
        reveal_end_seconds=4.0,
    )
    graph = SceneGraph(
        (960, 540),
        (ViewportSpec("main", NormalizedRect(0, 0, 1, 1), (line,)),),
    )
    before = graph.render(_frame(time=1.0))
    middle = graph.render(_frame(time=3.0))
    assert before.sum() == 0
    assert middle.sum() > 0

    with pytest.raises(ValueError, match="configured together"):
        PolylineNode("bad", np.array([[0.0, 0.0], [1.0, 1.0]]), reveal_start_seconds=1.0)
