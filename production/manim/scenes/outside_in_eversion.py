"""Outside In: equation-only, source-derived sphere-eversion animation."""

from __future__ import annotations

import os

import numpy as np
from manim import (
    DEGREES,
    DOWN,
    GOLD,
    LEFT,
    ORIGIN,
    PURPLE,
    RIGHT,
    WHITE,
    Arrow,
    Circle,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    Line,
    MathTex,
    Surface,
    ThreeDScene,
    ValueTracker,
    VGroup,
    VMobject,
    Write,
    linear,
)
from manim.utils.color import interpolate_color
from scipy.interpolate import RegularGridInterpolator

from dft_studio.mathematics.regular_homotopy import (
    guide_corrugation_displacement,
    turning_number,
)
from dft_studio.mathematics.temporal_functions import (
    inverse_temporal_coordinate,
    temporal_coordinate,
)
from dft_studio.mathematics.thurston_eversion import (
    ThurstonEversionParameters,
    evaluate_surface,
)


def _guide_base_curve(parameter: np.ndarray) -> np.ndarray:
    """Return the planar guide baseline embedded in three-dimensional space."""
    values = np.asarray(parameter, dtype=np.float64)
    if values.ndim != 1:
        raise ValueError("parameter must be a one-dimensional array.")
    return np.column_stack(
        (
            5.0 * values - 2.5,
            np.zeros_like(values),
            np.zeros_like(values),
        )
    )


