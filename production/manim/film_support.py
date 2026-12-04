from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from manim import (  # noqa: I001
    BLUE,
    BLUE_D,
    BLUE_E,
    DEGREES,
    DOWN,
    GREEN,
    PURPLE,
    RED,
    YELLOW,
    Arrow,
    Axes,
    Circle,
    ComplexPlane,
    Dot,
    FadeIn,
    FadeOut,
    Line,
    MathTex,
    RoundedRectangle,
    Scene,
    Square,
    Surface,
    Text,
    ThreeDAxes,
    VGroup,
    Write,
    interpolate_color,
)


DATA_PATH = Path(__file__).with_name("film_data.json")
with DATA_PATH.open("r", encoding="utf-8") as data_file:
    CATALOG = json.load(data_file)
CLIPS = {clip["id"]: clip for clip in CATALOG["clips"]}


def get_clip(clip_id: str) -> dict:
    if clip_id not in CLIPS:
        raise KeyError(f"Clip not found in film_data.json: {clip_id}")
    return CLIPS[clip_id]


def _complex_plane(clip: dict) -> VGroup:
    plane = ComplexPlane(
        x_range=[-1.5, 1.5, 0.5],
        y_range=[-1.5, 1.5, 0.5],
        background_line_style={"stroke_opacity": 0.35},
    ).scale(0.68)
    origin = plane.n2p(0)
    radius = float(np.linalg.norm(plane.n2p(1 + 0j) - origin))
    circle = Circle(radius=radius, color=YELLOW).move_to(origin)
    objects = [plane, circle]

    if clip["visual"] == "pole_zero":
        points = [
            (0.55 + 0.25j, GREEN),
            (0.78 - 0.18j, GREEN),
            (1.12 + 0.18j, RED),
            (-0.65 + 0.38j, PURPLE),
        ]
        for value, color in points:
            objects.append(Dot(plane.n2p(value), color=color, radius=0.075))
    else:
        for index in range(8):
            angle = 2 * np.pi * index / 8
            end = plane.n2p(np.exp(1j * angle))
            objects.append(Arrow(origin, end, buff=0, color=BLUE, stroke_width=3))

    return VGroup(*objects)


def _waveform() -> VGroup:
    axes = Axes(
        x_range=[0, 2 * np.pi, np.pi / 2],
        y_range=[-1.6, 1.6, 0.8],
        x_length=5.8,
        y_length=3.1,
        tips=False,
    )
    graph_a = axes.plot(
        lambda x: np.sin(2 * x) + 0.22 * np.sin(7 * x),
        x_range=[0, 2 * np.pi],
        color=BLUE,
        use_smoothing=True,
    )
    graph_b = axes.plot(
        lambda x: 0.72 * np.sin(2 * x),
        x_range=[0, 2 * np.pi],
        color=YELLOW,
        use_smoothing=True,
    )
    return VGroup(axes, graph_a, graph_b)


def _spectrum() -> VGroup:
    axes = Axes(
        x_range=[0, 10, 1],
        y_range=[0, 1.5, 0.5],
        x_length=5.8,
        y_length=3.0,
        tips=False,
    )
    values = [0.12, 0.18, 0.92, 0.14, 0.28, 0.72, 0.11, 0.35, 0.16, 0.08]
    bars = VGroup()
    for index, value in enumerate(values):
        x_value = index + 0.5
        bars.add(
            Line(
                axes.c2p(x_value, 0),
                axes.c2p(x_value, value),
                color=BLUE,
                stroke_width=7,
            )
        )
    envelope = axes.plot(
        lambda x: 1.05 / (1 + 0.6 * (x - 2.5) ** 2),
        x_range=[0, 10],
        color=YELLOW,
        stroke_width=2,
    )
    return VGroup(axes, bars, envelope)


def _comparison() -> VGroup:
    axes = Axes(
        x_range=[0, 10, 2],
        y_range=[-1.3, 1.3, 0.5],
        x_length=5.8,
        y_length=3.0,
        tips=False,
    )
    first = axes.plot(
        lambda x: np.sin(1.3 * x),
        x_range=[0, 10],
        color=BLUE,
    )
    second = axes.plot(
        lambda x: 0.65 * np.sin(1.3 * x) * np.exp(-0.12 * x),
        x_range=[0, 10],
        color=YELLOW,
    )
    return VGroup(axes, first, second)


