from manim import DOWN, UP, Axes, Create, Scene, Text, VMobject, Write

from dft_studio.experiments.spectral_leakage import run_spectral_leakage_experiment


class SpectralLeakage(Scene):
    def construct(self):
        result = run_spectral_leakage_experiment()
        title = Text("Off-bin spectral leakage", font_size=34).to_edge(UP)
        axes = Axes(
            x_range=[0, result.sample_rate_hz / 2, result.sample_rate_hz / 16],
            y_range=[0, max(result.boxcar_magnitude) * 1.1, max(result.boxcar_magnitude) / 4],
            x_length=10,
            y_length=4.5,
            tips=False,
        ).shift(DOWN * 0.4)
        points = [
            axes.c2p(float(freq), float(magnitude))
            for freq, magnitude in zip(
                result.boxcar_frequency_hz, result.boxcar_magnitude, strict=True
            )
        ]
        graph = VMobject().set_points_as_corners(points)
        note = Text(
            f"Observation: {result.observation_time_s:.3f} s | "
            f"bin spacing: {result.original_bin_spacing_hz:.1f} Hz",
            font_size=22,
        ).to_edge(DOWN)
        self.add(title, axes)
        self.play(Create(graph), Write(note))
        self.wait(1)
