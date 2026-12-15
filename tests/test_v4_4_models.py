from __future__ import annotations

import numpy as np
import pytest

from dft_studio.production.v4_4_models import (
    alias_frequency_hz,
    ideal_antialias_response,
    bilateral_harmonic_pair,
    bilateral_pair_ellipse_parameters,
    bessel_partial_energy,
    bilinear_s_to_z,
    cavity_wake_poles,
    causal_exponential_lti_eigenvalue,
    circular_gaussian_smooth,
    closed_contour_metrics,
    complex_contour_fourier_coefficients,
    complex_fourier_partial_sum,
    discrete_fourier_transform,
    discrete_inner_product,
    dpss_concentration_matrix,
    dpss_eigensystem,
    exponential_s_to_z,
    fir_frequency_response,
    gaussian_derivative_fourier_transform,
    gaussian_fourier_transform,
    gaussian_time_signal,
    heat_equation_profile,
    heat_sine_series_coefficients,
    iir_frequency_response,
    load_svg_polyline,
    moving_average_frequency_response,
    moving_average_zeros,
    one_bit_dither_quantize,
    orthogonal_projection,
    overlap_add_convolution,
    parseval_periodic_energy,
    periodized_gaussian_fourier_coefficients,
    radix2_nontrivial_complex_multiplications,
    rectangular_window_sinc_response,
    real_trigonometric_to_complex,
    resample_closed_contour_arclength,
    sampled_spectrum_replicas,
    sinc_interpolate,
    short_time_fourier_transform,
    signed_contour_curvature,
    stokes_spectral_parameters,
    square_wave_fourier,
    theoretical_sine_sqnr_db,
    uniform_quantize,
    vehicle_acceleration_psd,
    von_neumann_sigma_threshold,
    wind_transfer_function,
    mimo_sar_vertical_wavenumber,
    unitary_dft_matrix,
    windowed_spectrum_db,
)


def test_rectangular_heat_coefficients_match_numeric_projection() -> None:
    length = 4.0
    positions = np.linspace(0.0, length, 200_001)
    dx = positions[1] - positions[0]
    initial = ((positions > length / 3) & (positions < 2 * length / 3)).astype(float)
    coefficients = heat_sine_series_coefficients(6, length)

    for index, coefficient in enumerate(coefficients, start=1):
        basis = np.sin(index * np.pi * positions / length)
        numeric = 2.0 / length * np.sum(initial * basis) * dx
        assert coefficient == pytest.approx(numeric, abs=2e-5)


def test_heat_profile_obeys_dirichlet_boundaries() -> None:
    positions = np.linspace(0.0, 4.0, 501)
    profile = heat_equation_profile(
        positions,
        0.75,
        length=4.0,
        diffusivity=0.55,
    )
    assert profile[0] == pytest.approx(0.0, abs=1e-12)
    assert profile[-1] == pytest.approx(0.0, abs=1e-12)


def test_heat_equation_energy_decreases_with_time() -> None:
    positions = np.linspace(0.0, 4.0, 20_001)
    dx = positions[1] - positions[0]
    energies = []
    for time in (0.0, 0.25, 0.75, 1.5):
        profile = heat_equation_profile(
            positions,
            time,
            length=4.0,
            diffusivity=0.55,
        )
        energies.append(float(np.sum(profile**2) * dx))
    assert all(later < earlier for earlier, later in zip(energies, energies[1:], strict=False))


def test_heat_profile_rejects_nonphysical_inputs() -> None:
    positions = np.linspace(0.0, 4.0, 10)
    with pytest.raises(ValueError, match="non-negative"):
        heat_equation_profile(
            positions,
            -0.1,
            length=4.0,
            diffusivity=0.55,
        )
    with pytest.raises(ValueError, match="diffusivity"):
        heat_equation_profile(
            positions,
            0.1,
            length=4.0,
            diffusivity=-0.55,
        )


def test_square_wave_fourier_partial_sums_reduce_integrated_error() -> None:
    positions = np.linspace(-np.pi, np.pi, 20_001)
    ideal = np.where(np.sin(positions) >= 0.0, 1.0, -1.0)
    dx = positions[1] - positions[0]
    errors = []
    for max_harmonic in (5, 25, 125, 500):
        approximation = square_wave_fourier(positions, max_harmonic)
        errors.append(float(np.sum((ideal - approximation) ** 2) * dx))
    assert all(later < earlier for earlier, later in zip(errors, errors[1:], strict=False))