def _matrix() -> VGroup:
    cells = VGroup()
    for row in range(7):
        for col in range(7):
            value = (np.sin((row + 1) * (col + 2) * 0.61) + 1) / 2
            square = Square(side_length=0.37, stroke_width=0.45)
            square.set_fill(
                interpolate_color(BLUE_E, YELLOW, float(value)),
                opacity=0.95,
            )
            square.move_to(
                np.array([col * 0.41 - 1.23, 1.23 - row * 0.41, 0])
            )
            cells.add(square)
    return cells


def _heatmap() -> VGroup:
    cells = VGroup()
    size = 9
    for row in range(size):
        for col in range(size):
            ridge = np.exp(-((row - col) ** 2) / 7.0)
            modulation = (np.sin(row * 0.8) + 1) * 0.18
            value = min(1.0, max(0.0, ridge * 0.72 + modulation))
            square = Square(side_length=0.31, stroke_width=0.35)
            square.set_fill(
                interpolate_color(BLUE_E, YELLOW, float(value)),
                opacity=0.96,
            )
            square.move_to(
                np.array([col * 0.345 - 1.38, 1.38 - row * 0.345, 0])
            )
            cells.add(square)
    return cells


def _flow() -> VGroup:
    labels = ["Tiempo", "Operador", "Frecuencia"]
    boxes = VGroup()
    for index, label in enumerate(labels):
        rectangle = RoundedRectangle(
            width=1.55,
            height=0.85,
            corner_radius=0.10,
            stroke_color=[BLUE, PURPLE, GREEN][index],
            stroke_width=2,
            fill_opacity=0.12,
        )
        rectangle.move_to(np.array([(index - 1) * 2.0, 0.15, 0]))
        text = Text(label, font_size=18).move_to(rectangle.get_center())
        boxes.add(VGroup(rectangle, text))
    arrows = VGroup(
        Arrow(
            boxes[0].get_right(),
            boxes[1].get_left(),
            buff=0.08,
            color=YELLOW,
        ),
        Arrow(
            boxes[1].get_right(),
            boxes[2].get_left(),
            buff=0.08,
            color=YELLOW,
        ),
    )
    return VGroup(boxes, arrows)


def _network() -> VGroup:
    nodes = VGroup()
    edges = VGroup()
    count = 10
    points = []
    for index in range(count):
        angle = 2 * np.pi * index / count
        points.append(
            np.array([1.65 * np.cos(angle), 1.28 * np.sin(angle), 0])
        )
    for index, point in enumerate(points):
        edges.add(
            Line(
                point,
                points[(index + 1) % count],
                color=BLUE,
                stroke_width=2,
            )
        )
        if index % 2 == 0:
            edges.add(
                Line(
                    point,
                    points[(index + 3) % count],
                    color=PURPLE,
                    stroke_width=1.5,
                )
            )
        node_color = YELLOW if index % 3 == 0 else GREEN
        nodes.add(Dot(point, radius=0.095, color=node_color))
    return VGroup(edges, nodes)


def _surface(scene: Scene) -> VGroup:
    axes = ThreeDAxes(
        x_range=[-3, 3, 1],
        y_range=[-3, 3, 1],
        z_range=[-0.5, 1.5, 0.5],
        x_length=5.2,
        y_length=4.2,
        z_length=2.4,
    )
    scene.set_camera_orientation(
        phi=68 * DEGREES,
        theta=-48 * DEGREES,
        zoom=0.82,
    )
    surface = Surface(
        lambda u, v: axes.c2p(
            u,
            v,
            np.exp(-0.12 * (u * u + v * v))
            * np.cos(1.7 * np.sqrt(u * u + v * v)),
        ),
        u_range=[-3, 3],
        v_range=[-3, 3],
        resolution=(16, 16),
        fill_opacity=0.90,
        checkerboard_colors=[BLUE_D, PURPLE],
    )
    return VGroup(axes, surface)


