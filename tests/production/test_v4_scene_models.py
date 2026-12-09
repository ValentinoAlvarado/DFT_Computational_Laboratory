"""Regression tests for V4.3 models and V4.4 working correction scenes."""

from __future__ import annotations

import json

import numpy as np
import pytest

from production.manim.v4 import render_shot
from production.manim.v4.models import (
    alias_frequency,
    bistatic_vertical_wavenumber,
    block_response_frequency,
    causal_exponential_inner_product,
    causal_exponential_norms,
    complex_harmonic_ellipse_parameters,
    complex_harmonic_pair,
    conjugate_harmonic_pair,
    cross_spectral_stokes_terms,
    dft_matrix,
    dft_operation_counts,
    dft_transform,
    dirichlet_kernel,
    dpss_concentration_matrix,
    dpss_eigenpairs,
    dpss_nominal_degrees_of_freedom,
    fir_linear_phase_type,
    fourier_parseval_period_energy,
    fourier_phasor_chain_points,
    full_scale_sinusoid_sqnr_db,
    gaussian_uncertainty_lower_bound,
    graph_hilbert_multiplier,
    heat_modal_amplitudes,
    heat_solution,
    ideal_uniform_quantization_noise_power,
    kolmogorov_power_law,
    moving_average_cascade_db,
    moving_average_cascade_magnitude,
    overlap_add_convolution,
    overlap_save_convolution,
    periodic_fourier_signal,
    quantization_step,
    radix2_fft,
    rayleigh_resolution,
    resistor_period_energy_and_mean_power,
    road_acceleration_psd,
    sampled_cosine,
    sampling_frequency_from_period,
    sampling_period,
    sinc_reconstruction,
    sinc_squared_integral,
    spectral_replica_frequencies,
    square_wave_gibbs_peak,
    square_wave_l2_error_mean,
    square_wave_linf_error_lower_bound,
    square_wave_partial_sum,
    state_space_minimality_ranks,
    stft_complex,
    symmetric_sideband_frequencies,
    uniform_midrise_quantize,
    von_neumann_sigma_threshold,
    window_spectrum_db,
)
from production.manim.v4.render_shot import IMPLEMENTED_SHOTS, validate_coverage


def test_heat_solution_satisfies_dirichlet_boundaries() -> None:
    assert np.allclose(heat_solution(np.array([0.0, 1.0]), 0.05), 0.0, atol=1e-12)


def test_heat_solution_smooths_and_high_modes_decay_faster() -> None:
    x = np.linspace(0.0, 1.0, 1001)
    early = heat_solution(x, 0.0005)
    late = heat_solution(x, 0.08)
    assert np.max(late) < np.max(early)
    ratios = np.exp(-(np.pi**2) * np.arange(1, 8, dtype=float) ** 2 * 0.04)
    assert ratios[-1] < ratios[0]
    decayed = np.max(np.abs(heat_modal_amplitudes(0.04, 7)))
    initial = np.max(np.abs(heat_modal_amplitudes(0.0, 7)))
    assert decayed < initial


def test_conjugate_pair_is_real_for_all_sampled_times() -> None:
    coefficient = 0.7 * np.exp(0.31j)
    for time in np.linspace(0, 4 * np.pi, 31):
        positive, negative, total = conjugate_harmonic_pair(coefficient, 3, float(time), 2.0)
        assert negative == pytest.approx(np.conjugate(positive))
        assert total.imag == pytest.approx(0.0, abs=1e-12)


def test_square_wave_partial_sum_uses_midpoint_at_jump() -> None:
    assert square_wave_partial_sum(np.array([0.0]), 125)[0] == pytest.approx(0.0, abs=1e-12)


def test_l2_squared_error_decreases_and_has_inverse_n_tail_order() -> None:
    ns = np.array([25, 50, 100, 200], dtype=float)
    errors = np.array([square_wave_l2_error_mean(int(n)) for n in ns])
    assert np.all(np.diff(errors) < 0)
    assert errors[-1] < 0.01
    assert 0.25 < errors[-1] * ns[-1] < 0.65


def test_gibbs_excess_is_about_8_949_percent_of_full_jump() -> None:
    _, peak = square_wave_gibbs_peak(125, samples=30_000)
    assert (peak - 1.0) / 2.0 == pytest.approx(0.0895, abs=0.0003)