def test_square_wave_gibbs_excess_matches_source_limit() -> None:
    positions = np.linspace(1e-5, 0.2, 200_001)
    approximation = square_wave_fourier(positions, 500)
    excess = float(np.max(approximation) - 1.0)
    # The jump is Delta=2, so 0.08949*|Delta| is about 0.17898.
    assert excess == pytest.approx(0.17898, abs=3e-5)


def test_square_wave_model_rejects_invalid_harmonic_count() -> None:
    with pytest.raises(ValueError, match="positive integer"):
        square_wave_fourier(np.linspace(-1.0, 1.0, 10), 0)


def test_seven_khz_tone_aliases_to_three_khz_at_ten_khz_sampling() -> None:
    assert alias_frequency_hz(7000.0, 10000.0) == pytest.approx(3000.0)
    assert alias_frequency_hz(3000.0, 10000.0) == pytest.approx(3000.0)


def test_sampled_seven_and_three_khz_cosines_are_identical() -> None:
    sample_index = np.arange(0, 11, dtype=float)
    high = np.cos(2.0 * np.pi * 0.7 * sample_index)
    alias = np.cos(2.0 * np.pi * 0.3 * sample_index)
    np.testing.assert_allclose(high, alias, atol=1e-12)


def test_radix2_fft_complex_multiplication_count() -> None:
    assert radix2_nontrivial_complex_multiplications(2**20) == 10_485_760
    with pytest.raises(ValueError, match="power of two"):
        radix2_nontrivial_complex_multiplications(1000)


def test_dpss_concentration_matrix_is_symmetric_with_2w_diagonal() -> None:
    matrix = dpss_concentration_matrix(64, 4.0)
    np.testing.assert_allclose(matrix, matrix.T, atol=1e-14)
    np.testing.assert_allclose(np.diag(matrix), 2.0 * 4.0 / 64.0)


def test_dpss_eigensystem_is_orthonormal_and_sorted() -> None:
    matrix = dpss_concentration_matrix(64, 4.0)
    eigenvalues, eigenvectors = dpss_eigensystem(64, 4.0)
    assert np.all(np.diff(eigenvalues) <= 0.0)
    np.testing.assert_allclose(
        eigenvectors.T @ eigenvectors,
        np.eye(64),
        atol=2e-12,
    )
    np.testing.assert_allclose(
        matrix @ eigenvectors[:, 0],
        eigenvalues[0] * eigenvectors[:, 0],
        atol=2e-12,
    )


def test_dpss_eigenvalue_transition_occurs_near_two_nw() -> None:
    eigenvalues, _ = dpss_eigensystem(64, 4.0)
    assert np.all(eigenvalues[:7] > 0.9)
    assert eigenvalues[7] < 0.75


def test_unequal_bilateral_pair_has_non_degenerate_ellipse() -> None:
    c_positive = 3.0 * np.exp(1j * np.deg2rad(50.0))
    c_negative = 1.2 * np.exp(-1j * np.deg2rad(30.0))
    semimajor, semiminor, orientation = bilateral_pair_ellipse_parameters(
        c_positive,
        c_negative,
    )
    assert semimajor == pytest.approx(4.2)
    assert semiminor == pytest.approx(1.8)
    assert np.rad2deg(orientation) == pytest.approx(10.0)


def test_equal_bilateral_magnitudes_collapse_to_a_segment() -> None:
    c_positive = 2.0 * np.exp(1j * 0.7)
    c_negative = 2.0 * np.exp(-1j * 0.2)
    _, semiminor, _ = bilateral_pair_ellipse_parameters(
        c_positive,
        c_negative,
    )
    assert semiminor == pytest.approx(0.0, abs=1e-14)


def test_bilateral_pair_reconstruction_uses_both_signed_frequencies() -> None:
    parameter = np.array([0.0, np.pi / 2.0, np.pi])
    actual = bilateral_harmonic_pair(parameter, 3.0 + 0j, 1.0 + 0j)
    expected = np.array([4.0 + 0j, 0.0 + 2.0j, -4.0 + 0j])
    np.testing.assert_allclose(actual, expected, atol=1e-12)