class OutsideInEversion(ThreeDScene):
    """Full visual study: planar turning, guides, corrugation and sphere eversion."""

    def construct(self) -> None:
        self.camera.background_color = "#05050B"
        self._preview = os.environ.get("DFT_STUDIO_OUTSIDE_IN_PREVIEW") == "1"
        self._time_law = os.environ.get("DFT_STUDIO_OUTSIDE_IN_TIME_LAW", "weierstrass")
        self._parameters = ThurstonEversionParameters(clock_law=self._time_law)
        self._animate_intro()
        self._animate_circle_turning()
        self._animate_monorail()
        self._animate_guide_corrugation()
        self._animate_sphere_eversion()
        self._animate_conclusion()

    def _duration(self, full: float, preview: float) -> float:
        return preview if self._preview else full

    def _equation(self, expression: str, *, font_size: float = 40) -> MathTex:
        """Place one legible, frame-fixed equation in the lower safe area."""
        equation = MathTex(expression, font_size=font_size, color=WHITE)
        if equation.width > 12.2:
            equation.scale_to_fit_width(12.2)
        equation.to_edge(DOWN, buff=0.34)
        self.add_fixed_in_frame_mobjects(equation)
        return equation

    def _equation_block(
        self,
        *expressions: str,
        font_size: float = 42,
        line_buff: float = 0.14,
    ) -> VGroup:
        """Arrange a multi-line conclusion without shrinking it to fit one line."""
        lines = VGroup(
            *(
                MathTex(expression, font_size=font_size, color=WHITE)
                for expression in expressions
            )
        )
        for line in lines:
            if line.width > 12.2:
                line.scale_to_fit_width(12.2)
        lines.arrange(DOWN, buff=line_buff)
        lines.to_edge(DOWN, buff=0.30)
        self.add_fixed_in_frame_mobjects(lines)
        return lines

    def _remove_equation(self, equation: MathTex | VGroup) -> None:
        self.play(FadeOut(equation), run_time=0.35)
        self.remove_fixed_in_frame_mobjects(equation)

    def _animate_intro(self) -> None:
        self.set_camera_orientation(phi=68 * DEGREES, theta=-42 * DEGREES, zoom=0.9)
        equation = self._equation(r"S^2=\{p\in\mathbb R^3:\|p\|=1\}", font_size=44)
        self.play(Write(equation), run_time=self._duration(2.0, 0.4))
        self.wait(self._duration(7.0, 0.8))
        self._remove_equation(equation)

    def _animate_circle_turning(self) -> None:
        self.set_camera_orientation(phi=0.5 * DEGREES, theta=-90 * DEGREES)
        positive = Circle(radius=1.05, color=GOLD, stroke_width=4).shift(LEFT * 2.2)
        negative = Circle(radius=1.05, color=PURPLE, stroke_width=4).shift(RIGHT * 2.2)
        tracker = ValueTracker(0.0)

        positive_dot = Dot(color=GOLD, radius=0.065)
        negative_dot = Dot(color=PURPLE, radius=0.065)
        positive_arrow = Arrow(ORIGIN, RIGHT * 0.35, color=GOLD, buff=0, stroke_width=4)
        negative_arrow = Arrow(ORIGIN, LEFT * 0.35, color=PURPLE, buff=0, stroke_width=4)

        def positive_state() -> tuple[np.ndarray, np.ndarray]:
            theta = 2.0 * np.pi * tracker.get_value()
            center = LEFT * 2.2
            point = center + np.asarray([1.05 * np.cos(theta), 1.05 * np.sin(theta), 0.0])
            tangent = np.asarray([-np.sin(theta), np.cos(theta), 0.0])
            return point, point + 0.42 * tangent

        def negative_state() -> tuple[np.ndarray, np.ndarray]:
            theta = -2.0 * np.pi * tracker.get_value()
            center = RIGHT * 2.2
            point = center + np.asarray([1.05 * np.cos(theta), 1.05 * np.sin(theta), 0.0])
            tangent = np.asarray([np.sin(theta), -np.cos(theta), 0.0])
            return point, point + 0.42 * tangent

        positive_dot.add_updater(lambda m: m.move_to(positive_state()[0]))
        negative_dot.add_updater(lambda m: m.move_to(negative_state()[0]))
        positive_arrow.add_updater(
            lambda m: m.put_start_and_end_on(*positive_state())
        )
        negative_arrow.add_updater(
            lambda m: m.put_start_and_end_on(*negative_state())
        )

        diagram = VGroup(
            positive,
            negative,
            positive_dot,
            negative_dot,
            positive_arrow,
            negative_arrow,
        )
        equation = self._equation(
            r"\operatorname{rot}(\gamma_+)=+1"
            r"\qquad"
            r"\operatorname{rot}(\gamma_-)=-1",
            font_size=40,
        )
        self.play(Create(positive), Create(negative), run_time=self._duration(1.0, 0.35))
        self.add(positive_dot, negative_dot, positive_arrow, negative_arrow)
        self.play(
            tracker.animate.set_value(1.0),
            run_time=self._duration(53.5, 1.2),
            rate_func=linear,
        )
        diagram.clear_updaters()
        self._remove_equation(equation)
        self.play(FadeOut(diagram), run_time=self._duration(1.0, 0.25))

    def _animate_monorail(self) -> None:
        parameter = np.linspace(0.0, 2.0 * np.pi, 2048, endpoint=False)
        coefficient = 0.25
        points = np.column_stack(
            (
                np.cos(parameter) + coefficient * np.cos(3.0 * parameter),
                np.sin(parameter) - coefficient * np.sin(3.0 * parameter),
            )
        )
        rotation = turning_number(points)
        world_points = np.column_stack((points * 1.75, np.zeros(points.shape[0])))
        path = VMobject(color="#70D8D0", stroke_width=4)
        path.set_points_as_corners(world_points)

        tracker = ValueTracker(0.0)
        marker = Dot(color=GOLD, radius=0.075)
        tangent_arrow = Arrow(ORIGIN, RIGHT * 0.4, color=GOLD, buff=0, stroke_width=4)

        def state() -> tuple[np.ndarray, np.ndarray]:
            clock = temporal_coordinate(
                float(tracker.get_value()),
                "quasiperiodic",
            )
            theta = 2.0 * np.pi * clock
            position = np.asarray(
                [
                    np.cos(theta) + coefficient * np.cos(3.0 * theta),
                    np.sin(theta) - coefficient * np.sin(3.0 * theta),
                    0.0,
                ]
            ) * 1.75
            derivative = np.asarray(
                [
                    -np.sin(theta) - 3.0 * coefficient * np.sin(3.0 * theta),
                    np.cos(theta) - 3.0 * coefficient * np.cos(3.0 * theta),
                    0.0,
                ]
            )
            derivative /= np.linalg.norm(derivative)
            return position, position + 0.52 * derivative

        marker.add_updater(lambda m: m.move_to(state()[0]))
        tangent_arrow.add_updater(lambda m: m.put_start_and_end_on(*state()))
        equation = self._equation(
            rf"N=\operatorname{{rot}}(\gamma)={rotation}"
            r"=\frac{1}{2\pi}\Delta\arg\gamma'(s)",
            font_size=37,
        )
        self.play(Create(path), run_time=self._duration(3.0, 0.55))
        self.add(marker, tangent_arrow)
        self.play(
            tracker.animate.set_value(1.0),
            run_time=self._duration(32.0, 1.6),
            rate_func=linear,
        )
        self._remove_equation(equation)
        path.clear_updaters()
        marker.clear_updaters()
        tangent_arrow.clear_updaters()
        self.play(FadeOut(VGroup(path, marker, tangent_arrow)), run_time=0.35)

    def _animate_guide_corrugation(self) -> None:
        parameter = np.linspace(0.0, 1.0, 801)
        base = _guide_base_curve(parameter)
        amplitude = ValueTracker(0.0)
        direction = ValueTracker(0.0)

        curve = VMobject(color="#70D8D0", stroke_width=4)

        def update_curve(mobject: VMobject) -> None:
            displacement = guide_corrugation_displacement(
                parameter,
                amplitude=amplitude.get_value(),
                waves=5,
                direction_angle=direction.get_value(),
            )
            points = base.copy()
            points[:, :2] += displacement
            mobject.set_points_as_corners(points)

        curve.add_updater(update_curve)
        update_curve(curve)
        guides = VGroup(
            Dot(base[0], color=GOLD),
            Dot(base[-1], color=GOLD),
            Line(LEFT * 2.5, RIGHT * 2.5, color="#48566C", stroke_width=1.4),
        )
        equation = self._equation(
            r"\delta(s,t)=h(t)e^{i\alpha(t)}"
            r"\left[-\sin(4\pi ns)+2i\sin(2\pi ns)\right]",
            font_size=36,
        )
        self.add(guides, curve)
        self.play(
            amplitude.animate.set_value(0.13),
            run_time=self._duration(17.0, 1.0),
            rate_func=linear,
        )
        self.play(
            direction.animate.set_value(np.pi / 2.0),
            amplitude.animate.set_value(0.20),
            run_time=self._duration(14.0, 1.0),
            rate_func=linear,
        )
        self.play(
            amplitude.animate.set_value(0.0),
            run_time=self._duration(14.0, 0.8),
            rate_func=linear,
        )
        curve.clear_updaters()
        self._remove_equation(equation)
        self.play(FadeOut(VGroup(guides, curve)), run_time=0.35)

    def _surface_group(self, time: float) -> VGroup:
        """Build one render keyframe with a single batched CUDA surface evaluation."""
        u_resolution = 25 if self._preview else 37
        s_resolution = 48 if self._preview else 96
        u_axis = np.linspace(0.0, 2.0, u_resolution, dtype=np.float64)
        s_axis = np.linspace(0.0, 1.0, s_resolution + 1, dtype=np.float64)
        U, S = np.meshgrid(u_axis, s_axis, indexing="ij")

        guide_s = np.linspace(0.0, 1.0, 193)
        guide_u = np.linspace(0.0, 2.0, 17)
        guide_specs = []
        query_u = [U.reshape(-1)]
        query_s = [S.reshape(-1)]

        for u_value in (0.20, 0.40, 0.65, 0.85, 1.0, 1.15, 1.35, 1.60, 1.80):
            query_u.append(np.full_like(guide_s, u_value))
            query_s.append(guide_s)
            guide_specs.append(("latitude", guide_s.size, u_value))

        for sector in range(self._parameters.num_strips):
            query_u.append(guide_u)
            query_s.append(np.full_like(guide_u, sector / self._parameters.num_strips))
            guide_specs.append(("meridian", guide_u.size, sector))

        # One device evaluation and one device-to-host transfer per visual keyframe.
        packed = evaluate_surface(
            np.concatenate(query_u),
            np.concatenate(query_s),
            time,
            parameters=self._parameters,
        )
        surface_count = U.size
        vertices = packed[:surface_count].reshape((*U.shape, 3))
        interpolator = RegularGridInterpolator(
            (u_axis, s_axis),
            vertices,
            method="linear",
            bounds_error=False,
            fill_value=None,
        )

        def point(u: float, v: float) -> np.ndarray:
            return 2.65 * interpolator(np.asarray([[u, v]], dtype=np.float64))[0]

        surface_resolution = (13, 48) if self._preview else (21, 80)
        surface = Surface(
            point,
            u_range=[0.0, 2.0],
            v_range=[0.0, 1.0],
            resolution=surface_resolution,
            fill_opacity=0.96,
            checkerboard_colors=False,
            stroke_color="#090B15",
            stroke_width=0.12,
        )
        rows = surface_resolution[0] - 1
        columns = surface_resolution[1] - 1
        fade = np.clip((time - 0.72) / 0.28, 0.0, 1.0)
        fade = fade * fade * (3.0 - 2.0 * fade)
        if len(surface.submobjects) == rows * columns:
            for index, face in enumerate(surface.submobjects):
                row, column = divmod(index, columns)
                u_mid = 2.0 * (row + 0.5) / rows
                s_mid = (column + 0.5) / columns
                strip = int(s_mid * self._parameters.num_strips)
                hemisphere = int(u_mid > 1.0)
                initial_color = GOLD if (strip + hemisphere) % 2 == 0 else PURPLE
                color = interpolate_color(initial_color, PURPLE, float(fade))
                face.set_fill(color, opacity=0.95)
                face.set_stroke("#080A12", opacity=0.28, width=0.10)

        guides = VGroup()
        cursor = surface_count
        for kind, count, coordinate in guide_specs:
            path = packed[cursor : cursor + count] * 2.65
            cursor += count
            line = VMobject()
            line.set_points_as_corners(path)
            if kind == "latitude":
                line.set_stroke(
                    color=GOLD if coordinate < 1.0 else PURPLE,
                    width=1.05,
                    opacity=0.92,
                )
            else:
                line.set_stroke("#D9D6EA", width=0.72, opacity=0.62)
            guides.add(line)

        return VGroup(surface, guides)

    def _animate_sphere_eversion(self) -> None:
        self.set_camera_orientation(phi=74 * DEGREES, theta=-48 * DEGREES, zoom=0.88)
        tracker = ValueTracker(0.0)
        geometry = self._surface_group(0.0)
        keyframe_count = (
            25
            if self._preview
            else int(os.environ.get("DFT_STUDIO_OUTSIDE_IN_KEYFRAMES", "121"))
        )
        if keyframe_count < 3:
            raise ValueError("DFT_STUDIO_OUTSIDE_IN_KEYFRAMES must be >= 3.")

        state = {
            "segment": 0,
            "start": geometry.copy(),
            "end": self._surface_group(1.0 / (keyframe_count - 1)),
        }

        def update_geometry(mobject: VGroup) -> None:
            current = float(np.clip(tracker.get_value(), 0.0, 1.0))
            scaled_time = current * (keyframe_count - 1)
            segment = min(int(scaled_time), keyframe_count - 2)
            if segment != state["segment"]:
                if segment == state["segment"] + 1:
                    state["start"] = state["end"]
                else:
                    state["start"] = self._surface_group(
                        segment / (keyframe_count - 1)
                    )
                state["end"] = self._surface_group(
                    (segment + 1) / (keyframe_count - 1)
                )
                state["segment"] = segment
            alpha = scaled_time - segment
            mobject.interpolate(state["start"], state["end"], float(alpha))

        geometry.add_updater(update_geometry)
        self.add(geometry)
        equation = self._equation(
            r"F_t:S^2\to\mathbb R^3,"
            r"\qquad \operatorname{rank}(dF_t)=2",
            font_size=40,
        )
        self.play(FadeIn(geometry), Write(equation), run_time=self._duration(2.0, 0.4))

        def wall_time(phase: float) -> float:
            return inverse_temporal_coordinate(
                phase,
                self._time_law,
            )
        phase_moves = (
            (wall_time(0.10), 70.0, -48.0, self._duration(16.0, 1.0)),
            (wall_time(0.23), 17.0, -35.0, self._duration(20.0, 1.0)),
            (wall_time(0.60), 43.0, 125.0, self._duration(34.0, 1.5)),
            (wall_time(0.93), 76.0, 208.0, self._duration(17.0, 1.0)),
            (1.00, 18.0, 280.0, self._duration(19.0, 1.1)),
        )
        for target, phi, theta, duration in phase_moves:
            self.move_camera(
                phi=phi * DEGREES,
                theta=theta * DEGREES,
                zoom=0.88,
                run_time=duration,
                added_anims=[tracker.animate.set_value(target)],
                rate_func=linear,
            )
        geometry.clear_updaters()
        self._remove_equation(equation)
        final_equation = self._equation(
            r"F_1(p)=-F_0(p)"
            r"\qquad"
            r"\deg(\nu_t)=1",
            font_size=40,
        )
        self.wait(self._duration(3.0, 0.8))
        self._remove_equation(final_equation)
        self.play(FadeOut(geometry), run_time=0.8)

    def _animate_conclusion(self) -> None:
        self.set_camera_orientation(phi=72 * DEGREES, theta=-42 * DEGREES, zoom=0.9)
        geometry = self._surface_group(1.0)
        equation = self._equation_block(
            r"F_0(p)=p,\qquad F_1(p)=-p",
            r"\deg(\nu_t)=1",
            font_size=44,
            line_buff=0.12,
        )
        self.add(geometry)
        self.play(
            FadeIn(geometry),
            Write(equation),
            run_time=self._duration(2.0, 0.4),
        )
        self.move_camera(
            phi=76 * DEGREES,
            theta=318 * DEGREES,
            zoom=0.94,
            run_time=self._duration(58.0, 1.2),
            rate_func=linear,
        )
        self.wait(self._duration(12.0, 0.8))
        self._remove_equation(equation)
        self.play(FadeOut(geometry), run_time=self._duration(1.0, 0.3))
