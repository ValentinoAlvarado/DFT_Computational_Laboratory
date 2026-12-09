"""Manim scenes for corrected V4.4 working cards M11.1-M11.4."""

from __future__ import annotations

import numpy as np
from manim import (
    BLUE,
    GREEN,
    ORANGE,
    PURPLE,
    TEAL,
    WHITE,
    YELLOW,
    Axes,
    Arrow,
    Circle,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    Line,
    MathTex,
    Rectangle,
    Scene,
    Text,
    VGroup,
    VMobject,
    Write,
)

from production.manim.v4.models import (
    graph_hilbert_multiplier,
    von_neumann_sigma_threshold,
)


def _curve(axes: Axes, xs: np.ndarray, ys: np.ndarray, color=BLUE) -> VMobject:
    points = [axes.c2p(float(x), float(y)) for x, y in zip(xs, ys, strict=True)]
    curve = VMobject()
    curve.set_points_as_corners(points)
    curve.set_stroke(color=color, width=2.5)
    return curve


class V4_M11_1_NLSETDSEAndFractionalLattice(Scene):
    """Three separate operator examples: NLSE, variable-mass TDSE, and l^p(Z)."""

    def construct(self) -> None:
        title = Text(
            "M11.1 | EDPs DISPERSIVAS, CUÁNTICAS Y FRACCIONARIAS",
            font_size=22,
            weight="BOLD",
        )
        title.to_edge(np.array([0, 1, 0]))

        left_axes = Axes(
            x_range=[-5, 5, 2],
            y_range=[0, 1.2, 0.5],
            x_length=3.3,
            y_length=1.55,
            tips=False,
            axis_config={"include_numbers": False},
        ).move_to(np.array([-4.0, 0.75, 0]))
        x = np.linspace(-4.5, 4.5, 400)
        soliton_profile = 1 / np.cosh(x)
        soliton = _curve(left_axes, x, soliton_profile, BLUE)
        left_label = Text("NLSE cúbica · Neumann · H¹", font_size=14, color=BLUE)
        left_label.move_to(np.array([-4.0, 1.95, 0]))
        left_formula = MathTex(r"i\partial_tu+\partial_x^2u=\pm|u|^2u")
        left_formula.scale(0.43).move_to(np.array([-4.0, -0.45, 0]))
        left_note = Text(
            "Perfil localizado esquemático",
            font_size=11,
            color=YELLOW,
        ).move_to(np.array([-4.0, -1.05, 0]))

        middle_box = Rectangle(width=3.15, height=2.0, color=TEAL, fill_opacity=0.08)
        middle_box.move_to(np.array([0.0, 0.75, 0]))
        domain = Line(
            np.array([-1.3, 0.45, 0]),
            np.array([1.3, 0.45, 0]),
            color=WHITE,
            stroke_width=3,
        )
        mass = VGroup(
            *[
                Dot(
                    np.array([-1.1 + 0.22 * i, 0.45 + 0.12 * np.sin(i), 0]),
                    color=YELLOW,
                    radius=0.035,
                )
                for i in range(11)
            ]
        )
        pml_left = Rectangle(width=0.45, height=0.8, color=ORANGE, fill_opacity=0.18)
        pml_right = Rectangle(width=0.45, height=0.8, color=ORANGE, fill_opacity=0.18)
        pml_left.move_to(np.array([-1.15, 0.95, 0]))
        pml_right.move_to(np.array([1.15, 0.95, 0]))
        middle_label = Text("TDSE · masa variable · PML", font_size=14, color=TEAL)
        middle_label.move_to(np.array([0.0, 1.95, 0]))
        middle_formula = MathTex(r"\partial_tu=\frac{ih}{2m(x)|a|}\partial_x^2u")
        middle_formula.scale(0.42).move_to(np.array([0.0, -0.45, 0]))
        middle_note = Text("Krylov + WKBJ · dominio acotado", font_size=11, color=YELLOW)
        middle_note.move_to(np.array([0.0, -1.05, 0]))

        right_label = Text("Retícula infinita ℓᵖ(ℤ)", font_size=14, color=PURPLE)
        right_label.move_to(np.array([4.0, 1.95, 0]))
        lattice = VGroup()
        node_xs = np.linspace(2.65, 5.35, 8)
        for index, node_x in enumerate(node_xs):
            node = Circle(radius=0.11, color=PURPLE, fill_opacity=0.7)
            node.move_to(np.array([node_x, 0.65 + 0.22 * np.sin(index), 0]))
            lattice.add(node)
            if index:
                lattice.add(
                    Line(
                        lattice[-2].get_center(),
                        node.get_center(),
                        color=PURPLE,
                        stroke_width=1.8,
                    )
                )
        right_formula = MathTex(r"e^{-t\,\mathcal L_\alpha}\quad\text{subordinación}")
        right_formula.scale(0.44).move_to(np.array([4.0, -0.45, 0]))
        right_note = Text("ℓᵖ(ℤ) · álgebra de Banach", font_size=11, color=YELLOW)
        right_note.move_to(np.array([4.0, -1.05, 0]))

        cfl = Text(
            "«Sin CFL» = sin la restricción parabólica τ ~ h²; no significa paso arbitrario",
            font_size=15,
            color=ORANGE,
        ).move_to(np.array([0, -2.25, 0]))

        self.play(
            Write(title), Create(left_axes), Create(soliton),
            FadeIn(left_label), Write(left_formula),
        )
        self.play(FadeIn(left_note), FadeIn(middle_box), Create(domain), FadeIn(mass))
        self.play(
            FadeIn(pml_left), FadeIn(pml_right), FadeIn(middle_label),
            Write(middle_formula), FadeIn(middle_note),
        )
        self.play(FadeIn(lattice), FadeIn(right_label), Write(right_formula), FadeIn(right_note))
        self.play(FadeIn(cfl))
        self.wait(0.7)