def test_symmetric_fir_has_linear_phase_after_delay_removal() -> None:
    omega = np.linspace(0.0, np.pi, 201)
    response = fir_frequency_response(
        np.array([0.25, 0.5, 0.25]),
        omega,
    )
    delay_removed = response * np.exp(1j * omega)
    np.testing.assert_allclose(delay_removed.imag, 0.0, atol=2e-14)


def test_first_order_iir_frequency_response_matches_closed_form() -> None:
    omega = np.array([0.0, np.pi / 2.0, np.pi])
    response = iir_frequency_response(
        np.array([0.3]),
        np.array([1.0, -0.7]),
        omega,
    )
    expected = 0.3 / (1.0 - 0.7 * np.exp(-1j * omega))
    np.testing.assert_allclose(response, expected, atol=1e-14)
    assert abs(response[0]) == pytest.approx(1.0)


def test_moving_average_has_dc_unity_gain_and_unit_circle_zeros() -> None:
    n_taps = 12
    zero_frequencies = 2.0 * np.pi * np.arange(1, n_taps) / n_taps
    response = moving_average_frequency_response(n_taps, zero_frequencies)
    assert abs(moving_average_frequency_response(n_taps, np.array([0.0]))[0]) == pytest.approx(1.0)
    np.testing.assert_allclose(response, 0.0, atol=1.2e-15)
    zeros = moving_average_zeros(n_taps)
    np.testing.assert_allclose(np.abs(zeros), 1.0, atol=1e-14)
    assert not np.any(np.isclose(zeros, 1.0))


def test_uniform_quantizer_step_and_error_bound() -> None:
    signal = np.array([-1.0, -0.91, -0.10, 0.0, 0.10, 0.91, 1.0])
    quantized, step = uniform_quantize(signal, bits=4)
    assert step == pytest.approx(0.125)
    assert np.max(np.abs(signal - quantized)) <= step / 2.0 + 1e-12
    assert quantized.min() >= -1.0 + step / 2.0
    assert quantized.max() <= 1.0 - step / 2.0


def test_ideal_full_scale_sine_sqnr_formula() -> None:
    assert theoretical_sine_sqnr_db(4) == pytest.approx(25.84)
    assert theoretical_sine_sqnr_db(8) == pytest.approx(49.92)


def test_hann_window_reduces_off_bin_spectral_sidelobes() -> None:
    n_samples = 64
    n = np.arange(n_samples, dtype=float)
    frequency = 5.3 / n_samples
    signal = np.cos(2.0 * np.pi * frequency * n)
    rectangular = np.ones(n_samples)
    hann = 0.5 - 0.5 * np.cos(2.0 * np.pi * n / (n_samples - 1))

    rect_frequency, rect_db = windowed_spectrum_db(signal, rectangular, 4096)
    hann_frequency, hann_db = windowed_spectrum_db(signal, hann, 4096)
    assert rect_frequency.shape == hann_frequency.shape
    leakage_mask = (np.abs(rect_frequency - frequency) > 3.0 / n_samples) & (rect_frequency < 0.45)
    assert np.max(hann_db[leakage_mask]) < np.max(rect_db[leakage_mask]) - 15.0


def test_zero_padding_densifies_frequency_grid_without_new_signal_samples() -> None:
    signal = np.cos(2.0 * np.pi * 0.13 * np.arange(64))
    window = np.ones(64)
    coarse_frequency, _ = windowed_spectrum_db(signal, window, 64)
    dense_frequency, _ = windowed_spectrum_db(signal, window, 4096)
    assert len(dense_frequency) > len(coarse_frequency)
    assert coarse_frequency[-1] == pytest.approx(0.5)
    assert dense_frequency[-1] == pytest.approx(0.5)


def test_dft_of_real_cosine_has_conjugate_symmetric_bins() -> None:
    size = 16
    n = np.arange(size)
    sequence = np.cos(2.0 * np.pi * 3.0 * n / size)
    spectrum = discrete_fourier_transform(sequence)
    np.testing.assert_allclose(
        spectrum[1:size],
        np.conjugate(spectrum[:0:-1]),
        atol=2e-14,
    )
    assert spectrum[3] == pytest.approx(8.0 + 0.0j)
    assert spectrum[13] == pytest.approx(8.0 + 0.0j)


