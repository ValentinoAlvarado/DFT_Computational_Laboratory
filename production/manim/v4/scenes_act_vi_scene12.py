"""Manim scenes for corrected V4.4 working cards M12.1-M12.3."""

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
    Arrow,
    Axes,
    Create,
    Ellipse,
    FadeIn,
    MathTex,
    Rectangle,
    Scene,
    Text,
    VGroup,
    VMobject,
    Write,
)

from production.manim.v4.models import gaussian_uncertainty_lower_bound


def _curve(axes: Axes, xs: np.ndarray, ys: np.ndarray, color=BLUE) -> VMobject:
    points = [axes.c2p(float(x), float(y)) for x, y in zip(xs, ys, strict=True)]
    curve = VMobject()
    curve.set_points_as_corners(points)
    curve.set_stroke(color=color, width=2.5)
    return curve


class V4_M12_1_GaborHeisenbergAndNonconvexConcentration(Scene):
    """Separate the external uncertainty principle from the Ahlfors-regular result."""

    def construct(self) -> None:
        title = Text(
            "M12.1 | INCERTIDUMBRE Y CONCENTRACIÓN ESPECTRAL 2D",
            font_size=23,
            weight="BOLD",
        )
        title.to_edge(np.array([0, 1, 0]))
        ellipse = Ellipse(width=4.2, height=1.65, color=BLUE)
        ellipse.rotate(-0.35)
        ellipse.move_to(np.array([-2.8, 0.8, 0]))
        axes = VGroup(
            Arrow(np.array([-5.0, -0.6, 0]), np.array([-0.7, -0.6, 0]), color=WHITE, buff=0),
            Arrow(np.array([-2.8, -1.3, 0]), np.array([-2.8, 2.0, 0]), color=WHITE, buff=0),
        )
        gaussian_label = MathTex(r"\sigma_t\sigma_\omega\geq\frac12")
        gaussian_label.scale(0.67).move_to(np.array([-2.8, -1.5, 0]))
        equality_gap = gaussian_uncertainty_lower_bound(1.0, 0.5)
        external = Text(
            f"[LAGUNA DEL CORPUS] · ejemplo gaussiano: exceso={equality_gap:.1f}",
            font_size=14,
            color=ORANGE,
        ).move_to(np.array([-2.8, -2.2, 0]))

        domains = VGroup()
        domain_points = [
            np.array([1.1, 0.4, 0]),
            np.array([2.0, 1.0, 0]),
            np.array([2.8, 0.3, 0]),
            np.array([3.9, 0.9, 0]),
            np.array([4.6, 0.1, 0]),
            np.array([3.8, -0.9, 0]),
            np.array([2.5, -0.6, 0]),
            np.array([1.2, -0.8, 0]),
        ]
        polygon = VMobject()
        polygon.set_points_as_corners(domain_points + [domain_points[0]])
        polygon.set_stroke(color=TEAL, width=3)
        polygon.set_fill(color=TEAL, opacity=0.1)
        domains.add(polygon)
        domain_label = MathTex(r"E,F\subset\mathbb R^d,\quad d\geq2")
        domain_label.scale(0.54).move_to(np.array([3.0, 1.65, 0]))
        regularity = Text(
            "Fronteras máximamente Ahlfors-regulares",
            font_size=14,
            color=YELLOW,
        ).move_to(np.array([3.0, -1.35, 0]))
        boundary_bound = MathTex(r"\text{cota depende de }|\partial E|\,|\partial F|")
        boundary_bound.scale(0.48).move_to(np.array([3.0, -2.05, 0]))

        self.play(
            Write(title), Create(axes), Create(ellipse),
            Write(gaussian_label), FadeIn(external),
        )
        self.play(Create(polygon), Write(domain_label), FadeIn(regularity), Write(boundary_bound))
        self.wait(0.7)


