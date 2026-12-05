"""DFT-STUDIO V3 — sequential cinematic language proof.

This is a single chronological camera timeline, not a dashboard or split-screen.
All plotted loci are generated from equations or the source-derived Nautilus SVG.
The scene is a direction standard test, not a final-film master.
"""
from __future__ import annotations

import base64
import hashlib
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from manim import (
    BLACK,
    DOWN,
    ORIGIN,
    RIGHT,
    UP,
    Annulus,
    Arrow,
    Circle,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    ImageMobject,
    LaggedStart,
    Line,
    MathTex,
    MovingCameraScene,
    ParametricFunction,
    Rectangle,
    Transform,
    TransformMatchingTex,
    ValueTracker,
    VGroup,
    VMobject,
    Write,
    always_redraw,
    linear,
    smooth,
)

ROOT = Path(__file__).resolve().parents[3]
NAUTILUS_ASSET_DIR = ROOT / "assets" / "digital-twin" / "nautilus"
NAUTILUS_SVG = NAUTILUS_ASSET_DIR / "nautilus_outer_silhouette_v3.svg"
NAUTILUS_PHOTO_B64 = NAUTILUS_ASSET_DIR / "nautilus_source_primary.webp.b64"
NAUTILUS_PHOTO_SHA256 = "f1e9194f662148e2aedd5bc97d13a768c8910007e8becacad6be460752f29184"
NAUTILUS_PHOTO = (
    ROOT
    / "outputs"
    / "DFT_STUDIO_CINEMATIC_LANGUAGE_V3"
    / "_assets"
    / "nautilus_source_primary.webp"
)
NAUTILUS_SCALE = 5.4 / 1024.0
NAUTILUS_CENTER_Y = -0.55

# Semantic colours are restrained; geometry, not decoration, carries meaning.
INK = "#F0F3F5"
AUX = "#71808C"
HEAT = "#D9A66F"
POS = "#63D9E8"
NEG = "#E9A45B"
COEF = "#DCC58C"
RESULT = "#F5F6F7"
ERROR = "#DC7894"
ZROC = "#73B8A2"
OPTIC = "#B6A4E8"


def thin_line(start, end, color=AUX, width=0.8, opacity=0.7):
    line = Line(start, end, color=color, stroke_width=width)
    line.set_stroke(opacity=opacity)
    return line


def curve_from_points(
    points: np.ndarray,
    color=INK,
    width=1.35,
    opacity=1.0,
) -> VMobject:
    pts = np.asarray(points, dtype=float)
    if pts.ndim != 2 or pts.shape[1] not in (2, 3) or len(pts) < 2:
        raise ValueError("A curve requires at least two 2D/3D points.")
    if pts.shape[1] == 2:
        pts = np.column_stack((pts, np.zeros(len(pts))))
    mob = VMobject()
    mob.set_points_as_corners(pts)
    mob.set_stroke(color=color, width=width, opacity=opacity)
    return mob


def sample_function(function, x0: float, x1: float, count: int = 1200) -> np.ndarray:
    x = np.linspace(x0, x1, count)
    y = np.asarray(function(x), dtype=float)
    return np.column_stack((x, y, np.zeros_like(x)))


def fourier_square_sum(terms: int, x: np.ndarray) -> np.ndarray:
    result = np.zeros_like(x, dtype=float)
    for m in range(terms):
        n = 2 * m + 1
        result += np.sin(n * x) / n
    return (4.0 / np.pi) * result



def _materialize_nautilus_photo() -> Path:
    """Decode the committed text-safe source raster and verify its exact bytes."""
    if not NAUTILUS_PHOTO_B64.is_file():
        raise FileNotFoundError(NAUTILUS_PHOTO_B64)
    encoded = NAUTILUS_PHOTO_B64.read_text(encoding="ascii").strip()
    payload = base64.b64decode(encoded, validate=True)
    digest = hashlib.sha256(payload).hexdigest()
    if digest != NAUTILUS_PHOTO_SHA256:
        raise ValueError(
            f"Nautilus source photo SHA-256 mismatch: {digest}; "
            f"expected {NAUTILUS_PHOTO_SHA256}"
        )
    if not payload.startswith(b"RIFF") or payload[8:12] != b"WEBP":
        raise ValueError("Decoded Nautilus source is not a WebP raster.")
    NAUTILUS_PHOTO.parent.mkdir(parents=True, exist_ok=True)
    current_digest = (
        hashlib.sha256(NAUTILUS_PHOTO.read_bytes()).hexdigest()
        if NAUTILUS_PHOTO.is_file()
        else None
    )
    if current_digest != digest:
        NAUTILUS_PHOTO.write_bytes(payload)
    return NAUTILUS_PHOTO

