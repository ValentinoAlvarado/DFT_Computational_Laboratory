"""Scene 12: dispersive PDEs, Drude media, directed graphs and orbital finale.

Render command:
    uv run manim -qh \
        production/manim/v5/scene_12_pdes_metamaterials_graphs_finale.py \
        Scene12PDEsMetamaterialsGraphsFinale
Target: 1920x1080, 60 FPS, exactly 225 seconds / 13,500 frames.
"""
from __future__ import annotations

from manim import (
    DOWN,
    UP,
    Arrow,
    Axes,
    Circle,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    GrowFromCenter,
    LEFT,
    Line,
    MathTex,
    Rectangle,
    Rotate,
    Scene,
    Text,
    Transform,
    VGroup,
    VMobject,
    config,
)


import numpy as np

from dft_studio.experiments.scene_12_pdes_metamaterials_graphs import (
    SCENE_DURATION_SECONDS,
    SCENE_FRAME_COUNT,
    SCENE_FRAME_RATE,
    SHOT_DURATIONS,
    drude_response,
    evanescent_wave_numbers,
    fractional_lattice_diffusion,
    gabor_uncertainty_product,
    nlse_bright_soliton,
    orbital_representations,
    real_surface_wave_number,
    rosette_directed_graph_ght,
    transparency_inventory,
    variable_mass_hamiltonian,
    von_neumann_spectral_radius,
    von_neumann_threshold,
)

config.pixel_width = 1920
config.pixel_height = 1080
config.frame_rate = SCENE_FRAME_RATE

BG = "#0B101B"
PANEL = "#111B2B"
WHITE = "#F8FAFC"
MUTED = "#94A3B8"
CYAN = "#38BDF8"
GREEN = "#10B981"
CORAL = "#F43F5E"
AMBER = "#F59E0B"
VIOLET = "#A78BFA"
GRID = "#26384B"


def title(value: str, size: int = 28, color: str = WHITE) -> Text:
    return Text(value, font_size=size, color=color, weight="BOLD")


def label(value: str, size: int = 18, color: str = MUTED) -> Text:
    return Text(value, font_size=size, color=color)


def equation(value: str, scale: float = 0.55, color: str = WHITE) -> MathTex:
    return MathTex(value, color=color).scale(scale)


def curve(axes: Axes, x: np.ndarray, y: np.ndarray, color: str) -> VMobject:
    points = [
        axes.c2p(float(xi), float(yi))
        for xi, yi in zip(x, y, strict=True)
    ]
    graph = VMobject().set_points_as_corners(points)
    return graph.set_stroke(color=color, width=2.8)


def panel(name: str, width: float, height: float, center: list[float]) -> VGroup:
    frame = Rectangle(
        width=width,
        height=height,
        fill_color=PANEL,
        fill_opacity=0.82,
        stroke_color=GRID,
    ).move_to(center)
    heading = label(name, 16).move_to(
        np.array(center) + UP * (height / 2 - 0.22)
    )
    return VGroup(frame, heading)


