"""Independent mathematical checks for film scene 03."""

from __future__ import annotations

import numpy as np
import pytest

from dft_studio.experiments.scene_03_circular_conv_ola_ols_fft import (
    circular_convolution,
    convolve_ola,
    convolve_ols,
    dft_vandermonde,
    fft_dit_radix2,
    next_power_of_two,
    radix2_operation_counts,
    run_scene03_experiment,
)


def test_circular_convolution_wraps_the_linear_tail() -> None:
    x = np.array([1.0, 0.6, 0.0, 0.0, 0.0, 0.5, 0.8])
    h = np.array([1.0, -0.5, 0.25, 0.4])
    linear = np.convolve(x, h)
    circular = circular_convolution(x, h, n_points=8)
    folded = np.zeros(8, dtype=np.float64)
    for index, value in enumerate(linear):
        folded[index % 8] += value

    assert linear.size == 10
    assert np.allclose(circular, folded, rtol=0.0, atol=1e-13)
    assert np.max(np.abs(circular - linear[:8])) > 1e-2


def test_zero_padding_threshold_recovers_linear_convolution() -> None:
    x = np.array([1.0, 0.6, 0.0, 0.0, 0.0, 0.5, 0.8])
    h = np.array([1.0, -0.5, 0.25, 0.4])
    linear = np.convolve(x, h)
    threshold = x.size + h.size - 1

    assert threshold == 10
    assert np.allclose(
        circular_convolution(x, h, n_points=threshold),
        linear,
        rtol=0.0,
        atol=1e-13,
    )
    assert np.allclose(
        circular_convolution(x, h, n_points=next_power_of_two(threshold))[: linear.size],
        linear,
        rtol=0.0,
        atol=1e-13,
    )
    assert np.max(
        np.abs(circular_convolution(x, h, n_points=8) - linear[:8])
    ) > 1e-2


def test_circular_convolution_refuses_silent_truncation() -> None:
    with pytest.raises(ValueError, match="cannot be shorter"):
        circular_convolution(np.ones(9), np.ones(3), n_points=8)


@pytest.mark.parametrize("block_len", [1, 7, 32, 64, 129])
def test_ola_matches_numpy_full_convolution(block_len: int) -> None:
    rng = np.random.default_rng(2026 + block_len)
    x = rng.normal(size=257)
    h = rng.normal(size=31)
    expected = np.convolve(x, h, mode="full")

    actual, partials = convolve_ola(x, h, block_len)

    assert actual.shape == expected.shape
    assert partials
    assert np.max(np.abs(actual - expected)) < 1e-13


@pytest.mark.parametrize("block_len", [1, 5, 32, 64, 129])
def test_ols_matches_numpy_full_convolution(block_len: int) -> None:
    rng = np.random.default_rng(111 + block_len)
    x = rng.normal(size=253)
    h = rng.normal(size=17)
    expected = np.convolve(x, h, mode="full")

    actual, details = convolve_ols(x, h, block_len)

    assert actual.shape == expected.shape
    assert details
    assert np.max(np.abs(actual - expected)) < 1e-13
    assert all(discarded.size == h.size - 1 for discarded, _ in details)


def test_ols_flushes_the_complete_fir_tail() -> None:
    x = np.arange(1.0, 21.0)
    h = np.array([0.25, 0.5, 0.25, 0.0])
    actual, details = convolve_ols(x, h, block_len=5)
    expected = np.convolve(x, h, mode="full")

    assert len(details) == 5  # 4 data blocks plus one tail-flush block
    assert details[-1][1].size == 3  # final M-1 output samples
    assert np.allclose(actual, expected, rtol=0.0, atol=1e-13)


def test_ola_and_ols_match_for_real_and_complex_data() -> None:
    rng = np.random.default_rng(81)
    x = rng.normal(size=37) + 1j * rng.normal(size=37)
    h = rng.normal(size=9) + 1j * rng.normal(size=9)
    expected = np.convolve(x, h, mode="full")
    ola, _ = convolve_ola(x, h, block_len=8)
    ols, _ = convolve_ols(x, h, block_len=8)

    assert np.max(np.abs(ola - expected)) < 1e-13
    assert np.max(np.abs(ols - expected)) < 1e-13


@pytest.mark.parametrize("bad_block", [0, -1, 2.5, True])
def test_block_convolution_rejects_invalid_block_length(bad_block: int) -> None:
    with pytest.raises((TypeError, ValueError)):
        convolve_ola(np.ones(8), np.ones(3), bad_block)
    with pytest.raises((TypeError, ValueError)):
        convolve_ols(np.ones(8), np.ones(3), bad_block)


@pytest.mark.parametrize("n_points", [1, 2, 4, 8, 16, 32, 64])
def test_fft_dit_matches_vandermonde_and_numpy(n_points: int) -> None:
    rng = np.random.default_rng(700 + n_points)
    x = rng.normal(size=n_points) + 1j * rng.normal(size=n_points)
    expected_matrix = dft_vandermonde(x)

    actual = fft_dit_radix2(x)

    assert np.allclose(actual, expected_matrix, rtol=2e-13, atol=2e-13)
    assert np.allclose(actual, np.fft.fft(x), rtol=2e-13, atol=2e-13)


def test_fft_dit_rejects_non_power_of_two() -> None:
    with pytest.raises(ValueError, match="power-of-two"):
        fft_dit_radix2(np.ones(12))


def test_operation_counts_at_two_to_the_twentieth() -> None:
    counts = radix2_operation_counts(2**20)

    assert counts.direct_dft_term_products == 1_099_511_627_776
    assert counts.radix2_butterfly_twiddle_slots == 10_485_760
    assert counts.radix2_unity_twiddles == 1_048_575
    assert counts.radix2_nonunity_twiddles == 9_437_185
    assert counts.radix2_complex_add_sub_outputs == 20_971_520
    assert counts.nominal_product_reduction == pytest.approx(104_857.6)


def test_operation_counts_reject_non_radix2_lengths() -> None:
    with pytest.raises(ValueError, match="power of two"):
        radix2_operation_counts(12)


def test_scene03_experiment_is_reproducible_and_numerically_consistent() -> None:
    first = run_scene03_experiment(seed=42)
    second = run_scene03_experiment(seed=42)

    assert first.circular_output.shape == (8,)
    assert first.sufficient_padding_length == 16
    assert first.insufficient_padding_error > 1e-2
    assert first.padded_error < 1e-13
    assert first.long_ola_max_error < 1e-13
    assert first.long_ols_max_error < 1e-13
    assert first.fft_relative_error < 1e-13
    assert first.block_demo_signal.size == 20
    assert np.allclose(first.block_demo_ola, first.block_demo_ols, atol=1e-13)
    assert first.stochastic_sample_count == 256
    assert np.array_equal(first.stochastic_signal, second.stochastic_signal)
    assert np.array_equal(first.stochastic_spectrum, second.stochastic_spectrum)