def test_unitary_dft_matrix_preserves_energy_and_is_orthonormal() -> None:
    matrix = unitary_dft_matrix(8)
    np.testing.assert_allclose(
        matrix.conj().T @ matrix,
        np.eye(8),
        atol=2e-14,
    )
    vector = np.array([1.0, 2.0, 0.0, -1.0, 0.5, -0.5, 3.0, 1.5])
    np.testing.assert_allclose(
        np.linalg.norm(matrix @ vector),
        np.linalg.norm(vector),
        atol=2e-14,
    )


def test_real_trigonometric_coefficients_have_hermitian_symmetry() -> None:
    coefficients = real_trigonometric_to_complex(
        {1: 0.8, 2: -0.2},
        {1: 0.0, 2: 0.35},
        a0=0.4,
    )
    for harmonic in (1, 2):
        assert coefficients[-harmonic] == pytest.approx(np.conjugate(coefficients[harmonic]))
    assert coefficients[0] == pytest.approx(0.2 + 0j)


def test_complex_fourier_sum_matches_real_trigonometric_form() -> None:
    a_coefficients = {1: 0.8, 2: -0.2}
    b_coefficients = {1: 0.0, 2: 0.35}
    coefficients = real_trigonometric_to_complex(
        a_coefficients,
        b_coefficients,
        a0=0.4,
    )
    time = np.linspace(0.0, 2.0 * np.pi, 401)
    real_form = 0.2 + sum(
        a_coefficients[k] * np.cos(k * time) + b_coefficients[k] * np.sin(k * time)
        for k in a_coefficients
    )
    complex_form = complex_fourier_partial_sum(coefficients, time)
    np.testing.assert_allclose(complex_form.real, real_form, atol=2e-14)
    np.testing.assert_allclose(complex_form.imag, 0.0, atol=2e-14)


def test_fourier_coefficient_conversion_rejects_inconsistent_indices() -> None:
    with pytest.raises(ValueError, match="identical positive indices"):
        real_trigonometric_to_complex({1: 0.5}, {2: 0.25})


def test_hermitian_inner_product_is_linear_in_first_argument() -> None:
    x = np.array([1.0 + 1.0j, 2.0 - 1.0j])
    y = np.array([2.0 - 1.0j, -1.0 + 0.5j])
    actual = discrete_inner_product(x, y)
    expected = np.sum(x * np.conjugate(y))
    assert actual == pytest.approx(expected)


def test_orthogonal_projection_residual_is_orthogonal_to_basis() -> None:
    basis = np.array(
        [
            [1.0, 0.0],
            [0.0, 1.0],
            [1.0, 1.0],
            [1.0, -1.0],
        ],
        dtype=np.complex128,
    )
    vector = np.array([1.0, 2.0, 3.0, -1.0], dtype=np.complex128)
    projection, residual, coefficients = orthogonal_projection(vector, basis)
    np.testing.assert_allclose(basis.conj().T @ residual, 0.0, atol=1e-13)
    np.testing.assert_allclose(projection + residual, vector, atol=1e-13)
    assert coefficients.shape == (2,)


def test_orthogonal_projection_rejects_dependent_basis() -> None:
    basis = np.array([[1.0, 2.0], [2.0, 4.0], [3.0, 6.0]])
    with pytest.raises(ValueError, match="linearly independent"):
        orthogonal_projection(np.array([1.0, 2.0, 3.0]), basis)


def test_parseval_periodic_energy_uses_period_scaling() -> None:
    coefficients = np.array([1.0 + 0j, 0.5 + 0.2j, 0.5 - 0.2j])
    partial = bessel_partial_energy(coefficients)
    assert partial == pytest.approx(1.58)
    assert parseval_periodic_energy(coefficients, 2.0 * np.pi) == pytest.approx(
        2.0 * np.pi * partial
    )