class V4_M12_2_ScientificTransparencyInventory(Scene):
    """Show source corpus, external bridges, measured data, and partial gaps separately."""

    def construct(self) -> None:
        title = Text("M12.2 | TRANSPARENCIA CIENTÍFICA Y LAGUNAS", font_size=25, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))
        headers = [
            ("Corpus verificado", BLUE),
            ("Puentes externos", ORANGE),
            ("Datos medidos", GREEN),
        ]
        xs = [-3.4, 0.0, 3.4]
        cards = VGroup()
        card_texts = [
            [
                "Fourier.pdf + EE-410",
                "LTI · DFT · FFT · STFT",
                "Cuantización y proyecciones",
            ],
            [
                "Calor histórico",
                "Tablas Z detalladas",
                "Gabor–Heisenberg",
                "ROC/BIBO · FIR · estados",
            ],
            [
                "Nautilus: 4 imágenes",
                "Máscara y contorno 2D",
                "Métricas geométricas",
            ],
        ]
        for (heading, color), x, entries in zip(headers, xs, card_texts, strict=True):
            box = Rectangle(width=3.0, height=2.7, color=color, fill_opacity=0.08)
            box.move_to(np.array([x, 0.45, 0]))
            label = Text(heading, font_size=17, color=color).move_to(np.array([x, 1.45, 0]))
            lines = VGroup(
                *[
                    Text(entry, font_size=12, color=WHITE)
                    for entry in entries
                ]
            ).arrange(np.array([0, -1, 0]), buff=0.25)
            lines.move_to(np.array([x, 0.25, 0]))
            cards.add(VGroup(box, label, lines))
        count = MathTex(r"57\;\mathrm{PDFs}+4\;\mathrm{imágenes}=61\;\mathrm{recursos}")
        count.scale(0.62).move_to(np.array([0, -1.7, 0]))
        gap = Text(
            "M8.2–M8.3: lagunas parciales de desarrollo, no errores automáticos",
            font_size=14,
            color=YELLOW,
        ).move_to(np.array([0, -2.45, 0]))
        note = Text(
            "Separar evidencia primaria, teoría externa e inferencia",
            font_size=14,
            color=ORANGE,
        ).move_to(np.array([0, -3.05, 0]))

        self.play(Write(title), FadeIn(cards), run_time=1.4)
        self.play(Write(count), FadeIn(gap), FadeIn(note))
        self.wait(0.7)


class V4_M12_3_ConditionalRepresentationMap(Scene):
    """Map transform pairs with their necessary domain and convergence assumptions."""

    def construct(self) -> None:
        title = Text("M12.3 | MAPA DE REPRESENTACIONES CON HIPÓTESIS", font_size=24, weight="BOLD")
        title.to_edge(np.array([0, 1, 0]))
        positions = {
            "periodic": np.array([-4.4, 1.25, 0]),
            "continuous": np.array([-1.8, 1.25, 0]),
            "dtft": np.array([0.9, 1.25, 0]),
            "dft": np.array([3.5, 1.25, 0]),
            "z": np.array([3.5, -1.25, 0]),
        }
        specs = [
            ("Serie de Fourier", "periodic", BLUE),
            ("L²(ℝ) · Plancherel", "continuous", TEAL),
            ("ℓ²(ℤ) ↔ L²(−π,π)", "dtft", GREEN),
            ("U_N: ℂ^N → ℂ^N", "dft", PURPLE),
            ("X(z), ROC", "z", ORANGE),
        ]
        nodes = VGroup()
        for label, key, color in specs:
            box = Rectangle(width=2.15, height=0.95, color=color, fill_opacity=0.1)
            box.move_to(positions[key])
            text_label = Text(label, font_size=14, color=color)
            text_label.move_to(box)
            nodes.add(VGroup(box, text_label))

        arrows = VGroup(
            Arrow(
                positions["periodic"] + np.array([1.1, 0, 0]),
                positions["continuous"] - np.array([1.1, 0, 0]),
                color=WHITE, buff=0.05,
            ),
            Arrow(
                positions["continuous"] + np.array([1.1, 0, 0]),
                positions["dtft"] - np.array([1.1, 0, 0]),
                color=WHITE, buff=0.05,
            ),
            Arrow(
                positions["dtft"] + np.array([1.1, 0, 0]),
                positions["dft"] - np.array([1.1, 0, 0]),
                color=WHITE, buff=0.05,
            ),
            Arrow(
                positions["dft"] + np.array([0, -0.5, 0]),
                positions["z"] + np.array([0, 0.5, 0]),
                color=YELLOW, buff=0.05,
            ),
        )
        conditions = VGroup(
            Text("Extensión aperiodica: límite T₀→∞ bajo hipótesis", font_size=12, color=YELLOW),
            Text("Muestreo ↔ equivalencia solo si banda limitada", font_size=12, color=GREEN),
            Text("DTFT/Z: |z|=1 debe estar dentro de ROC", font_size=12, color=ORANGE),
            Text("DFT: soporte finito o secuencia periodizada", font_size=12, color=PURPLE),
        ).arrange(np.array([0, -1, 0]), aligned_edge=np.array([-1, 0, 0]), buff=0.18)
        conditions.move_to(np.array([-0.2, -2.25, 0]))
        pl_note = MathTex(
            r"\mathcal F:L^2(\mathbb R)\to L^2(\mathbb R)"
            r"\quad\text{unitaria tras }1/\sqrt{2\pi}"
        ).scale(0.53).move_to(np.array([-0.3, -3.3, 0]))

        self.play(Write(title), FadeIn(nodes), Create(arrows), run_time=1.5)
        self.play(*[FadeIn(item) for item in conditions], Write(pl_note), run_time=1.3)
        self.wait(0.7)