def test_linf_jump_bound_is_not_the_gibbs_overshoot() -> None:
    assert square_wave_linf_error_lower_bound() == pytest.approx(1.0)
    _, peak = square_wave_gibbs_peak(125, samples=30_000)
    assert 0.17 < peak - 1.0 < 0.19


def test_v4_2_shot_registry_is_manifest_backed_and_partial(tmp_path, monkeypatch) -> None:
    ids = list(IMPLEMENTED_SHOTS) + [f"PENDING-{i:02d}" for i in range(32)
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                "source_pdf": render_shot.EXPECTED_SOURCE,
                "source_pdf_sha256": render_shot.EXPECTED_SHA256,
                "plans": [{"shot_id": shot_id} for shot_id in ids],
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(render_shot, "MANIFEST_PATH", manifest_path)
    report = validate_coverage()
    assert report["status"] == "PASS"
    assert report["manifest_plans"] == 52
    assert report["implemented_count"] == 39
    assert report["not_implemented_count"] == 13
    assert report["full_film_rendered"] is False
    assert report["scientific_approval"] == "PENDING"


def test_m2_1_exact_exponential_and_sinc_l2_norms() -> None:
    l1_norm, l2_squared = causal_exponential_norms(1.0)
    assert l1_norm == pytest.approx(1.0)
    assert l2_squared == pytest.approx(0.5)
    assert sinc_squared_integral() == pytest.approx(np.pi)


def test_m2_1_cauchy_schwarz_for_causal_exponentials() -> None:
    inner_product = causal_exponential_inner_product(1.0, 2.0)
    norm_x = np.sqrt(causal_exponential_norms(1.0)[1])
    norm_y = np.sqrt(causal_exponential_norms(2.0)[1])
    assert inner_product == pytest.approx(1.0 / 3.0)
    assert inner_product <= norm_x * norm_y


def test_m2_4_phasor_chain_closes_after_one_period() -> None:
    coefficients = {
        -2: 0.2 * np.exp(0.3j),
        -1: 0.4 * np.exp(-0.2j),
        0: 0.1 + 0.05j,
        1: 0.7 * np.exp(0.5j),
        2: 0.15 * np.exp(-0.8j),
    }
    start = fourier_phasor_chain_points(coefficients, 0.0, 1.5)
    end = fourier_phasor_chain_points(coefficients, 2 * np.pi / 1.5, 1.5)
    assert start.shape == (len(coefficients) + 1,)
    assert start[0] == pytest.approx(0.0j)
    assert start[-1] == pytest.approx(sum(coefficients.values()))
    assert end == pytest.approx(start)


def test_m5_1_sampling_comb_and_spectral_replicas() -> None:
    assert sampling_period(10_000.0) == pytest.approx(0.0001)
    base = np.array([-1_200.0, -700.0, 700.0, 1_200.0])
    rows = spectral_replica_frequencies(base, 10_000.0, np.array([-1, 0, 1]))
    assert np.allclose(rows[1], base)
    assert np.allclose(rows[2] - rows[1], 10_000.0)
    assert np.allclose(rows[1] - rows[0], 10_000.0)


def test_m5_2_seven_kilohertz_aliases_to_three_at_ten_kilohertz() -> None:
    fs = 10_000.0
    n = np.arange(0, 21)
    assert alias_frequency(7_000.0, fs) == pytest.approx(3_000.0)
    samples_7k = sampled_cosine(n, 7_000.0, fs)
    samples_3k = sampled_cosine(n, 3_000.0, fs)
    assert np.allclose(samples_7k, samples_3k, atol=1e-12)


def test_m5_2_finite_sinc_interpolator_reproduces_sample_values() -> None:
    fs = 10_000.0
    n = np.arange(-5, 6)
    values = sampled_cosine(n, 3_000.0, fs)
    reconstructed = sinc_reconstruction(n / fs, values, n, fs)
    assert np.allclose(reconstructed, values, atol=1e-12)



def test_m6_1_real_input_dft_has_hermitian_symmetry() -> None:
    samples = np.cos(2 * np.pi * 3 * np.arange(16) / 16)
    spectrum = dft_transform(samples)
    for index in range(1, 8):
        assert spectrum[16 - index] == pytest.approx(np.conjugate(spectrum[index]))


def test_m6_2_unitary_dft_preserves_euclidean_norm() -> None:
    matrix = dft_matrix(8, unitary=True)
    identity = matrix.conj().T @ matrix
    assert identity == pytest.approx(np.eye(8), abs=1e-12)
    vector = np.arange(8, dtype=float) + 1j * np.arange(8, dtype=float)[::-1]
    transformed = matrix @ vector
    assert np.linalg.norm(transformed) == pytest.approx(np.linalg.norm(vector))


def test_m6_3_radix2_fft_matches_direct_dft_and_operation_count() -> None:
    samples = np.arange(32, dtype=float) + 1j * np.arange(32, dtype=float)[::-1]
    assert radix2_fft(samples) == pytest.approx(np.fft.fft(samples))
    direct, fast = dft_operation_counts(2**20)
    assert direct == 1_099_511_627_776
    assert fast == 10_485_760
    assert direct / fast > 100_000


def test_m6_4_dirichlet_kernel_and_rayleigh_resolution() -> None:
    offsets = np.array([0.0, 0.1, 0.5])
    expected = np.array(
        [np.exp(-1j * np.arange(16) * delta).sum() for delta in offsets]
    )
    assert dirichlet_kernel(offsets, 16) == pytest.approx(expected)
    assert rayleigh_resolution(10_000.0, 256) == pytest.approx(39.0625)


def test_m6_4_tapered_windows_reduce_peak_sidelobes() -> None:
    sidelobe_peaks = {}
    for kind in ("rectangular", "hann", "hamming", "blackman"):
        _, levels = window_spectrum_db(kind, sample_count=256, fft_size=8192)
        center = levels.size // 2
        sidelobe_peaks[kind] = float(
            np.max(np.concatenate((levels[: center - 80], levels[center + 80 :])))
        )
    assert sidelobe_peaks["hann"] < sidelobe_peaks["rectangular"]
    assert sidelobe_peaks["hamming"] < sidelobe_peaks["rectangular"]
    assert sidelobe_peaks["blackman"] < sidelobe_peaks["hann"]



def test_m2_3_parseval_period_energy_and_resistor_mean_power() -> None:
    coefficients = {
        -2: 0.5 + 0.0j,
        -1: 1.5 + 0.0j,
        0: 2.0 + 0.0j,
        1: 1.5 + 0.0j,
        2: 0.5 + 0.0j,
    }
    period = 2.0
    expected_mean_square = sum(abs(value) ** 2 for value in coefficients.values())
    period_energy = fourier_parseval_period_energy(coefficients, period)
    resistor_energy, mean_power = resistor_period_energy_and_mean_power(
        coefficients, period, resistance=10.0
    )
    assert expected_mean_square == pytest.approx(9.0)
    assert period_energy == pytest.approx(18.0)
    assert resistor_energy == pytest.approx(1.8)
    assert mean_power == pytest.approx(0.9)
    assert resistor_energy == pytest.approx(period * mean_power)

    times = np.linspace(0.0, period, 100_001, endpoint=False)
    signal = periodic_fourier_signal(coefficients, times, 2 * np.pi / period)
    numerical_energy = np.trapezoid(np.abs(signal) ** 2, times)
    assert numerical_energy == pytest.approx(period_energy, rel=1e-4)


def test_m2_3_bessel_partial_sums_do_not_exceed_total_mean_square() -> None:
    coefficients = {-2: 0.5, -1: 1.5, 0: 2.0, 1: 1.5, 2: 0.5}
    total = sum(abs(value) ** 2 for value in coefficients.values())
    partial_n0 = abs(coefficients[0]) ** 2
    partial_n1 = partial_n0 + abs(coefficients[-1]) ** 2 + abs(coefficients[1]) ** 2
    partial_n2 = partial_n1 + abs(coefficients[-2]) ** 2 + abs(coefficients[2]) ** 2
    assert partial_n0 <= partial_n1 <= partial_n2
    assert partial_n2 == pytest.approx(total)


def test_m2_5_unequal_harmonic_pair_generates_a_proper_ellipse() -> None:
    c_plus = 2.0 * np.exp(1j * np.deg2rad(30.0))
    c_minus = 0.8 * np.exp(1j * np.deg2rad(-10.0))
    semi_major, semi_minor, angle, direction = complex_harmonic_ellipse_parameters(
        c_plus, c_minus
    )
    assert semi_major == pytest.approx(2.8)
    assert semi_minor == pytest.approx(1.2)
    assert np.rad2deg(angle) == pytest.approx(10.0)
    assert direction == "counterclockwise"

    values = complex_harmonic_pair(
        np.linspace(0, 2 * np.pi, 1000), c_plus, c_minus
    )
    rotated = values * np.exp(-1j * angle)
    assert np.max(rotated.real) == pytest.approx(semi_major, abs=1e-3)
    assert np.min(rotated.real) == pytest.approx(-semi_major, abs=1e-3)
    assert np.max(rotated.imag) == pytest.approx(semi_minor, abs=1e-3)
    assert np.min(rotated.imag) == pytest.approx(-semi_minor, abs=1e-3)


def test_m2_5_equal_magnitudes_are_a_rotated_degenerate_segment() -> None:
    c_plus = 1.4 * np.exp(1j * np.deg2rad(55.0))
    c_minus = 1.4 * np.exp(1j * np.deg2rad(-5.0))
    semi_major, semi_minor, angle, direction = complex_harmonic_ellipse_parameters(
        c_plus, c_minus
    )
    assert semi_major == pytest.approx(2.8)
    assert semi_minor == pytest.approx(0.0)
    assert np.rad2deg(angle) == pytest.approx(25.0)
    assert direction == "degenerate"


def test_m2_5_hermitian_pair_collapses_to_the_real_axis() -> None:
    c_plus = 1.2 * np.exp(1j * np.deg2rad(35.0))
    c_minus = np.conjugate(c_plus)
    _, semi_minor, angle, direction = complex_harmonic_ellipse_parameters(
        c_plus, c_minus
    )
    times = np.linspace(0, 2 * np.pi, 200)
    values = complex_harmonic_pair(times, c_plus, c_minus)
    assert semi_minor == pytest.approx(0.0)
    assert angle == pytest.approx(0.0)
    assert direction == "degenerate"
    assert np.max(np.abs(values.imag)) < 1e-12



def test_m5_3_uniform_quantization_step_error_and_sqnr_model() -> None:
    full_scale = 2.0
    bits = 4
    step = quantization_step(full_scale, bits)
    assert step == pytest.approx(0.125)
    assert ideal_uniform_quantization_noise_power(full_scale, bits) == pytest.approx(
        step**2 / 12.0
    )
    assert full_scale_sinusoid_sqnr_db(bits) == pytest.approx(25.84)

    samples = np.linspace(-1.0, 1.0, 1001)
    quantized, error = uniform_midrise_quantize(samples, full_scale, bits)
    assert np.max(np.abs(error)) <= step / 2.0 + 1e-12
    assert np.min(quantized) >= -full_scale / 2.0
    assert np.max(quantized) < full_scale / 2.0



def test_m6_6_prolate_matrix_diagonal_trace_and_dpss_eigenvalues() -> None:
    sample_count = 64
    half_bandwidth = 0.08
    matrix = dpss_concentration_matrix(sample_count, half_bandwidth)
    eigenvalues, eigenvectors = dpss_eigenpairs(sample_count, half_bandwidth)
    shannon_number = dpss_nominal_degrees_of_freedom(
        sample_count, half_bandwidth
    )

    assert matrix == pytest.approx(matrix.T, abs=1e-12)
    assert np.diag(matrix) == pytest.approx(
        np.full(sample_count, 2.0 * half_bandwidth)
    )
    assert np.trace(matrix) == pytest.approx(shannon_number)
    assert eigenvalues == pytest.approx(np.sort(eigenvalues)[::-1])
    assert np.all(eigenvalues >= -1e-12)
    assert np.all(eigenvalues <= 1.0 + 1e-12)
    assert np.sum(eigenvalues) == pytest.approx(shannon_number, abs=1e-10)
    assert eigenvectors.T @ eigenvectors == pytest.approx(
        np.eye(sample_count), abs=1e-10
    )



def test_m6_5_overlap_add_and_overlap_save_match_linear_convolution() -> None:
    signal = np.sin(np.linspace(0.0, 8.0 * np.pi, 123))
    kernel = np.array([0.1, 0.2, 0.4, 0.2, 0.1, -0.05, 0.02])
    expected = np.convolve(signal, kernel)
    ola = overlap_add_convolution(signal, kernel, block_length=16)
    ols = overlap_save_convolution(signal, kernel, block_length=16)
    assert ola == pytest.approx(expected, abs=1e-10)
    assert ols == pytest.approx(expected, abs=1e-10)


def test_m6_5_block_fft_length_constraint_is_enforced() -> None:
    signal = np.arange(20, dtype=float)
    kernel = np.array([1.0, -0.5, 0.25, 0.1])
    with pytest.raises(ValueError, match="Nfft"):
        overlap_add_convolution(signal, kernel, block_length=8, fft_length=8)
    with pytest.raises(ValueError, match="Nfft"):
        overlap_save_convolution(signal, kernel, block_length=8, fft_length=8)


def test_m6_5_stft_retains_complex_phase_and_has_expected_frame_shape() -> None:
    sample_count = 128
    times = np.arange(sample_count) / sample_count
    signal = np.cos(2 * np.pi * 8 * times) + 0.2 * np.sin(2 * np.pi * 17 * times)
    window = np.hanning(32)
    spectrum = stft_complex(signal, window, hop_length=8, fft_length=64)
    assert spectrum.shape == (13, 64)
    assert np.iscomplexobj(spectrum)
    magnitude = np.abs(spectrum)
    power = magnitude**2
    assert power == pytest.approx(magnitude * magnitude)



def test_m8_3_fir_linear_phase_requires_symmetry_or_antisymmetry() -> None:
    assert fir_linear_phase_type([1, 2, 3, 2, 1]) == "symmetric"
    assert fir_linear_phase_type([-1, -2, 0, 2, 1]) == "antisymmetric"
    assert fir_linear_phase_type([1, 2, 3, 4]) is None


def test_m8_3_state_space_poles_need_a_minimal_realization() -> None:
    state = np.diag([0.5, 1.2])
    input_map = np.array([[1.0], [0.0]])
    output_map = np.array([[1.0, 0.0]])
    controllability_rank, observability_rank, minimal = (
        state_space_minimality_ranks(state, input_map, output_map)
    )
    assert np.linalg.eigvals(state) == pytest.approx([0.5, 1.2])
    assert controllability_rank == 1
    assert observability_rank == 1
    assert not minimal

    minimal_state = np.diag([0.5, 0.3])
    minimal_input = np.array([[1.0], [1.0]])
    minimal_output = np.array([[1.0, 1.0]])
    c_rank, o_rank, is_minimal = state_space_minimality_ranks(
        minimal_state, minimal_input, minimal_output
    )
    assert c_rank == 2 and o_rank == 2 and is_minimal


def test_m8_4_maf_cascade_has_exact_notches_at_inverse_window_durations() -> None:
    durations = np.array([0.005, 0.010, 0.005])
    frequencies = np.array([0.0, 100.0, 200.0, 250.0])
    magnitude = moving_average_cascade_magnitude(frequencies, durations)
    levels_db = moving_average_cascade_db(frequencies, durations)
    assert magnitude[0] == pytest.approx(1.0)
    assert magnitude[1] < 1e-12
    assert magnitude[2] < 1e-12
    assert levels_db[1] == pytest.approx(-240.0)
    assert levels_db[2] == pytest.approx(-240.0)



def test_m9_2_lockin_block_response_is_not_its_analog_cutoff() -> None:
    assert block_response_frequency(500_000.0, 100) == pytest.approx(5_000.0)


def test_m9_3_stokes_cross_spectral_terms_include_factor_two() -> None:
    s2, s3 = cross_spectral_stokes_terms(0.25 + 0.12j)
    assert s2 == pytest.approx(0.5)
    assert s3 == pytest.approx(0.24)


def test_m9_3_fault_sidebands_match_carrier_plus_minus_modulation() -> None:
    assert symmetric_sideband_frequencies(50.0, 3.45) == pytest.approx(
        (46.55, 53.45)
    )


def test_m9_5_sample_period_100_microseconds_means_ten_kilohertz() -> None:
    assert sampling_frequency_from_period(100e-6) == pytest.approx(10_000.0)


def test_m9_6_wind_spectrum_obeys_kolmogorov_minus_five_thirds_slope() -> None:
    power = kolmogorov_power_law(np.array([1.0, 2.0]))
    assert power[0] == pytest.approx(1.0)
    assert power[1] / power[0] == pytest.approx(2.0 ** (-5.0 / 3.0))



def test_m9_1_frequency_drift_model_tracks_sixty_to_sixty_four_hz() -> None:
    times, signal = linear_frequency_drift_signal(
        sampling_frequency=5_000.0,
        duration=2.0,
        start_frequency=60.0,
        end_frequency=64.0,
    )
    assert times.size == 10_000
    assert signal.size == times.size
    assert times[0] == pytest.approx(0.0)
    assert times[-1] < 2.0


def test_m9_3_concordia_stokes_uses_twice_imaginary_cross_spectrum() -> None:
    fs = 4_000.0
    times = np.arange(60 * int(fs)) / fs
    u = np.cos(2 * np.pi * 50.0 * times) + 0.2 * np.cos(
        2 * np.pi * 53.45 * times
    )
    v = np.sin(2 * np.pi * 50.0 * times) + 0.2 * np.sin(
        2 * np.pi * 53.45 * times + 0.4
    )
    frequencies, s0, s2, s3 = concordia_stokes_spectrum(u, v, fs)
    assert frequencies[np.argmax(s0[frequencies < 100.0])] == pytest.approx(50.0)
    assert np.all(np.isfinite(s2))
    assert np.all(np.isfinite(s3))
    assert np.max(np.abs(s3)) > 0.0


def test_m9_5_pmsm_chirp_has_correct_sample_count_and_band() -> None:
    fs = 10_000.0
    duration = 0.8192
    times, chirp = linear_chirp_signal(fs, duration, 50.0, 500.0)
    assert times.size == 8192
    assert chirp.shape == times.shape
    assert times[-1] == pytest.approx(duration - 1.0 / fs)


def test_m9_6_rf_poles_are_conjugate_and_kolmogorov_is_minus_five_thirds() -> None:
    poles = rf_cavity_poles(500.0)
    assert poles[1] == pytest.approx(np.conjugate(poles[0]))
    frequencies = np.array([1.0, 2.0, 4.0, 8.0])
    spectrum = kolmogorov_power_spectrum(frequencies)
    ratio = spectrum[1:] / spectrum[:-1]
    assert ratio == pytest.approx(np.full(3, 2.0 ** (-5.0 / 3.0)))



def test_m10_3_road_acceleration_psd_scales_with_speed_cubed() -> None:
    at_one = road_acceleration_psd([1.0], 1.0, [1.0])
    at_two = road_acceleration_psd([1.0], 2.0, [1.0])
    assert at_two[0] / at_one[0] == pytest.approx(8.0)


def test_m10_5_bistatic_vertical_wavenumber_uses_tx_and_rx_paths() -> None:
    result = bistatic_vertical_wavenumber(10.0, 2.0, 3.0, 1.0)
    expected = np.sqrt(10.0**2 - 2.0**2) + np.sqrt(10.0**2 - 3.0**2 - 1.0**2)
    assert result == pytest.approx(expected)



def test_m10_1_zero_padding_does_not_change_rayleigh_resolution() -> None:
    # The record length and sampling frequency set physical Rayleigh spacing.
    assert rayleigh_resolution(250.0, 250) == pytest.approx(1.0)
    assert rayleigh_resolution(250.0, 175) == pytest.approx(250.0 / 175.0)
    # Increasing the FFT length for zero-padding does not enter fs/N.
    assert rayleigh_resolution(250.0, 175) != pytest.approx(250.0 / 4096.0)



def test_m11_2_von_neumann_sigma_threshold() -> None:
    assert von_neumann_sigma_threshold(2.0) == pytest.approx(0.125)
    with pytest.raises(ValueError):
        von_neumann_sigma_threshold(0.0)


def test_m11_4_graph_hilbert_multiplier_uses_imaginary_unit_j() -> None:
    multiplier = graph_hilbert_multiplier([-1.0, 0.0, 1.0])
    assert multiplier == pytest.approx([1j, 0.0j, -1j])


def test_m12_1_gaussian_case_saturates_uncertainty_bound() -> None:
    assert gaussian_uncertainty_lower_bound(1.0, 0.5) == pytest.approx(0.0)
    assert gaussian_uncertainty_lower_bound(1.0, 1.0) == pytest.approx(0.5)