class Scene12PDEsMetamaterialsGraphsFinale(Scene):
    """Five shots with a fixed 44+42+42+48+49 second time budget."""

    def construct(self) -> None:
        assert sum(SHOT_DURATIONS) == SCENE_DURATION_SECONDS == 225.0
        assert SCENE_FRAME_COUNT == 13_500
        self.camera.background_color = BG
        self.shot1()
        self.shot2()
        self.shot3()
        self.shot4()
        self.shot5()

    def shot1(self) -> None:
        entry = VGroup(
            title("FRONTERA TEÓRICA FINAL", 26),
            label("NLSE     DRUDE     VON NEUMANN     GFT / GHT", 22, CYAN),
            equation(r"i\partial_tu+\partial_{xx}u=\lambda|u|^2u", 0.62),
        ).arrange(DOWN, buff=0.35)
        self.play(FadeIn(entry), run_time=2)
        self.play(FadeOut(entry), run_time=2)

        heading = title(
            "E12.1  |  EDPs DISPERSIVAS Y SISTEMAS CUÁNTICOS"
        ).to_edge(UP)
        axes = Axes(
            x_range=[-7, 7, 2],
            y_range=[0, 1.15, 0.5],
            x_length=5.8,
            y_length=2.7,
            axis_config={"color": MUTED, "include_numbers": False},
            tips=False,
        ).move_to([-3.55, 0.0, 0])
        x = np.linspace(-7, 7, 700)
        initial = np.abs(nlse_bright_soliton(x, 0.0))
        shifted = np.abs(nlse_bright_soliton(x, 0.0, x0=1.35))
        soliton = curve(axes, x, initial, CYAN)
        soliton_shifted = curve(axes, x, shifted, GREEN)
        nls_formula = equation(
            r"iu_t+\frac12u_{xx}+|u|^2u=0", 0.52
        ).move_to([-3.4, -2.0, 0])

        methods = VGroup(
            panel("NEUMANN · BAJA REGULARIDAD", 5.7, 1.15, [3.35, 1.15, 0]),
            equation(r"H^1+\mathrm{Littlewood\!-\!Paley}", 0.46).move_to(
                [3.35, 1.22, 0]
            ),
            equation(r"O(\tau\log^2(1/\tau)+N^{-1})", 0.42).move_to(
                [3.35, 0.72, 0]
            ),
            panel("TDSE · MASA EFECTIVA VARIABLE", 5.7, 1.25, [3.35, -0.55, 0]),
            equation(r"i\hbar\partial_t\psi=\hat H(m(x),V)\psi", 0.43).move_to(
                [3.35, -0.5, 0]
            ),
            label("Krylov / WKBJ · método descrito en la fuente", 14, AMBER).move_to(
                [3.35, -1.03, 0]
            ),
        )
        lattice_label = label(
            "RETÍCULA FRACCIONARIA  ℓᵖ(ℤ)  ·  DIFUSIÓN", 16, VIOLET
        ).to_edge(DOWN)
        lattice_formula = equation(
            r"\widehat u_t=e^{-Dt[4\sin^2(\theta/2)]^{\alpha/2}}\widehat u_0",
            0.42,
        ).next_to(lattice_label, UP)

        mass_grid = np.linspace(-4, 4, 64)
        effective_mass = 1 + 0.18 * np.exp(-(mass_grid**2))
        variable_mass_hamiltonian(
            effective_mass,
            np.zeros_like(effective_mass),
            float(mass_grid[1] - mass_grid[0]),
        )
        impulse = np.eye(1, 64, 32).ravel()
        fractional_lattice_diffusion(impulse, [0.0, 0.5, 1.0], alpha=1.4)

        self.play(
            FadeIn(heading),
            FadeIn(axes),
            FadeIn(nls_formula),
            run_time=3,
        )
        self.play(Create(soliton), run_time=7)
        self.play(Transform(soliton, soliton_shifted), run_time=4)
        self.play(FadeIn(methods), run_time=7)
        self.play(
            FadeIn(lattice_label),
            FadeIn(lattice_formula),
            run_time=4,
        )
        self.wait(13)
        self.play(
            FadeOut(
                VGroup(
                    heading,
                    axes,
                    soliton,
                    nls_formula,
                    methods,
                    lattice_label,
                    lattice_formula,
                )
            ),
            run_time=2,
        )

    def shot2(self) -> None:
        heading = title(
            "E12.2  |  INTERFACES DE DRUDE Y ESTABILIDAD ESPACIAL", 26
        ).to_edge(UP)
        omega = np.linspace(0.38, 2.6, 280)
        epsilon = drude_response(omega, np.sqrt(2.0), 0.0).real
        mu = drude_response(omega, np.sqrt(2.0), 0.0).real
        drude_axes = Axes(
            x_range=[0.4, 2.6, 0.5],
            y_range=[-5, 2, 1],
            x_length=5.3,
            y_length=2.7,
            axis_config={"color": MUTED, "include_numbers": False},
            tips=False,
        ).move_to([-3.35, -0.1, 0])
        drude = VGroup(
            drude_axes,
            curve(drude_axes, omega, epsilon, AMBER),
            curve(drude_axes, omega, mu, CYAN),
            DashedLine(
                drude_axes.c2p(0.4, -1),
                drude_axes.c2p(2.6, -1),
                color=CORAL,
            ),
            Dot(drude_axes.c2p(1.0, -1.0), color=CORAL),
            label("εr = μr = −1  ·  interfaz Drude", 15, AMBER).move_to(
                [-3.35, -2.05, 0]
            ),
            label("autovalor embebido · respuesta ∝ t", 13, CORAL).move_to(
                [-3.35, -2.45, 0]
            ),
        )

        gamma = 25.0
        xi = np.linspace(-np.pi, np.pi, 401)
        stable = von_neumann_spectral_radius(xi, gamma, 0.240)
        unstable = von_neumann_spectral_radius(xi, gamma, 0.239)
        stability_axes = Axes(
            x_range=[-np.pi, np.pi, np.pi],
            y_range=[0.95, 1.16, 0.05],
            x_length=5.3,
            y_length=2.7,
            axis_config={"color": MUTED, "include_numbers": False},
            tips=False,
        ).move_to([3.35, -0.1, 0])
        stability = VGroup(
            stability_axes,
            curve(stability_axes, xi, stable, GREEN),
            curve(stability_axes, xi, unstable, CORAL),
            DashedLine(
                stability_axes.c2p(-np.pi, 1.0),
                stability_axes.c2p(np.pi, 1.0),
                color=WHITE,
            ),
            label("ρ(G(ξ)) · γ = 25 · σ* = 0.24", 15, GREEN).move_to(
                [3.35, -2.05, 0]
            ),
        )
        threshold = equation(
            r"\sigma\geq\frac14-\frac{1}{4\gamma},"
            r"\qquad\gamma=(\tau/h)^2",
            0.48,
        ).move_to([0, 2.35, 0])
        legend = VGroup(
            label("σ = 0.240  estable", 15, GREEN),
            label("σ = 0.239  inestable", 15, CORAL),
        ).arrange(DOWN, aligned_edge=LEFT).move_to([0, -2.55, 0])
        von_neumann_threshold(gamma)

        self.play(FadeIn(heading), FadeIn(threshold), run_time=3)
        self.play(FadeIn(drude), run_time=7)
        self.play(FadeIn(stability), run_time=7)
        self.play(FadeIn(legend), run_time=3)
        self.wait(20)
        self.play(
            FadeOut(VGroup(heading, threshold, drude, stability, legend)),
            run_time=2,
        )

    def shot3(self) -> None:
        heading = title(
            "E12.3  |  RESIDUOS, ONDAS Y GRAFOS DIRIGIDOS", 27
        ).to_edge(UP)
        omega = 2.0
        depth = 18.0
        real_k = real_surface_wave_number(omega, depth)
        evanescent = evanescent_wave_numbers(omega, depth, 4)
        graph_demo = rosette_directed_graph_ght()

        dispersion = equation(
            r"\omega^2=gk\tanh(kh),\quad k\in\mathbb{R}", 0.52
        ).move_to([-3.2, 1.8, 0])
        roots = VGroup(
            label(f"raíz propagante: k={real_k:.4f} m⁻¹", 16, CYAN),
            label("raíces evanescentes: k=iκₙ", 16, AMBER),
            label("κₙ = " + " · ".join(f"{k:.3f}" for k in evanescent), 13),
        ).arrange(DOWN, aligned_edge=LEFT).move_to([-3.2, 0.75, 0])
        structures = VGroup(
            panel("RESIDUOS Y ESTRUCTURAS", 5.8, 1.2, [-3.2, -1.15, 0]),
            equation(
                r"\mathrm{Fluegge}\ (8^o)\quad|\quad"
                r"\mathrm{Pasternak}\quad|\quad\mathrm{SLIM}",
                0.37,
            ).move_to([-3.2, -1.05, 0]),
            label("polos reales: viajeras · polos imaginarios: evanescentes", 12).move_to(
                [-3.2, -1.55, 0]
            ),
        )

        grid = VGroup()
        xs = np.linspace(1.0, 5.8, 9)
        ys = np.linspace(-1.55, 1.45, 7)
        for x in xs:
            for y0, y1 in zip(ys[:-1], ys[1:], strict=True):
                grid.add(Line([x, y0, 0], [x, y1, 0], color=GRID))
        for y in ys:
            for x0, x1 in zip(xs[:-1], xs[1:], strict=True):
                grid.add(Line([x0, y, 0], [x1, y, 0], color=GRID))

        arrows = VGroup()
        for index in range(21):
            x0 = 1.0 + (index % 7) * 0.8
            y0 = -1.35 + (index % 5) * 0.6
            arrows.add(
                Arrow(
                    [x0, y0, 0],
                    [min(5.8, x0 + 0.45), min(1.45, y0 + 0.3), 0],
                    buff=0,
                    color=GREEN,
                )
            )
        graph_labels = VGroup(
            label("MIDTOWN MANHATTAN · GFT / GHT", 15, WHITE).move_to(
                [3.4, 1.9, 0]
            ),
            label("1,970 aristas originales (fuente)", 13).move_to(
                [2.45, -1.95, 0]
            ),
            label("+252 aristas añadidas (fuente)", 13, GREEN).move_to(
                [4.55, -1.95, 0]
            ),
            label(
                f"Modelo S1: {graph_demo.added_cycle_edges} ciclos añadidos",
                12,
                VIOLET,
            ).move_to([3.5, -2.42, 0]),
        )
        graph_visual = VGroup(grid, arrows, graph_labels)

        self.play(FadeIn(heading), FadeIn(dispersion), run_time=3)
        self.play(FadeIn(roots), run_time=4)
        self.play(FadeIn(structures), run_time=4)
        self.play(Create(grid), run_time=8)
        self.play(FadeIn(arrows), FadeIn(graph_labels), run_time=7)
        self.wait(14)
        self.play(
            FadeOut(
                VGroup(
                    heading,
                    dispersion,
                    roots,
                    structures,
                    graph_visual,
                )
            ),
            run_time=2,
        )

    def shot4(self) -> None:
        heading = title(
            "E12.4  |  LÍMITES INFRANQUEABLES Y TRANSPARENCIA", 27
        ).to_edge(UP)
        time = np.linspace(-4, 4, 300)
        gaussian = np.exp(-(time**2) / 2)
        time_axes = Axes(
            x_range=[-4, 4, 2],
            y_range=[0, 1.1, 0.5],
            x_length=4.4,
            y_length=2.0,
            axis_config={"color": MUTED, "include_numbers": False},
            tips=False,
        ).move_to([-3.65, 0.9, 0])
        frequency_axes = Axes(
            x_range=[-4, 4, 2],
            y_range=[0, 1.1, 0.5],
            x_length=4.4,
            y_length=2.0,
            axis_config={"color": MUTED, "include_numbers": False},
            tips=False,
        ).move_to([3.65, 0.9, 0])
        uncertainty = equation(
            r"\sigma_t\sigma_\omega\geq\frac12", 0.7, AMBER
        ).move_to([0, 1.55, 0])
        equality = label(
            f"Gaussiana óptima · σt σω = {gabor_uncertainty_product(1):.2f}",
            15,
            GREEN,
        ).move_to([0, -0.4, 0])
        rayleigh = label(
            "Rayleigh: Δf=1/T  ·  DPSS: concentración espectral", 13
        ).move_to([0, -0.92, 0])
        frontier = label(
            "Concentración 2D no convexa  ·  CDI: mal condicionamiento",
            12,
            CORAL,
        ).move_to([0, -1.4, 0])
        gaussian_visual = VGroup(
            time_axes,
            curve(time_axes, time, gaussian, CYAN),
            frequency_axes,
            curve(frequency_axes, time, gaussian, VIOLET),
            uncertainty,
            equality,
            rayleigh,
            frontier,
        )

        inventory = transparency_inventory()
        cards = VGroup(
            panel("FUENTES PRIMARIAS", 3.6, 2.35, [-4, -2.5, 0]),
            panel("PUENTES CLÁSICOS", 3.6, 2.35, [0, -2.5, 0]),
            panel("MEDICIONES REALES", 3.6, 2.35, [4, -2.5, 0]),
            label("57 PDFs + 1 repositorio GitHub", 13, CYAN).move_to(
                [-4, -2.15, 0]
            ),
            label("Calor: referencias 1807 / 1822", 13, CORAL).move_to(
                [0, -2.15, 0]
            ),
            label("4 imágenes Nautilus", 13, AMBER).move_to([4, -2.15, 0]),
            label(
                f"{inventory['total_resources']} recursos: "
                f"{inventory['documentary_and_visual_files']} archivos "
                "+ 1 repositorio",
                14,
                GREEN,
            ).move_to([0, -3.0, 0]),
            label(
                "Lagunas: tablas Z elementales · fuente primaria de Gabor",
                11,
                CORAL,
            ).move_to([0, -3.45, 0]),
        )

        self.play(FadeIn(heading), FadeIn(gaussian_visual), run_time=5)
        self.play(FadeIn(cards), run_time=8)
        self.wait(33)
        self.play(FadeOut(VGroup(heading, gaussian_visual, cards)), run_time=2)

    def shot5(self) -> None:
        heading = title(
            "SÍNTESIS ORBITAL  |  SEIS REPRESENTACIONES, UNA ESTRUCTURA",
            25,
        ).to_edge(UP)
        orbit = Circle(radius=2.15, color=GRID, stroke_width=2)
        inner = Circle(radius=1.2, color=MUTED, stroke_opacity=0.5)
        colors = (CYAN, AMBER, GREEN, VIOLET, CORAL, WHITE)
        captions = orbital_representations()
        formulae = (
            r"\sum_kc_ke^{ik\omega_0t}",
            r"X(\omega)=\int x(t)e^{-i\omega t}dt",
            r"X=F_Nx",
            r"z(t)=\sum_kc_ke^{ik\omega_0t}",
            r"\mathrm{STFT}\{x\}",
            r"X(z)=\sum_nx[n]z^{-n}",
        )
        nodes = VGroup()
        names = VGroup()
        formula_labels = VGroup()
        for index, caption in enumerate(captions):
            angle = 2 * np.pi * index / len(captions) - np.pi / 2
            position = np.array(
                [2.15 * np.cos(angle), 2.15 * np.sin(angle), 0]
            )
            nodes.add(Dot(position, radius=0.1, color=colors[index]))
            names.add(
                label(caption, 13, colors[index]).move_to(position * 1.35)
            )
            formula_labels.add(
                equation(formulae[index], 0.22, colors[index]).move_to(
                    position * 1.02
                )
            )

        center = VGroup(
            title("FOURIER", 34),
            label("cambio de base · estructura invariante", 13),
        ).arrange(DOWN)
        heat = equation(
            r"\partial_tu=\alpha\,\partial_{xx}u", 0.52, AMBER
        ).move_to([0, -3.0, 0])
        bookend = label(
            "DEL CALOR AL PLANO COMPLEJO · Y DE REGRESO", 13
        ).move_to([0, -3.48, 0])
        ending = title("EL ESPECTRO Y EL PLANO COMPLEJO", 32)
        ending_subtitle = label("fin", 15).next_to(ending, DOWN)

        self.play(FadeIn(heading), Create(orbit), Create(inner), FadeIn(center), run_time=5)
        self.play(*[GrowFromCenter(node) for node in nodes], run_time=7)
        self.play(
            *[FadeIn(name) for name in names],
            *[FadeIn(formula_label) for formula_label in formula_labels],
            FadeIn(heat),
            FadeIn(bookend),
            run_time=9,
        )
        self.play(
            Rotate(VGroup(orbit, inner, nodes, names, formula_labels), angle=2 * np.pi),
            run_time=16,
        )
        self.play(
            FadeOut(
                VGroup(
                    heading,
                    orbit,
                    inner,
                    nodes,
                    names,
                    formula_labels,
                    center,
                    heat,
                    bookend,
                )
            ),
            run_time=4,
        )
        self.play(FadeIn(ending), FadeIn(ending_subtitle), run_time=4)
        self.wait(2)
        self.play(
            FadeOut(VGroup(ending, ending_subtitle)),
            run_time=2,
        )