def _read_nautilus_points() -> np.ndarray:
    if not NAUTILUS_SVG.is_file():
        raise FileNotFoundError(
            f"Required source-derived Nautilus SVG is missing: {NAUTILUS_SVG}"
        )
    root = ET.parse(NAUTILUS_SVG).getroot()
    path = next(
        (element for element in root.iter() if element.tag.endswith("path")),
        None,
    )
    if path is None:
        raise ValueError("Nautilus SVG has no path element.")
    data = path.attrib.get("d", "")
    values = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", data)]
    if len(values) < 8 or len(values) % 2:
        raise ValueError(
            "Nautilus SVG path is not a valid M/L point sequence."
        )
    points = np.asarray(values, dtype=float).reshape(-1, 2)
    # Preserve the original 1500x1024 image coordinate frame.
    # SVG y points down; the complex plane y points up.
    points[:, 0] -= 750.0
    points[:, 1] = 512.0 - points[:, 1]
    return points


def _resample_closed_contour(points: np.ndarray, n: int = 4096) -> np.ndarray:
    closed = np.vstack((points, points[0]))
    lengths = np.linalg.norm(np.diff(closed, axis=0), axis=1)
    cumulative = np.concatenate(([0.0], np.cumsum(lengths)))
    if cumulative[-1] <= 0:
        raise ValueError("Nautilus contour has zero length.")
    target = np.linspace(0.0, cumulative[-1], n, endpoint=False)
    x = np.interp(target, cumulative, closed[:, 0])
    y = np.interp(target, cumulative, closed[:, 1])
    return x + 1j * y


def _fourier_truncation(z: np.ndarray, order: int) -> np.ndarray:
    spectrum = np.fft.fft(z)
    bins = np.fft.fftfreq(len(z)) * len(z)
    keep = np.abs(bins) <= order
    return np.fft.ifft(spectrum * keep)