def test_gaussian_fourier_pair_obeys_analytic_transform() -> None:
    omega = np.array([0.0, 0.5, 1.0, 2.0])
    sigma = 0.8
    expected = sigma * np.sqrt(2.0 * np.pi) * np.exp(-0.5 * (sigma * omega) ** 2)
    np.testing.assert_allclose(
        gaussian_fourier_transform(omega, sigma),
        expected,
        atol=1e-14,
    )


def test_periodized_gaussian_coefficients_equal_sampled_transform_over_period() -> None:
    harmonics = np.arange(-8, 9, dtype=int)
    period = 6.0
    sigma = 0.7
    coefficients = periodized_gaussian_fourier_coefficients(
        harmonics,
        period,
        sigma,
    )
    expected = (
        gaussian_fourier_transform(
            2.0 * np.pi * harmonics / period,
            sigma,
        )
        / period
    )
    np.testing.assert_allclose(coefficients, expected, atol=1e-14)


def test_gaussian_derivative_transform_is_i_omega_times_transform() -> None:
    omega = np.linspace(-3.0, 3.0, 101)
    actual = gaussian_derivative_fourier_transform(omega, sigma=1.2)
    expected = 1j * omega * gaussian_fourier_transform(omega, sigma=1.2)
    np.testing.assert_allclose(actual, expected, atol=1e-14)


def test_gaussian_plancherel_energy_identity_numerically() -> None:
    sigma = 0.9
    time = np.linspace(-8.0, 8.0, 200_001)
    omega = np.linspace(-8.0, 8.0, 200_001)
    signal = gaussian_time_signal(time, sigma)
    spectrum = gaussian_fourier_transform(omega, sigma)
    time_energy = float(np.sum(np.abs(signal) ** 2) * (time[1] - time[0]))
    frequency_energy = float(np.sum(np.abs(spectrum) ** 2) * (omega[1] - omega[0]) / (2.0 * np.pi))
    assert time_energy == pytest.approx(frequency_energy, rel=2e-8)


def test_causal_exponential_lti_eigenvalue_matches_closed_form_and_roc() -> None:
    s_values = np.array([0.0 + 0.0j, -0.5 + 2.0j, -0.2 - 1.0j])
    response = causal_exponential_lti_eigenvalue(s_values, decay_rate=1.0)
    np.testing.assert_allclose(response, 1.0 / (1.0 + s_values), atol=1e-14)
    with pytest.raises(ValueError, match="open ROC"):
        causal_exponential_lti_eigenvalue(np.array([-1.0 + 0.0j]))


def test_repository_nautilus_svg_loads_as_closed_2d_polyline() -> None:
    from pathlib import Path

    repo_root = Path(__file__).resolve().parents[1]
    svg_path = (
        repo_root / "assets" / "digital-twin" / "nautilus" / "nautilus_outer_silhouette_v3.svg"
    )
    points = load_svg_polyline(svg_path)
    metrics = closed_contour_metrics(points)
    assert points.shape[0] > 100
    assert metrics["perimeter"] > 1000.0
    assert metrics["signed_area"] != 0.0


def test_arc_length_resampling_returns_requested_sample_count() -> None:
    theta = np.linspace(0.0, 2.0 * np.pi, 200, endpoint=False)
    circle = np.column_stack([2.0 * np.cos(theta), 2.0 * np.sin(theta)])
    resampled = resample_closed_contour_arclength(circle, 512)
    assert resampled.shape == (512, 2)
    np.testing.assert_allclose(
        np.linalg.norm(resampled, axis=1),
        2.0,
        atol=2e-3,
    )


def test_signed_curvature_of_circle_is_nearly_constant() -> None:
    theta = np.linspace(0.0, 2.0 * np.pi, 512, endpoint=False)
    circle = np.column_stack([3.0 * np.cos(theta), 3.0 * np.sin(theta)])
    curvature = signed_contour_curvature(circle)
    assert np.median(curvature) == pytest.approx(1.0 / 3.0, rel=2e-3)


