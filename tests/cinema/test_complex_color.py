import numpy as np

from dft_studio.cinema.complex_color import ComplexFieldColorMapper, ComplexFieldScale


def test_phase_controls_hue_and_magnitude_controls_height() -> None:
    mapper = ComplexFieldColorMapper(ComplexFieldScale(-2.0, 2.0))
    values = np.array([[1 + 0j, 10 + 0j, 1j, -1 + 0j]], dtype=np.complex128)

    result = mapper.map(values)

    assert result.rgb.shape == (1, 4, 3)
    assert result.height[0, 1] > result.height[0, 0]
    assert np.isclose(result.phase_radians[0, 0], 0.0)
    assert np.isclose(result.phase_radians[0, 2], np.pi / 2.0)
    assert result.valid_mask.all()


def test_phase_hue_is_cyclic_at_negative_and_positive_pi() -> None:
    mapper = ComplexFieldColorMapper(ComplexFieldScale(-2.0, 2.0))
    epsilon = 1e-5
    values = np.array([[np.exp(1j * (np.pi - epsilon)), np.exp(1j * (-np.pi + epsilon))]])

    colors = mapper.map(values).rgb[0].astype(np.int16)

    assert np.max(np.abs(colors[0] - colors[1])) <= 1


def test_zero_modulus_is_desaturated_because_phase_is_undefined() -> None:
    mapper = ComplexFieldColorMapper(ComplexFieldScale(-3.0, 1.0))
    result = mapper.map(np.array([[0j]], dtype=np.complex128))

    assert result.valid_mask[0, 0]
    assert result.height[0, 0] == 0.0
    assert result.rgb[0, 0, 0] == result.rgb[0, 0, 1] == result.rgb[0, 0, 2]


def test_non_finite_values_are_masked_without_invalid_color_output() -> None:
    mapper = ComplexFieldColorMapper(ComplexFieldScale(-2.0, 2.0))
    result = mapper.map(np.array([[1 + 1j, complex(np.nan, 0)]]))

    assert result.valid_mask.tolist() == [[True, False]]
    assert np.all(result.rgb[0, 1] == 0)
    assert np.isnan(result.phase_radians[0, 1])