class V4_M11_2_DrudeInterfaceAndVonNeumannStability(Scene):
    """Keep the Drude interface phenomenon separate from finite-difference stability."""

    def construct(self) -> None:
        title = Text("M11.2 | DRUDE Y ESTABILIDAD DE VON NEUMANN", font_size=24, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))
        axes = Axes(
            x_range=[0, 4, 1],
            y_range=[0, 4, 1],
            x_length=4.0,
            y_length=2.3,
            tips=False,
            axis_config={"include_numbers": False},
        ).move_to(np.array([-3.2, 0.55, 0]))
        time = np.linspace(0, 4, 100)
        amplitude = time
        growth = _curve(axes, time, amplitude, ORANGE)
        interface = Line(
            np.array([-3.2, -0.8, 0]),
            np.array([-3.2, 1.85, 0]),
            color=TEAL,
            stroke_width=5,
        )
        left_label = Text("Vacío", font_size=15, color=BLUE).move_to(np.array([-4.45, 1.55, 0]))
        right_label = Text("Drude", font_size=15, color=TEAL).move_to(np.array([-1.9, 1.55, 0]))
        growth_note = MathTex(r"\text{amplitud}\propto t\quad\text{(esquema)}")
        growth_note.scale(0.52).move_to(np.array([-3.2, -1.1, 0]))
        drude_eq = MathTex(
            r"\frac{\epsilon_+}{\epsilon_0}=\frac{\mu_+}{\mu_0}=-1"
        ).scale(0.52).move_to(np.array([-3.2, -1.75, 0]))

        gamma = 2.0
        sigma_min = von_neumann_sigma_threshold(gamma)
        xi = np.linspace(-np.pi, np.pi, 300)
        amplification = np.abs(0.5 + 0.5 * np.cos(xi))
        right_axes = Axes(
            x_range=[-np.pi, np.pi, np.pi],
            y_range=[0, 1.4, 0.5],
            x_length=4.8,
            y_length=2.3,
            tips=False,
            axis_config={"include_numbers": False},
        ).move_to(np.array([3.0, 0.55, 0]))
        g_curve = _curve(right_axes, xi, amplification, GREEN)
        threshold = DashedLine(
            right_axes.c2p(-np.pi, 1.0),
            right_axes.c2p(np.pi, 1.0),
            color=YELLOW,
            dash_length=0.1,
        )
        stability_formula = MathTex(
            rf"\sigma\geq\frac14-\frac{{1}}{{4\gamma}}={sigma_min:.3f}"
        ).scale(0.6).move_to(np.array([3.0, -1.25, 0]))
        gamma_note = MathTex(r"\gamma=\frac{c^2\tau^2}{h^2}")
        gamma_note.scale(0.57).move_to(np.array([3.0, -1.9, 0]))
        axes_note = Text(
            "Estabilidad espacial en ξ ≠ polos temporales en z",
            font_size=13,
            color=ORANGE,
        ).move_to(np.array([0, -2.8, 0]))

        self.play(
            Write(title), Create(axes), Create(growth), Create(interface),
            FadeIn(left_label), FadeIn(right_label),
        )
        self.play(
            Write(growth_note), Write(drude_eq), Create(right_axes),
            Create(g_curve), Create(threshold),
        )
        self.play(Write(stability_formula), Write(gamma_note), FadeIn(axes_note))
        self.wait(0.7)