def test_complex_contour_fft_reconstructs_sampled_polyline() -> None:
    theta = np.linspace(0.0, 2.0 * np.pi, 32, endpoint=False)
    points = np.column_stack([2.0 * np.cos(theta) + 0.2 * np.cos(3 * theta), np.sin(theta)])
    coefficients = complex_contour_fourier_coefficients(points)
    reconstructed = complex_fourier_partial_sum(
        coefficients,
        theta / (2.0 * np.pi),
        2.0 * np.pi,
    )
    expected = points[:, 0] + 1j * points[:, 1]
    np.testing.assert_allclose(reconstructed, expected, atol=2e-13)


def test_periodic_gaussian_smoothing_reduces_high_frequency_contour_noise() -> None:
    theta = np.linspace(0.0, 2.0 * np.pi, 512, endpoint=False)
    clean = np.column_stack([np.cos(theta), np.sin(theta)])
    noisy = clean.copy()
    noisy[:, 0] += 0.08 * np.sin(37.0 * theta)
    smoothed = circular_gaussian_smooth(noisy, sigma_samples=2.0)
    clean_error = float(np.sqrt(np.mean(np.sum((noisy - clean) ** 2, axis=1))))
    smooth_error = float(np.sqrt(np.mean(np.sum((smoothed - clean) ** 2, axis=1))))
    assert smooth_error < clean_error


def test_exponential_and_bilinear_maps_preserve_stability_region() -> None:
    stable_s = np.array([-0.5 + 1.0j, -2.0 + 0.0j])
    mapped_exponential = exponential_s_to_z(stable_s, 0.1)
    mapped_bilinear = bilinear_s_to_z(stable_s, 0.1)
    assert np.all(np.abs(mapped_exponential) < 1.0)
    assert np.all(np.abs(mapped_bilinear) < 1.0)
    imaginary_axis = np.array([1j, 2j, -3j])
    assert np.allclose(np.abs(bilinear_s_to_z(imaginary_axis, 0.1)), 1.0)


def test_sampling_replicas_repeat_at_integer_sampling_frequencies() -> None:
    omega = np.array([0.0, 10.0, -10.0])
    spectrum = sampled_spectrum_replicas(
        omega,
        sampling_angular_frequency=10.0,
        replicas=2,
        sigma=0.5,
    )
    assert spectrum[0] == pytest.approx(spectrum[1])
    assert spectrum[0] == pytest.approx(spectrum[2])


def test_overlap_add_matches_direct_linear_convolution() -> None:
    signal = np.array([1.0, -2.0, 0.5, 3.0, 1.5, -0.25, 2.0])
    impulse = np.array([0.25, 0.5, -0.25, 0.1])
    expected = np.convolve(signal, impulse)
    for block_length in (1, 2, 4, 8):
        actual = overlap_add_convolution(signal, impulse, block_length)
        np.testing.assert_allclose(actual, expected, atol=1e-14)


def test_stft_returns_expected_frames_and_first_frame_spectrum() -> None:
    signal = np.arange(16, dtype=float)
    window = np.hanning(8)
    result = short_time_fourier_transform(
        signal,
        window,
        hop_length=4,
        n_fft=16,
    )
    assert result.shape == (3, 9)
    np.testing.assert_allclose(
        result[0],
        np.fft.rfft(signal[:8] * window, n=16),
        atol=1e-14,
    )


def test_stokes_spectral_parameters_use_cross_spectrum_convention() -> None:
    s0, s1, s2, s3 = stokes_spectral_parameters(
        np.array([4.0, 3.0]),
        np.array([2.0, 5.0]),
        np.array([1.0 + 1.5j, -0.5 + 2.0j]),
    )
    np.testing.assert_allclose(s0, [6.0, 8.0])
    np.testing.assert_allclose(s1, [2.0, -2.0])
    np.testing.assert_allclose(s2, [2.0, -1.0])
    np.testing.assert_allclose(s3, [3.0, 4.0])


def test_wind_transfer_function_matches_fractional_order_formula() -> None:
    omega = np.array([0.0, 1.0, 5.0])
    response = wind_transfer_function(omega, 2.0, 0.1)
    expected = 2.0 / (1.0 + 1j * omega * 0.1) ** (5.0 / 6.0)
    np.testing.assert_allclose(response, expected, atol=1e-14)