def build_visual(scene: Scene, clip: dict) -> VGroup:
    visual_type = clip["visual"]
    if visual_type in {"unit_circle", "pole_zero"}:
        visual = _complex_plane(clip)
    elif visual_type == "waveform":
        visual = _waveform()
    elif visual_type == "spectrum":
        visual = _spectrum()
    elif visual_type == "comparison":
        visual = _comparison()
    elif visual_type == "matrix":
        visual = _matrix()
    elif visual_type == "heatmap":
        visual = _heatmap()
    elif visual_type == "flow":
        visual = _flow()
    elif visual_type == "network":
        visual = _network()
    elif visual_type == "surface":
        visual = _surface(scene)
    else:
        raise ValueError(f"Unsupported visual kind: {visual_type}")

    visual.scale_to_fit_width(6.25)
    visual.scale_to_fit_height(4.15)
    visual.move_to(np.array([-3.35, -0.15, 0]))
    return visual


def _wrap_text(text: str, width: int = 37) -> str:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if len(candidate) > width and current:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return "\n".join(lines)


def _stage_block(label: str, body: str) -> VGroup:
    heading = Text(label, font_size=18, color=YELLOW)
    paragraph = Text(
        _wrap_text(body),
        font_size=20,
        line_spacing=0.85,
    )
    paragraph.scale_to_fit_width(4.65)
    paragraph.scale_to_fit_height(2.35)
    return VGroup(heading, paragraph).arrange(DOWN, buff=0.35)


def render_clip(scene: Scene, clip_id: str) -> None:
    clip = get_clip(clip_id)
    title = Text(str(clip["title"]).upper(), font_size=30, weight="BOLD")
    title.scale_to_fit_width(12.6)
    title.to_edge(np.array([0, 1, 0]), buff=0.28)

    subtitle = Text(str(clip["subtitle"]), font_size=20)
    subtitle.scale_to_fit_width(12.4)
    subtitle.next_to(title, np.array([0, -1, 0]), buff=0.13)

    visual = build_visual(scene, clip)
    equation = MathTex(str(clip["equation"]))
    equation.scale_to_fit_width(6.1)
    equation.to_edge(np.array([0, -1, 0]), buff=0.55)
    equation.shift(np.array([-3.1, 0, 0]))

    panel = RoundedRectangle(
        width=5.55,
        height=4.25,
        corner_radius=0.12,
        stroke_color=BLUE,
        stroke_width=1.8,
        fill_color=BLUE_E,
        fill_opacity=0.13,
    ).move_to(np.array([3.45, -0.15, 0]))

    footer = Text(
        f"DFT-STUDIO  •  {clip['id']}  •  {clip['evidence']}",
        font_size=12,
    )
    footer.scale_to_fit_width(5.7)
    footer.to_edge(np.array([0, -1, 0]), buff=0.16)
    footer.shift(np.array([3.35, 0, 0]))

    scene.play(Write(title), run_time=1.2)
    scene.play(FadeIn(subtitle), run_time=1.2)
    scene.play(FadeIn(visual), run_time=4.8)
    scene.play(Write(equation), run_time=2.8)
    scene.play(FadeIn(panel), FadeIn(footer), run_time=1.0)

    stages = [
        ("01  FENÓMENO", str(clip["stage1"])),
        ("02  MODELO", str(clip["stage2"])),
        ("03  INTERPRETACIÓN", str(clip["stage3"])),
    ]
    current = None
    for label, body in stages:
        block = _stage_block(label, body).move_to(
            np.array([3.45, -0.15, 0])
        )
        if current is None:
            scene.play(FadeIn(block), run_time=1.2)
        else:
            scene.play(FadeOut(current), FadeIn(block), run_time=1.2)
        scene.wait(5.4)
        current = block

    conclusion = Text(str(clip["result"]), font_size=18, color=YELLOW)
    conclusion.scale_to_fit_width(5.0)
    conclusion.move_to(np.array([3.45, -0.15, 0]))
    scene.play(FadeOut(current), FadeIn(conclusion), run_time=1.8)
    scene.wait(4.9)