class V4_M11_3_ResiduesAcrossFourPhysicalCapsules(Scene):
    """Four independent application cards with their own spectral/residue structure."""

    def construct(self) -> None:
        title = Text("M11.3 | RESIDUOS EN CUATRO SISTEMAS FÍSICOS", font_size=25, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))
        cards = VGroup()
        card_specs = [
            (
                "Mesa subacuática · Yan et al. (2025)",
                r"\omega^2=gk\tanh(kh)",
                r"\omega^2=-gk_n\tan(k_nh)",
                "±k propagantes · ±ikₙ evanescentes",
                BLUE,
            ),
            (
                "Cascarón Flügge · Tan et al.",
                r"a_8\lambda^8+\cdots+a_0=0",
                r"\text{raíces y residuos}",
                "Ecuación característica de orden 8",
                ORANGE,
            ),
            (
                "Viga Pasternak · Shi et al. (2026)",
                r"v_{cr,ex}=v_{cr}\sqrt{1+\eta_P-\eta_N}",
                r"\text{velocidad crítica}",
                "Fundación elástica + cortante",
                GREEN,
            ),
            (
                "Motor lineal SLIM · Lv et al. (2021)",
                r"\text{Fourier espacial cuasi-3D}",
                r"\text{campos y flujo magnético}",
                "Aplicación electromagnética independiente",
                PURPLE,
            ),
        ]
        positions = [
            (-3.2, 0.85),
            (3.2, 0.85),
            (-3.2, -1.55),
            (3.2, -1.55),
        ]
        for spec, (x, y) in zip(card_specs, positions, strict=True):
            name, formula_one, formula_two, note, color = spec
            box = Rectangle(width=5.7, height=1.95, color=color, fill_opacity=0.08)
            box.move_to(np.array([x, y, 0]))
            label = Text(name, font_size=15, color=color)
            label.move_to(np.array([x, y + 0.58, 0]))
            first = MathTex(formula_one).scale(0.43).move_to(np.array([x, y + 0.02, 0]))
            second = MathTex(formula_two).scale(0.42).move_to(np.array([x, y - 0.4, 0]))
            caption = Text(note, font_size=11).move_to(np.array([x, y - 0.72, 0]))
            cards.add(VGroup(box, label, first, second, caption))

        footer = Text(
            "Cada cápsula tiene fuente y modelo propios; no es un solo operador físico",
            font_size=14,
            color=YELLOW,
        ).move_to(np.array([0, -3.5, 0]))
        refs = Text(
            "Referencias pendientes de completar en bib: Tan; Shi; Lv, Zhou & Zeng",
            font_size=12,
            color=ORANGE,
        ).move_to(np.array([0, 3.0, 0]))

        self.play(Write(title), FadeIn(cards), FadeIn(refs), run_time=1.8)
        self.play(FadeIn(footer))
        self.wait(0.7)