class V3CinematicSequence(MovingCameraScene):
    """Four connected sequences: Fourier proof, Z-transform, diffraction, Nautilus.

    One camera, one evolving screen-space. No cards, panels, grids or 4-up layout.
    The approximately 70-second duration is a technical direction test, not the film master.
    """

    def setup(self):
        super().setup()
        self.camera.background_color = BLACK
        self.camera.frame.set(width=14.222)
        self.camera.frame.move_to(ORIGIN)

    def _reset_dark(self, current: list):
        if current:
            self.play(FadeOut(VGroup(*current)), run_time=0.55)
        self.camera.frame.set(width=14.222).move_to(ORIGIN)

    def _fourier_sequence(self):
        # Heat PDE -> boundary-value problem -> eigenmodes -> projection -> Fourier theorem.
        pde = MathTex(r"\partial_t u=\alpha^2\partial_{xx}u", color=INK).scale(0.82)
        self.play(Write(pde), run_time=1.35)

        boundary = MathTex(
            r"u(0,t)=u(L,t)=0",
            color=HEAT,
        ).scale(0.68).next_to(pde, DOWN, buff=0.45)
        self.play(Write(boundary), run_time=1.1)

        separation = MathTex(
            r"u(x,t)=X(x)T(t)",
            r"\quad\Longrightarrow\quad",
            r"X''+\lambda X=0,\qquad T'+\alpha^2\lambda T=0",
            color=INK,
        ).scale(0.57).shift(1.65 * UP)
        self.play(Write(separation), run_time=1.6)
        self.play(FadeOut(pde), FadeOut(boundary), run_time=0.55)

        modes_eq = MathTex(
            r"\phi_n(x)=\sin\!\left(\frac{n\pi x}{L}\right)",
            r"\qquad",
            r"\lambda_n=\left(\frac{n\pi}{L}\right)^2",
            color=HEAT,
        ).scale(0.59).shift(0.90 * UP)
        self.play(Write(modes_eq), run_time=1.25)

        decay_eq = MathTex(
            r"T_n(t)=e^{-\alpha^2\lambda_n t}",
            color=COEF,
        ).scale(0.60).shift(0.18 * UP)
        self.play(Write(decay_eq), run_time=0.9)

        # Three source-free eigenmodes decay at n² rates on the same spatial domain.
        time = ValueTracker(0.0)
        mode_group = VGroup()
        mode_colors = (POS, COEF, ERROR)
        baselines = (-0.95, -2.05, -3.15)
        domain_width = 6.4
        alpha = 0.42

        for n, (base_y, color) in enumerate(zip(baselines, mode_colors, strict=True), 1):
            def build_mode(n=n, base_y=base_y, color=color):
                xs = np.linspace(0.0, domain_width, 500)
                amp = 0.43 * np.exp(
                    -(alpha**2) * (n * np.pi / domain_width) ** 2 * time.get_value()
                )
                ys = base_y + amp * np.sin(n * np.pi * xs / domain_width)
                pts = np.column_stack((xs - domain_width / 2, ys, np.zeros_like(xs)))
                return curve_from_points(pts, color=color, width=1.18, opacity=0.94)

            curve = always_redraw(build_mode)
            mode_group.add(curve)

        domain_axis = thin_line(
            [-domain_width / 2, baselines[-1] - 0.02, 0],
            [domain_width / 2, baselines[-1] - 0.02, 0],
            AUX,
            0.55,
            0.5,
        )
        self.play(Create(domain_axis), Create(mode_group), run_time=1.35)
        self.play(time.animate.set_value(1.1), run_time=1.65, rate_func=linear)
        self.play(time.animate.set_value(2.4), run_time=1.4, rate_func=linear)
        self.play(FadeOut(mode_group), FadeOut(domain_axis), run_time=0.5)
        self.play(
            FadeOut(separation), FadeOut(modes_eq), FadeOut(decay_eq),
            run_time=0.45,
        )

        coefficient_eq = MathTex(
            r"b_n=\frac{\langle f,\phi_n\rangle}{\langle\phi_n,\phi_n\rangle}",
            r"=\frac{2}{L}\int_0^L f(x)\sin\!\left(\frac{n\pi x}{L}\right)dx",
            color=COEF,
        ).scale(0.48).shift(2.65 * UP)
        self.play(Write(coefficient_eq), run_time=1.6)
        self.wait(0.3)
        self.play(FadeOut(coefficient_eq), run_time=0.4)

        euler = MathTex(
            r"\sin(nx)=\frac{e^{inx}-e^{-inx}}{2i}",
            color=HEAT,
        ).scale(0.64).shift(2.35 * UP)
        self.play(Write(euler), run_time=1.0)
        complex_coefficient = MathTex(
            r"c_k=\frac{1}{2\pi}\int_{-\pi}^{\pi}f(x)e^{-ikx}dx",
            color=COEF,
        ).scale(0.54).shift(1.55 * UP)
        self.play(Write(complex_coefficient), run_time=1.1)
        self.play(FadeOut(euler), run_time=0.35)

        series_eq = MathTex(
            r"S_M(x)=\frac{4}{\pi}\sum_{m=0}^{M-1}"
            r"\frac{\sin((2m+1)x)}{2m+1}",
            r"\qquad K=2M-1",
            color=INK,
        ).scale(0.55).shift(2.70 * UP)
        self.play(Write(series_eq), run_time=1.3)
        self.play(FadeOut(complex_coefficient), run_time=0.35)

        # Partial sums use M odd terms; K denotes the highest retained harmonic.
        wave1 = curve_from_points(
            sample_function(
                lambda q: fourier_square_sum(1, q), -np.pi, np.pi, len(x)
            ),
            color=POS,
            width=1.22,
        )
        wave3 = curve_from_points(
            sample_function(
                lambda q: fourier_square_sum(3, q), -np.pi, np.pi, len(x)
            ),
            color=POS,
            width=1.22,
        )
        wave15 = curve_from_points(
            sample_function(
                lambda q: fourier_square_sum(15, q), -np.pi, np.pi, len(x)
            ),
            color=RESULT,
            width=1.42,
        )
        wave1.shift(0.42 * DOWN)
        wave3.shift(0.42 * DOWN)
        wave15.shift(0.42 * DOWN)
        axis = thin_line([-4.0, -0.42, 0], [4.0, -0.42, 0], AUX, 0.62, 0.62)
        self.play(Create(axis), Create(wave1), run_time=1.1)
        self.play(Transform(wave1, wave3), run_time=1.25)
        self.play(Transform(wave1, wave15), run_time=1.65)

        bessel = MathTex(
            r"\sum_{|k|\le K}|c_k|^2\leq\|f\|_{L^2(dx/2\pi)}^2",
            color=COEF,
        ).scale(0.56).shift(1.75 * DOWN)
        self.play(Write(bessel), run_time=1.15)

        completeness = MathTex(
            r"\overline{\operatorname{span}}\{e^{ikx}:k\in\mathbb Z\}"
            r"=L^2(\mathbb T)",
            color=INK,
        ).scale(0.49).shift(2.45 * DOWN)
        self.play(Write(completeness), run_time=1.2)

        parseval = MathTex(
            r"\|f\|_{L^2(dx/2\pi)}^2=\sum_{k\in\mathbb Z}|c_k|^2",
            color=COEF,
        ).scale(0.56).shift(1.75 * DOWN)
        self.play(
            TransformMatchingTex(bessel, parseval),
            FadeOut(completeness),
            run_time=1.25,
        )

        tail = MathTex(
            r"\|f-S_Kf\|_{L^2(dx/2\pi)}^2=\sum_{|k|>K}|c_k|^2",
            color=COEF,
        ).scale(0.52).shift(2.55 * DOWN)
        self.play(Write(tail), run_time=1.2)

        convergence = MathTex(
            r"\|f-S_Kf\|_{L^2}\to0",
            r"\qquad",
            r"\|f-S_Kf\|_{L^\infty}\not\to0",
            color=ERROR,
        ).scale(0.51).shift(3.05 * DOWN)
        self.play(Write(convergence), run_time=1.1)

        gibbs = MathTex(
            r"G=\frac{1}{\pi}\int_0^{\pi}\frac{\sin u}{u}du-\frac12"
            r"\approx0.08949",
            color=ERROR,
        ).scale(0.49).shift(3.65 * DOWN)
        self.play(Write(gibbs), run_time=1.2)
        # Macro centers on the jump x=0; the finite-N overshoot remains visible.
        self.play(
            self.camera.frame.animate.set(width=4.8).move_to([0.0, -0.42, 0]),
            run_time=1.6,
            rate_func=smooth,
        )
        self.wait(0.6)
        return [
            separation,
            modes_eq,
            decay_eq,
            coefficient_eq,
            series_eq,
            axis,
            wave1,
            parseval,
            tail,
            convergence,
            gibbs,
        ]

    def _z_transform_sequence(self, previous: list):
        self._reset_dark(previous)

        bilateral = MathTex(
            r"X(z)=\sum_{n=-\infty}^{\infty}x[n]z^{-n}",
            color=INK,
        ).scale(0.68).shift(3.15 * UP)
        self.play(Write(bilateral), run_time=1.35)

        right_sequence = MathTex(
            r"x_R[n]=a^n u[n]",
            r"\quad\Longrightarrow\quad",
            r"X(z)=\frac{1}{1-az^{-1}}=\frac{z}{z-a}",
            color=COEF,
        ).scale(0.60).shift(2.25 * UP)
        self.play(Write(right_sequence), run_time=1.45)

        center = np.array([0.0, -0.55, 0.0])
        unit = Circle(radius=2.0, color=INK, stroke_width=0.95).move_to(center)
        real_axis = thin_line([-3.7, -0.55, 0], [3.7, -0.55, 0], AUX, 0.65, 0.7)
        imag_axis = thin_line([0, -3.95, 0], [0, 2.9, 0], AUX, 0.65, 0.7)
        a_value = ValueTracker(0.60)

        right_roc = always_redraw(
            lambda: Annulus(
                inner_radius=max(0.08, 2.0 * abs(a_value.get_value())),
                outer_radius=20.0,
                color=ZROC,
                fill_color=ZROC,
                fill_opacity=0.026,
                stroke_width=0.0,
            ).move_to(center).set_stroke(opacity=0.0)
        )
        moving_pole = always_redraw(
            lambda: VGroup(
                Dot(
                    center + np.array([2.0 * a_value.get_value(), 0.0, 0.0]),
                    radius=0.043,
                    color=ERROR,
                ),
                thin_line(
                    center + np.array([2.0 * a_value.get_value() - 0.10, -0.10, 0.0]),
                    center + np.array([2.0 * a_value.get_value() + 0.10, 0.10, 0.0]),
                    ERROR,
                    1.05,
                    1.0,
                ),
                thin_line(
                    center + np.array([2.0 * a_value.get_value() - 0.10, 0.10, 0.0]),
                    center + np.array([2.0 * a_value.get_value() + 0.10, -0.10, 0.0]),
                    ERROR,
                    1.05,
                    1.0,
                ),
            )
        )
        zero = Circle(
            radius=0.075,
            color=ZROC,
            stroke_width=0.9,
            fill_opacity=0.0,
        ).move_to(center)
        unit_formula = MathTex(r"|z|=1", color=INK).scale(0.55).move_to([2.35, 1.75, 0])
        zero_formula = MathTex(r"z_0=0", color=ZROC).scale(0.47).move_to([-0.85, -1.25, 0])
        pole_formula = MathTex(r"z_p=a", color=ERROR).scale(0.47).move_to([-1.55, -0.15, 0])
        right_roc_formula = MathTex(
            r"\operatorname{ROC}_R:|z|>|a|",
            color=ZROC,
        ).scale(0.55).move_to([-2.25, 2.0, 0])

        self.play(
            Create(real_axis),
            Create(imag_axis),
            Create(unit),
            FadeIn(zero),
            Write(unit_formula),
            Write(zero_formula),
            run_time=1.35,
        )
        self.play(
            FadeIn(right_roc),
            FadeIn(moving_pole),
            Write(pole_formula),
            Write(right_roc_formula),
            run_time=1.2,
        )
        self.play(a_value.animate.set_value(1.15), run_time=1.45, rate_func=linear)

        causal_stability = MathTex(
            r"\text{causal: }\operatorname{ROC}:|z|>|a|",
            r"\qquad",
            r"\text{stable}\iff |a|<1",
            color=COEF,
        ).scale(0.48).shift(3.45 * DOWN)
        self.play(Write(causal_stability), run_time=1.0)
        self.wait(0.35)

        # The same rational expression has a different ROC for a left-sided sequence.
        left_sequence = MathTex(
            r"x_L[n]=-a^n u[-n-1]",
            r"\Longrightarrow",
            r"X(z)=\frac{z}{z-a}",
            color=INK,
        ).scale(0.56).shift(2.70 * UP)
        self.play(
            FadeOut(bilateral),
            FadeOut(right_sequence),
            FadeOut(causal_stability),
            Write(left_sequence),
            run_time=1.0,
        )
        self.play(
            FadeOut(right_roc),
            FadeOut(right_roc_formula),
            run_time=0.35,
        )
        left_roc = always_redraw(
            lambda: Circle(
                radius=max(0.08, 2.0 * abs(a_value.get_value())),
                color=ZROC,
                stroke_width=0.0,
                fill_color=ZROC,
                fill_opacity=0.026,
            ).move_to(center).set_stroke(opacity=0.0)
        )
        left_roc_formula = MathTex(
            r"\operatorname{ROC}_L:|z|<|a|",
            color=ZROC,
        ).scale(0.56).move_to([-2.25, 2.0, 0])
        left_stability = MathTex(
            r"|a|>1\;\Longrightarrow\;|z|=1\subset\operatorname{ROC}_L",
            color=COEF,
        ).scale(0.48).shift(3.45 * DOWN)
        self.play(FadeIn(left_roc), Write(left_roc_formula), run_time=0.9)
        self.play(Write(left_stability), run_time=0.95)
        self.wait(0.45)

        # Unilateral transform exposes initial conditions in difference equations.
        unilateral = MathTex(
            r"X_u(z)=\sum_{n=0}^{\infty}x[n]z^{-n}",
            color=INK,
        ).scale(0.58).shift(2.4 * UP)
        shift_identity = MathTex(
            r"\mathcal Z_u\{x[n+1]\}=zX_u(z)-zx[0]",
            color=COEF,
        ).scale(0.55).shift(1.25 * UP)
        self.play(
            FadeOut(left_sequence),
            FadeOut(left_roc),
            FadeOut(left_roc_formula),
            FadeOut(left_stability),
            FadeOut(real_axis),
            FadeOut(imag_axis),
            FadeOut(unit),
            FadeOut(unit_formula),
            FadeOut(zero),
            FadeOut(zero_formula),
            FadeOut(moving_pole),
            FadeOut(pole_formula),
            Write(unilateral),
            run_time=1.0,
        )
        self.play(Write(shift_identity), run_time=1.15)

        inverse = MathTex(
            r"x[n]=\frac{1}{2\pi i}\oint_C X(z)z^{n-1}\,dz",
            color=OPTIC,
        ).scale(0.55).shift(0.0 * UP)
        self.play(Write(inverse), run_time=1.1)

        bibo = MathTex(
            r"\sum_{n=-\infty}^{\infty}|h[n]|<\infty",
            r"\iff",
            r"|z|=1\subset\operatorname{ROC}_H",
            color=ERROR,
        ).scale(0.53).shift(2.6 * DOWN)
        self.play(Write(bibo), run_time=1.15)
        self.wait(0.65)

        return [
            real_axis,
            imag_axis,
            unit,
            zero,
            zero_formula,
            pole_formula,
            moving_pole,
            unilateral,
            shift_identity,
            inverse,
            bibo,
        ]

    def _diffraction_sequence(self, previous: list):
        self._reset_dark(previous)
        aperture = Rectangle(
            width=0.10,
            height=1.2,
            stroke_color=INK,
            stroke_width=1.0,
            fill_color=INK,
            fill_opacity=0.8,
        )
        left_edge = Dot([-0.05, 0, 0], radius=0.025, color=OPTIC)
        right_edge = Dot([0.05, 0, 0], radius=0.025, color=OPTIC)
        aperture_eq = (
            MathTex(r"A(x)=\operatorname{rect}\!\left(\frac{x}{a}\right)", color=INK)
            .scale(0.68)
            .shift(2.7 * UP)
        )
        self.play(
            FadeIn(aperture),
            FadeIn(left_edge),
            FadeIn(right_edge),
            Write(aperture_eq),
            run_time=1.5,
        )

        # Near-to-far-field rays and a linearly scaled Fourier-domain screen.
        screen_x = 4.7
        screen_axis = thin_line([screen_x, -2.8, 0], [screen_x, 2.8, 0], AUX, 0.8, 0.7)
        rays = VGroup()
        for y in np.linspace(-1.5, 1.5, 9):
            rays.add(
                thin_line(
                    [0.05, 0.58, 0], [screen_x, y, 0], OPTIC, 0.55, 0.42
                )
            )
            rays.add(
                thin_line(
                    [0.05, -0.58, 0], [screen_x, y, 0], OPTIC, 0.55, 0.42
                )
            )
        self.play(
            Create(screen_axis),
            LaggedStart(*[Create(ray) for ray in rays], lag_ratio=0.06),
            run_time=1.5,
        )

        integral = MathTex(
            r"U(\theta)\propto\int_{-a/2}^{a/2}e^{-ikx\sin\theta}\,dx",
            color=INK,
        ).scale(0.58).move_to([0, -2.15, 0])
        result = MathTex(
            r"U(\theta)=a\,\operatorname{sinc}\!"
            r"\left(\frac{ka\sin\theta}{2}\right)",
            color=COEF,
        ).scale(0.60).move_to([0, -2.15, 0])
        self.play(Write(integral), run_time=1.3)
        self.play(TransformMatchingTex(integral, result), run_time=1.25)

        intensity = MathTex(
            r"I(\theta)\propto|U(\theta)|^2=a^2\operatorname{sinc}^2\!"
            r"\left(\frac{ka\sin\theta}{2}\right)",
            color=OPTIC,
        ).scale(0.52).move_to([0, -2.95, 0])
        self.play(Write(intensity), run_time=1.0)

        # Transform the slit into the Fourier intensity distribution.
        def sinc2(q):
            v = np.sinc(q / np.pi)
            return v * v

        distribution = ParametricFunction(
            lambda t: np.array([screen_x, 2.25 * (t / 7.0), 0])
            + np.array([-1.5 * sinc2(t), 0, 0]),
            t_range=[-7.0, 7.0],
            color=OPTIC,
            stroke_width=1.3,
        )
        self.play(Create(distribution), run_time=1.6)
        self.play(
            self.camera.frame.animate.set(width=10.2).move_to([2.2, -0.05, 0]),
            run_time=1.0,
            rate_func=smooth,
        )
        self.wait(0.4)
        return [
            aperture,
            left_edge,
            right_edge,
            aperture_eq,
            screen_axis,
            rays,
            integral,
            intensity,
            distribution,
        ]

    def _nautilus_sequence(self, previous: list):
        self._reset_dark(previous)
        photo_path = _materialize_nautilus_photo()
        source_curve = _read_nautilus_points()
        z = _resample_closed_contour(source_curve, 4096)
        coeff = np.fft.fft(z) / len(z)
        bins = np.fft.fftfreq(len(z)) * len(z)

        photo = ImageMobject(str(photo_path))
        photo.scale_to_fit_height(5.4).move_to([0.0, NAUTILUS_CENTER_Y, 0.0])
        self.play(FadeIn(photo), run_time=1.4)

        coordinate_eq = MathTex(
            r"\tilde z=\eta[(x-750)+i(512-y)]",
            r"\qquad \eta=\frac{5.4}{1024}",
            color=INK,
        ).scale(0.55).shift(3.35 * UP)
        self.play(Write(coordinate_eq), run_time=1.15)

        def to_screen(points: np.ndarray) -> np.ndarray:
            return np.column_stack(
                (
                    points[:, 0] * NAUTILUS_SCALE,
                    points[:, 1] * NAUTILUS_SCALE + NAUTILUS_CENTER_Y,
                    np.zeros(len(points)),
                )
            )

        contour_full = curve_from_points(
            to_screen(np.column_stack((z.real, z.imag))),
            color=AUX,
            width=0.78,
            opacity=0.72,
        )
        self.play(Create(contour_full), run_time=1.9)
        self.wait(0.35)
        self.play(FadeOut(photo), run_time=0.65)

        coefficient_eq = MathTex(
            r"c_k=\frac{1}{N}\sum_{n=0}^{N-1}z[n]e^{-i2\pi kn/N}",
            color=COEF,
        ).scale(0.56).shift(3.25 * UP)
        reconstruction_eq = MathTex(
            r"z_K[n]=\sum_{|k|\le K}c_ke^{i2\pi kn/N}",
            color=INK,
        ).scale(0.57).shift(2.55 * UP)
        self.play(Write(coefficient_eq), run_time=1.15)
        self.play(Write(reconstruction_eq), run_time=1.0)

        # Progressive symmetric-band reconstructions: a change of bandwidth, not magnitude sort.
        visible_curve = None
        reconstruction_stages = [
            (1, POS, 0.9),
            (7, POS, 0.9),
            (31, RESULT, 1.0),
            (127, RESULT, 1.0),
            (256, INK, 1.25),
        ]
        for order, color, runtime in reconstruction_stages:
            mask = np.abs(bins) <= order
            partial = np.fft.ifft(np.fft.fft(z) * mask)
            curve = curve_from_points(
                to_screen(np.column_stack((partial.real, partial.imag))),
                color=color,
                width=1.25 if order < 256 else 1.55,
                opacity=1.0,
            )
            if visible_curve is None:
                self.play(Create(curve), run_time=runtime)
            else:
                self.play(Transform(visible_curve, curve), run_time=runtime)
            visible_curve = curve if visible_curve is None else visible_curve

        # Nine largest coefficients are shown explicitly; the remainder is a resultant vector.
        dominant_indices = np.argsort(np.abs(coeff))[-9:][::-1]
        dominant_mask = np.zeros(len(coeff), dtype=bool)
        dominant_mask[dominant_indices] = True
        residual_indices = np.flatnonzero(~dominant_mask)
        dominant_k = [int(bins[i]) for i in dominant_indices]
        dominant_c = [coeff[i] for i in dominant_indices]
        residual_c = coeff[residual_indices]
        residual_k = bins[residual_indices]
        phase = ValueTracker(0.0)
        arrows = VGroup()
        for _ in dominant_k:
            arrows.add(
                Arrow(
                    ORIGIN,
                    0.001 * RIGHT,
                    buff=0,
                    stroke_width=0.95,
                    max_tip_length_to_length_ratio=0.12,
                    color=COEF,
                )
            )
        residual_arrow = Arrow(
            ORIGIN, 0.001 * RIGHT, buff=0, stroke_width=0.78,
            max_tip_length_to_length_ratio=0.08, color=ERROR,
        )

        def update_chain(_mob=None):
            origin = np.array([0.0, NAUTILUS_CENTER_Y, 0.0])
            t = phase.get_value()
            for j, (harmonic, c) in enumerate(zip(dominant_k, dominant_c, strict=True)):
                vector = c * np.exp(2j * np.pi * harmonic * t)
                end = origin + np.array(
                    [vector.real * NAUTILUS_SCALE, vector.imag * NAUTILUS_SCALE, 0.0]
                )
                arrows[j].put_start_and_end_on(origin, end)
                color = POS if harmonic > 0 else NEG if harmonic < 0 else COEF
                arrows[j].set_stroke(color=color, width=0.95, opacity=0.88)
                origin = end
            residual = np.sum(
                residual_c * np.exp(2j * np.pi * residual_k * t)
            )
            exact_end = origin + np.array(
                [residual.real * NAUTILUS_SCALE, residual.imag * NAUTILUS_SCALE, 0.0]
            )
            residual_arrow.put_start_and_end_on(origin, exact_end)
            residual_arrow.set_stroke(color=ERROR, width=0.78, opacity=0.65)

        chain = VGroup(arrows, residual_arrow)
        chain.add_updater(lambda _m: update_chain())
        endpoint = Dot(color=RESULT, radius=0.023)
        endpoint.add_updater(lambda m: m.move_to(residual_arrow.get_end()))

        order_eq = MathTex(
            r"\mathcal K=\operatorname{top}_9|c_k|",
            r"\qquad r_{\mathcal K}(t)=\sum_{k\notin\mathcal K}c_ke^{i2\pi kt}",
            color=COEF,
        ).scale(0.46).shift(1.75 * UP)
        self.play(FadeOut(coordinate_eq), FadeOut(coefficient_eq), run_time=0.4)
        self.play(Write(order_eq), run_time=0.9)
        self.add(chain, endpoint)
        self.play(phase.animate.set_value(1.0), run_time=2.1, rate_func=linear)
        self.wait(0.45)

        error_eq = MathTex(
            r"\operatorname{RMSE}(K)^2=\sum_{|k|>K}|c_k|^2",
            color=ERROR,
        ).scale(0.56).shift(3.05 * DOWN)
        self.play(Write(error_eq), run_time=1.1)
        # Macro on the source-derived contour; this remains a 2D silhouette.
        self.play(
            self.camera.frame.animate.set(width=4.8).move_to([0.0, NAUTILUS_CENTER_Y, 0]),
            run_time=1.3,
            rate_func=smooth,
        )
        self.wait(0.5)
        return [
            photo,
            coordinate_eq,
            coefficient_eq,
            reconstruction_eq,
            order_eq,
            contour_full,
            visible_curve,
            chain,
            endpoint,
            error_eq,
        ]

    def construct(self):
        self.camera.background_color = BLACK
        self.wait(0.4)  # genuine opening darkness
        previous = self._fourier_sequence()
        previous = self._z_transform_sequence(previous)
        previous = self._diffraction_sequence(previous)
        sequence = self._nautilus_sequence(previous)
        # Final cut: the full derived contour survives; labels and construction vanish.
        # Preserve the source-aligned 4096-sample full Fourier contour.
        surrounding = sequence[:5] + sequence[6:]
        self.play(FadeOut(VGroup(*surrounding)), run_time=0.6)
        self.play(
            self.camera.frame.animate.set(width=10.5).move_to([0.0, -0.55, 0]),
            run_time=1.4,
            rate_func=smooth,
        )
        self.wait(1.0)