def test_vehicle_acceleration_psd_uses_cubic_speed_scaling() -> None:
    n = np.array([0.1, 0.2, 0.3])
    road = np.array([1.0, 0.5, 0.2])
    slow = vehicle_acceleration_psd(n, 10.0, road)
    fast = vehicle_acceleration_psd(n, 20.0, road)
    np.testing.assert_allclose(fast / slow, 8.0)


def test_one_bit_dither_quantizer_outputs_only_signed_levels() -> None:
    signal = np.array([-1.0, -0.1, 0.0, 0.1, 1.0])
    dither = np.array([0.0, 0.2, -0.1, -0.2, 0.0])
    actual = one_bit_dither_quantize(signal, dither)
    np.testing.assert_array_equal(actual, np.array([-1, 1, -1, -1, 1], dtype=np.int8))


def test_von_neumann_threshold_matches_source_formula() -> None:
    assert von_neumann_sigma_threshold(2.0) == pytest.approx(0.125)
    assert von_neumann_sigma_threshold(4.0) == pytest.approx(0.1875)


def test_rf_cavity_poles_have_source_normalized_locations() -> None:
    poles = cavity_wake_poles(500.0)
    assert poles.shape == (2,)
    assert poles[0].real == pytest.approx(-poles[1].real)
    assert poles[0].imag == pytest.approx(poles[1].imag)
    assert poles[0].imag == pytest.approx(1.0 / 1000.0)


def test_sinc_window_response_has_unity_dc_and_expected_null() -> None:
    offsets = np.array([0.0, 50.0, 100.0])
    response = rectangular_window_sinc_response(offsets, 0.02)
    np.testing.assert_allclose(response, [1.0, 0.0, 0.0], atol=1e-14)


def test_mimo_sar_vertical_wavenumber_matches_two_root_terms() -> None:
    actual = mimo_sar_vertical_wavenumber(
        np.array([10.0]),
        np.array([6.0]),
        np.array([6.0]),
        np.array([2.0]),
    )
    expected = np.sqrt(100.0 - 36.0) + np.sqrt(100.0 - 36.0 - 4.0)
    assert actual[0] == pytest.approx(expected)


def test_square_wave_n_counts_odd_harmonic_terms() -> None:
    x = np.array([0.137, 0.731])
    n_terms = 5
    odd = 2 * np.arange(1, n_terms + 1) - 1
    expected = (4.0 / np.pi) * np.sum(
        np.sin(np.outer(odd, x)) / odd[:, None],
        axis=0,
    )
    actual = square_wave_fourier(x, n_terms)
    np.testing.assert_allclose(actual, expected, atol=1e-14)
    assert odd[-1] == 9


def test_sinc_interpolator_reproduces_all_input_samples() -> None:
    indices = np.arange(-12, 13, dtype=np.float64)
    values = np.cos(2.0 * np.pi * 0.7 * indices)
    reconstructed = sinc_interpolate(indices, values, indices)
    np.testing.assert_allclose(reconstructed, values, atol=2e-14)


def test_finite_sinc_interpolator_approximates_the_aliased_bandlimited_tone() -> None:
    indices = np.arange(-16, 17, dtype=np.float64)
    values = np.cos(2.0 * np.pi * 0.7 * indices)
    query = np.linspace(-6.0, 6.0, 1001)
    reconstructed = sinc_interpolate(indices, values, query)
    expected_alias = np.cos(2.0 * np.pi * 0.3 * query)
    assert float(np.max(np.abs(reconstructed - expected_alias))) < 0.015


def test_ideal_antialias_filter_rejects_tones_above_nyquist() -> None:
    frequencies = np.array([3000.0, 5000.0, 7000.0])
    response = ideal_antialias_response(frequencies, sampling_hz=10000.0)
    np.testing.assert_array_equal(response, np.array([1.0, 1.0, 0.0]))


def test_sinc_interpolator_rejects_duplicate_sample_indices() -> None:
    with pytest.raises(ValueError, match="unique"):
        sinc_interpolate(
            np.array([0.0, 1.0, 1.0]),
            np.array([1.0, 0.0, -1.0]),
            np.array([0.5]),
        )


def test_ideal_antialias_filter_rejects_invalid_sampling_rate() -> None:
    with pytest.raises(ValueError, match="positive and finite"):
        ideal_antialias_response(np.array([100.0]), sampling_hz=0.0)