class V4_M11_4_DirectedGraphHilbertAndCycleCover(Scene):
    """Schematic directed-graph completion with corrected imaginary-unit convention."""

    def construct(self) -> None:
        title = Text("M11.4 | FOURIER Y HILBERT EN GRAFOS DIRIGIDOS", font_size=24, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))
        original = VGroup()
        added = VGroup()
        points = {
            "a": np.array([-4.1, 0.8, 0]),
            "b": np.array([-2.8, 1.2, 0]),
            "c": np.array([-1.5, 0.6, 0]),
            "d": np.array([-3.7, -0.7, 0]),
            "e": np.array([-2.3, -1.1, 0]),
            "f": np.array([-1.0, -0.45, 0]),
        }
        base_edges = [("a", "b"), ("b", "c"), ("a", "d"), ("d", "e"), ("e", "f"), ("f", "c")]
        for start, end in base_edges:
            original.add(
                Arrow(
                    points[start],
                    points[end],
                    buff=0.12,
                    color=BLUE,
                    stroke_width=2.2,
                    max_tip_length_to_length_ratio=0.12,
                )
            )
        added_edges = [("c", "a"), ("f", "d"), ("e", "b")]
        for start, end in added_edges:
            added.add(
                Arrow(
                    points[start],
                    points[end],
                    color=GREEN,
                    buff=0.12,
                    stroke_width=2.2,
                    max_tip_length_to_length_ratio=0.12,
                )
            )
        nodes = VGroup(
            *[
                Dot(position, color=WHITE, radius=0.07)
                for position in points.values()
            ]
        )
        labels = VGroup(
            *[
                Text(label, font_size=12).next_to(position, np.array([0, -1, 0]), buff=0.04)
                for label, position in points.items()
            ]
        )
        graph_label = Text(
            "Esquema de ciclo-cobertura; no es la malla real",
            font_size=13,
            color=YELLOW,
        )
        graph_label.move_to(np.array([-2.6, -1.8, 0]))
        counts = MathTex(r"1970\;\text{aristas}+252\;\text{añadidas}")
        counts.scale(0.54).move_to(np.array([2.4, 1.25, 0]))
        hilbert = MathTex(
            r"\hat H[k,k]=-j\,\operatorname{sgn}(\operatorname{Im}\lambda_k)"
        ).scale(0.53).move_to(np.array([2.4, 0.3, 0]))
        analytic = MathTex(r"\tilde x=U(I+j\hat H)\hat x")
        analytic.scale(0.63).move_to(np.array([2.4, -0.45, 0]))
        hilbert_example = graph_hilbert_multiplier([-1.0, 0.0, 1.0])
        hilbert_signs = Text(
            f"Im λ = −1, 0, 1 → {hilbert_example[0]}, {hilbert_example[1]}, {hilbert_example[2]}",
            font_size=12,
            color=TEAL,
        ).move_to(np.array([2.4, -1.05, 0]))
        heuristic = Text(
            "Perturbación iterativa heurística; no mínimo global certificado",
            font_size=13,
            color=ORANGE,
        ).move_to(np.array([2.4, -1.75, 0]))

        self.play(Write(title), Create(original), FadeIn(nodes), FadeIn(labels))
        self.play(Create(added), FadeIn(graph_label))
        self.play(
            Write(counts), Write(hilbert), Write(analytic),
            FadeIn(hilbert_signs), FadeIn(heuristic),
        )
        self.wait(0.7)
