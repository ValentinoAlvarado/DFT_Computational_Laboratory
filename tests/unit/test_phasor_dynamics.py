import numpy as np
import pytest

from dft_studio.visualization.fourier_curves import reconstruct_periodic_curve
from dft_studio.visualization.phasor_dynamics import (
    aggregate_phasor_vectors,
    damped_oscillator_state,
    dft_phasor_blocks,
    discrete_mode_phasors,
    lissajous_curve,
    lissajous_fourier_coefficients,
    phasor_chain_geometry,
    project_to_real_axis,
)


def test_lissajous_sparse_fourier_coefficients_reconstruct_exact_curve():
    parameters = np.linspace(0.0, 1.0, 4096, endpoint=False)
    options = {
        "amplitude_x": 1.0,
        "amplitude_y": 0.78,
        "frequency_x": 3,
        "frequency_y": 2,
        "phase_x": np.pi / 4,
        "phase_y": 0.13,
        "center": 0.12 - 0.08j,
    }
    coefficients = lissajous_fourier_coefficients(**options)
    exact = lissajous_curve(parameters, **options)
    reconstructed = reconstruct_periodic_curve(coefficients, parameters)
    assert np.max(np.abs(exact - reconstructed)) < 2e-14
    assert lissajous_curve(np.array([0.0]), **options)[0] == pytest.approx(
        lissajous_curve(np.array([1.0]), **options)[0]
    )


def test_epicycle_endpoint_projects_orthogonally_to_the_real_axis():
    from dft_studio.visualization.phasor_dynamics import (
        lissajous_curve,
        lissajous_fourier_coefficients,
    )

    options = {
        "amplitude_x": 1.0,
        "amplitude_y": 0.78,
        "frequency_x": 3,
        "frequency_y": 2,
        "phase_x": np.pi / 4,
        "phase_y": 0.13,
    }
    parameters = np.linspace(0.0, 1.0, 256, endpoint=False)
    coefficients = lissajous_fourier_coefficients(**options)
    harmonics = np.array(list(coefficients), dtype=np.int64)
    for parameter in parameters:
        components = np.array(
            [coefficients[k] * np.exp(2j * np.pi * k * parameter) for k in harmonics]
        )
        _, _, endpoint = phasor_chain_geometry(components)
        projection = complex(float(project_to_real_axis(endpoint)), 0.0)
        assert projection.real == pytest.approx(endpoint.real)
        assert endpoint - projection == pytest.approx(1j * endpoint.imag)
        assert endpoint.real == pytest.approx(
            lissajous_curve(np.array([parameter]), **options)[0].real,
            abs=2e-14,
        )


def test_real_axis_projection_rejects_non_finite_points():
    with pytest.raises(ValueError):
        project_to_real_axis(np.array([complex(np.nan, 0.0)]))


def test_damped_oscillator_matches_underdamped_closed_form_and_initial_state():
    time = np.linspace(0.0, 8.0, 3001)
    omega_n = np.sqrt(4.04)
    zeta = 0.2 / omega_n
    position, velocity = damped_oscillator_state(
        time,
        natural_frequency=omega_n,
        damping_ratio=zeta,
        initial_displacement=1.0,
        initial_velocity=-0.2,
    )
    expected = np.exp(-0.2 * time) * np.cos(2.0 * time)
    assert position == pytest.approx(expected, abs=2e-14)
    assert position[0] == pytest.approx(1.0)
    assert velocity[0] == pytest.approx(-0.2)


@pytest.mark.parametrize("damping_ratio", [1.0, 2.0])
def test_critical_and_overdamped_solutions_preserve_initial_conditions(damping_ratio):
    position, velocity = damped_oscillator_state(
        np.array([0.0, 0.2, 1.0]),
        natural_frequency=2.5,
        damping_ratio=damping_ratio,
        initial_displacement=1.3,
        initial_velocity=-0.4,
    )
    assert position[0] == pytest.approx(1.3)
    assert velocity[0] == pytest.approx(-0.4)
    assert np.all(np.isfinite(position))
    assert np.all(np.isfinite(velocity))


def test_aggregate_vectors_reduces_render_count_without_changing_resultant():
    vectors = np.exp(1j * np.linspace(0.0, 17.0, 12000))
    grouped = aggregate_phasor_vectors(vectors, max_vectors=128)
    assert grouped.size == 128
    assert np.sum(grouped) == pytest.approx(np.sum(vectors), abs=2e-11)


def test_dft_block_phasors_sum_to_the_exact_dft_bin():
    rng = np.random.default_rng(2026)
    samples = rng.normal(size=4096) + 1j * rng.normal(size=4096)
    for bin_index in (0, 7, 255, 2048, -3):
        vectors = dft_phasor_blocks(samples, bin_index, block_count=96)
        assert vectors.size == 96
        assert np.sum(vectors) == pytest.approx(np.fft.fft(samples)[bin_index], abs=2e-10)


def test_discrete_pole_residue_modes_reconstruct_modal_sample():
    poles = np.array([0.82 * np.exp(0.4j), 0.63 * np.exp(-0.9j)])
    residues = np.array([1.2 + 0.1j, -0.3 + 0.8j])
    for sample_index in range(12):
        components = discrete_mode_phasors(poles, residues, sample_index)
        expected = np.sum(residues * poles**sample_index)
        assert np.sum(components) == pytest.approx(expected)


def test_phasor_chain_geometry_preserves_exact_head_to_tail_sum():
    components = np.array([1.0 + 0.2j, -0.4 + 0.6j, 0.15 - 0.8j])
    starts, ends, endpoint = phasor_chain_geometry(components, origin=0.3 - 0.1j)
    assert starts[0] == pytest.approx(0.3 - 0.1j)
    assert ends[-1] == pytest.approx(0.3 - 0.1j + np.sum(components))
    assert endpoint == pytest.approx(ends[-1])
    assert ends[:-1] == pytest.approx(starts[1:])
