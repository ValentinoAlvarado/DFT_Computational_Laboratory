"""Reproducible numerical core for film scene 03 (S1 synthetic demonstrations).

The module deliberately separates signal processing from Manim.  It uses only
NumPy, which is already a core project dependency.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import log2
from typing import TypeAlias

import numpy as np
from numpy.typing import NDArray

FloatArray: TypeAlias = NDArray[np.float64]
ComplexArray: TypeAlias = NDArray[np.complex128]
Array: TypeAlias = NDArray[np.generic]


@dataclass(frozen=True)
class FFTOperationCounts:
    """Arithmetic-model counts; these are not wall-clock performance claims."""

    n_points: int
    direct_dft_term_products: int
    radix2_butterfly_twiddle_slots: int
    radix2_unity_twiddles: int
    radix2_nonunity_twiddles: int
    radix2_complex_add_sub_outputs: int
    nominal_product_reduction: float


@dataclass(frozen=True)
class Scene03Experiment:
    """Deterministic S1 data and calculated outputs consumed by the Manim scene."""

    circular_x: FloatArray
    circular_h: FloatArray
    circular_length: int
    circular_output: ComplexArray
    linear_output: FloatArray
    insufficient_padding_error: float
    sufficient_padding_length: int
    padded_output: FloatArray
    padded_error: float
    block_demo_signal: FloatArray
    block_demo_filter: FloatArray
    block_demo_ola: FloatArray
    block_demo_ols: FloatArray
    block_demo_ola_partials: tuple[Array, ...]
    block_demo_ols_details: tuple[tuple[Array, Array], ...]
    long_signal: FloatArray
    fir_filter: FloatArray
    long_linear_output: FloatArray
    long_ola_output: FloatArray
    long_ols_output: FloatArray
    long_ola_max_error: float
    long_ols_max_error: float
    fft_input: ComplexArray
    fft_direct: ComplexArray
    fft_radix2: ComplexArray
    fft_relative_error: float
    fft_counts: FFTOperationCounts
    stochastic_signal: FloatArray
    stochastic_spectrum: FloatArray
    stochastic_sample_count: int
    stochastic_seed: int


def _as_1d_nonempty(values: Array, name: str) -> ComplexArray:
    array = np.asarray(values)
    if array.ndim != 1:
        raise ValueError(f"{name} must be a one-dimensional sequence")
    if array.size == 0:
        raise ValueError(f"{name} must not be empty")
    if not np.issubdtype(array.dtype, np.number):
        raise TypeError(f"{name} must contain numeric values")
    return np.asarray(array, dtype=np.complex128)


def _positive_int(value: int, name: str, *, minimum: int = 1) -> int:
    if isinstance(value, bool) or not isinstance(value, (int, np.integer)):
        raise TypeError(f"{name} must be an integer")
    if value < minimum:
        raise ValueError(f"{name} must be >= {minimum}")
    return int(value)


def next_power_of_two(minimum: int) -> int:
    """Return the smallest radix-2 length greater than or equal to ``minimum``."""
    minimum = _positive_int(minimum, "minimum")
    return 1 << (minimum - 1).bit_length()


def circular_convolution(
    x: Array,
    h: Array,
    n_points: int | None = None,
) -> ComplexArray:
    """Compute N-point circular convolution using the DFT product theorem.

    Both operands are zero-extended to N.  They are never silently truncated;
    callers must choose N at least as large as each input support.
    """
    signal = _as_1d_nonempty(x, "x")
    kernel = _as_1d_nonempty(h, "h")
    n = max(signal.size, kernel.size) if n_points is None else _positive_int(
        n_points, "n_points"
    )
    if n < max(signal.size, kernel.size):
        raise ValueError("n_points cannot be shorter than either input sequence")
    result = np.fft.ifft(
        np.fft.fft(signal, n=n) * np.fft.fft(kernel, n=n), n=n
    )
    return np.asarray(result, dtype=np.complex128)


def _fft_convolution_block(x_block: ComplexArray, h: ComplexArray, n_fft: int) -> ComplexArray:
    product = np.fft.fft(x_block, n=n_fft) * np.fft.fft(h, n=n_fft)
    return np.asarray(np.fft.ifft(product, n=n_fft), dtype=np.complex128)


def _real_if_close(values: ComplexArray) -> NDArray[np.generic]:
    return np.real_if_close(values, tol=1000)


def convolve_ola(
    x: Array,
    h: Array,
    block_len: int,
) -> tuple[NDArray[np.generic], list[NDArray[np.generic]]]:
    """Linear convolution by Overlap-Add (OLA).

    ``block_len`` is the number L of new input samples per block.  The FFT size
    is the next power of two at least L + M - 1, so every block convolution is
    alias-free.  The second return value contains each unshifted block output
    before it is accumulated into the global result.
    """
    signal = _as_1d_nonempty(x, "x")
    kernel = _as_1d_nonempty(h, "h")
    block_size = _positive_int(block_len, "block_len")
    kernel_size = int(kernel.size)
    n_fft = next_power_of_two(block_size + kernel_size - 1)
    output = np.zeros(signal.size + kernel_size - 1, dtype=np.complex128)
    partials: list[NDArray[np.generic]] = []

    for start in range(0, signal.size, block_size):
        block = signal[start : start + block_size]
        valid_length = block.size + kernel_size - 1
        block_output = _fft_convolution_block(block, kernel, n_fft)[:valid_length]
        stop = start + valid_length
        output[start:stop] += block_output
        partials.append(_real_if_close(block_output))

    return _real_if_close(output), partials


def convolve_ols(
    x: Array,
    h: Array,
    block_len: int,
) -> tuple[NDArray[np.generic], list[tuple[NDArray[np.generic], NDArray[np.generic]]]]:
    """Linear convolution by Overlap-Save (OLS).

    ``block_len`` is L, the number of new input samples and valid outputs per
    full block.  Each FFT block has M-1 historical samples followed by L new
    samples.  The first M-1 circularly contaminated outputs are discarded.
    The input is extended by M-1 zeros so the complete FIR tail is returned.
    """
    signal = _as_1d_nonempty(x, "x")
    kernel = _as_1d_nonempty(h, "h")
    block_size = _positive_int(block_len, "block_len")
    kernel_size = int(kernel.size)
    overlap = kernel_size - 1
    n_fft = next_power_of_two(block_size + overlap)
    output_length = signal.size + overlap
    extended = np.concatenate(
        (signal, np.zeros(overlap, dtype=np.complex128))
    )
    history = np.zeros(overlap, dtype=np.complex128)
    output = np.zeros(output_length, dtype=np.complex128)
    details: list[tuple[NDArray[np.generic], NDArray[np.generic]]] = []

    for start in range(0, output_length, block_size):
        count = min(block_size, output_length - start)
        new_samples = extended[start : start + count]
        padded_new = np.zeros(block_size, dtype=np.complex128)
        padded_new[:count] = new_samples
        input_block = np.concatenate((history, padded_new))
        circular_result = _fft_convolution_block(input_block, kernel, n_fft)
        discarded = circular_result[:overlap]
        valid = circular_result[overlap : overlap + count]
        output[start : start + count] = valid
        details.append((_real_if_close(discarded), _real_if_close(valid)))
        if overlap:
            history = input_block[-overlap:].copy()

    return _real_if_close(output), details


def fft_dit_radix2(x: Array) -> ComplexArray:
    """Iterative decimation-in-time radix-2 FFT, returning natural-order bins.

    Input samples are first permuted into bit-reversed order.  Each stage then
    applies the Cooley–Tukey butterfly with the twiddle factor on the odd leg.
    This is an algorithm for the DFT, not a different transform.
    """
    signal = _as_1d_nonempty(x, "x")
    n_points = int(signal.size)
    if n_points & (n_points - 1):
        raise ValueError("radix-2 FFT requires a power-of-two input length")

    bits = n_points.bit_length() - 1
    indices = np.arange(n_points, dtype=np.uint64)
    reversed_indices = np.zeros(n_points, dtype=np.uint64)
    for bit in range(bits):
        reversed_indices |= ((indices >> bit) & 1) << (bits - bit - 1)
    values = signal[reversed_indices.astype(np.intp)].copy()

    stage_size = 2
    while stage_size <= n_points:
        half = stage_size // 2
        twiddles = np.exp(-2j * np.pi * np.arange(half) / stage_size)
        for start in range(0, n_points, stage_size):
            even = values[start : start + half].copy()
            odd = values[start + half : start + stage_size].copy() * twiddles
            values[start : start + half] = even + odd
            values[start + half : start + stage_size] = even - odd
        stage_size *= 2

    return np.asarray(values, dtype=np.complex128)


def dft_vandermonde(x: Array) -> ComplexArray:
    """Independent dense DFT reference, written as a Vandermonde matrix."""
    signal = _as_1d_nonempty(x, "x")
    n_points = int(signal.size)
    k = np.arange(n_points, dtype=np.float64)[:, None]
    n = np.arange(n_points, dtype=np.float64)[None, :]
    matrix = np.exp(-2j * np.pi * k * n / n_points)
    return np.asarray(matrix @ signal, dtype=np.complex128)


def radix2_operation_counts(n_points: int) -> FFTOperationCounts:
    """Return transparent textbook counts for a radix-2 transform.

    The direct count is the N×N dense DFT term-product count.  The FFT count
    includes one twiddle slot per butterfly; unity twiddles are broken out so
    that the viewer does not mistake all slots for non-trivial multiplies.
    These counts compare arithmetic models, not elapsed runtime.
    """
    n = _positive_int(n_points, "n_points")
    if n & (n - 1):
        raise ValueError("n_points must be a power of two")
    stages = int(log2(n))
    twiddle_slots = (n // 2) * stages
    unity_twiddles = n - 1 if n > 1 else 0
    nonunity = twiddle_slots - unity_twiddles
    additions = n * stages
    direct = n * n
    return FFTOperationCounts(
        n_points=n,
        direct_dft_term_products=direct,
        radix2_butterfly_twiddle_slots=twiddle_slots,
        radix2_unity_twiddles=unity_twiddles,
        radix2_nonunity_twiddles=nonunity,
        radix2_complex_add_sub_outputs=additions,
        nominal_product_reduction=(direct / twiddle_slots) if twiddle_slots else 1.0,
    )


def _lowpass_fir(num_taps: int, cutoff_cycles_per_sample: float) -> FloatArray:
    num_taps = _positive_int(num_taps, "num_taps", minimum=2)
    if not 0.0 < cutoff_cycles_per_sample < 0.5:
        raise ValueError("cutoff_cycles_per_sample must lie in (0, 0.5)")
    positions = np.arange(num_taps, dtype=np.float64)
    center = (num_taps - 1) / 2.0
    ideal = 2.0 * cutoff_cycles_per_sample * np.sinc(
        2.0 * cutoff_cycles_per_sample * (positions - center)
    )
    windowed = ideal * np.hamming(num_taps)
    return np.asarray(windowed / np.sum(windowed), dtype=np.float64)


def run_scene03_experiment(seed: int = 2026) -> Scene03Experiment:
    """Run all deterministic synthetic (S1) calculations used by scene 03.

    Parameters not numerically recoverable from the Word extraction are made
    explicit here and documented in the storyboard; they are not attributed to
    an external experiment.  The 20-sample / L=5 / M=4 micro-example follows
    the blocking geometry specified for E3.3.
    """
    seed = _positive_int(seed, "seed", minimum=0)

    # E3.1: N=8 modular wrap.  The linear support has ten samples, so its last
    # two samples wrap into circular bins 0 and 1.
    circular_x = np.array([1.0, 0.6, 0.0, 0.0, 0.0, 0.5, 0.8], dtype=np.float64)
    circular_h = np.array([1.0, -0.5, 0.25, 0.4], dtype=np.float64)
    circular_length = 8
    linear_output = np.asarray(np.convolve(circular_x, circular_h), dtype=np.float64)
    circular_output = circular_convolution(circular_x, circular_h, circular_length)
    folded = np.zeros(circular_length, dtype=np.float64)
    for index, value in enumerate(linear_output):
        folded[index % circular_length] += value
    if not np.allclose(circular_output, folded, rtol=0.0, atol=1e-13):
        raise ArithmeticError("circular convolution does not match modular folding")
    insufficient_error = float(
        np.max(np.abs(circular_output - linear_output[:circular_length]))
    )
    padded_length = next_power_of_two(circular_x.size + circular_h.size - 1)
    padded_output = circular_convolution(circular_x, circular_h, padded_length)[
        : linear_output.size
    ]
    padded_error = float(np.max(np.abs(padded_output - linear_output)))

    # E3.3: visual block case follows L=5 new samples and M-1=3 overlap.
    n_demo = np.arange(20, dtype=np.float64)
    block_demo_signal = (
        0.75 * np.sin(2.0 * np.pi * 0.07 * n_demo)
        + 0.32 * np.sin(2.0 * np.pi * 0.21 * n_demo + 0.4)
        + 0.50 * np.exp(-0.5 * ((n_demo - 10.0) / 2.0) ** 2)
    )
    block_demo_filter = _lowpass_fir(4, 0.16)
    block_demo_ola, block_demo_ola_partials = convolve_ola(
        block_demo_signal, block_demo_filter, block_len=5
    )
    block_demo_ols, block_demo_ols_details = convolve_ols(
        block_demo_signal, block_demo_filter, block_len=5
    )

    # Long deterministic S1 case for reproducible quantitative validation.
    n_long = np.arange(256, dtype=np.float64)
    long_signal = (
        0.70 * np.sin(2.0 * np.pi * 0.071 * n_long)
        + 0.35 * np.sin(2.0 * np.pi * 0.213 * n_long + 0.37)
        + 0.45 * np.exp(-0.5 * ((n_long - 96.0) / 11.0) ** 2)
    )
    fir_filter = _lowpass_fir(17, 0.16)
    long_linear = np.asarray(np.convolve(long_signal, fir_filter), dtype=np.float64)
    long_ola, _ = convolve_ola(long_signal, fir_filter, block_len=64)
    long_ols, _ = convolve_ols(long_signal, fir_filter, block_len=64)
    long_ola_real = np.asarray(np.real(long_ola), dtype=np.float64)
    long_ols_real = np.asarray(np.real(long_ols), dtype=np.float64)
    long_ola_error = float(np.max(np.abs(long_ola_real - long_linear)))
    long_ols_error = float(np.max(np.abs(long_ols_real - long_linear)))

    # E3.4: independent DFT reference and radix-2 implementation.
    fft_input = np.array(
        [0.2 + 0.1j, 1.0 - 0.2j, -0.4 + 0.3j, 0.8, 0.1 - 0.5j, -0.2j, 0.7, -0.3],
        dtype=np.complex128,
    )
    fft_direct = dft_vandermonde(fft_input)
    fft_radix2 = fft_dit_radix2(fft_input)
    denominator = max(float(np.linalg.norm(fft_direct)), np.finfo(float).tiny)
    fft_relative_error = float(np.linalg.norm(fft_radix2 - fft_direct) / denominator)
    fft_counts = radix2_operation_counts(2**20)

    # E3.6: a seed-controlled white-noise realization is lengthened 4× from 64
    # to 256 samples.  Its raw FFT magnitude is intentionally jagged (S1).
    rng = np.random.default_rng(seed)
    stochastic_signal = np.asarray(rng.normal(0.0, 1.0, size=256), dtype=np.float64)
    stochastic_spectrum = np.asarray(
        np.abs(np.fft.rfft(stochastic_signal)), dtype=np.float64
    )

    return Scene03Experiment(
        circular_x=circular_x,
        circular_h=circular_h,
        circular_length=circular_length,
        circular_output=circular_output,
        linear_output=linear_output,
        insufficient_padding_error=insufficient_error,
        sufficient_padding_length=padded_length,
        padded_output=np.asarray(np.real(padded_output), dtype=np.float64),
        padded_error=padded_error,
        block_demo_signal=np.asarray(block_demo_signal, dtype=np.float64),
        block_demo_filter=block_demo_filter,
        block_demo_ola=np.asarray(np.real(block_demo_ola), dtype=np.float64),
        block_demo_ols=np.asarray(np.real(block_demo_ols), dtype=np.float64),
        block_demo_ola_partials=tuple(block_demo_ola_partials),
        block_demo_ols_details=tuple(block_demo_ols_details),
        long_signal=np.asarray(long_signal, dtype=np.float64),
        fir_filter=fir_filter,
        long_linear_output=long_linear,
        long_ola_output=long_ola_real,
        long_ols_output=long_ols_real,
        long_ola_max_error=long_ola_error,
        long_ols_max_error=long_ols_error,
        fft_input=fft_input,
        fft_direct=fft_direct,
        fft_radix2=fft_radix2,
        fft_relative_error=fft_relative_error,
        fft_counts=fft_counts,
        stochastic_signal=stochastic_signal,
        stochastic_spectrum=stochastic_spectrum,
        stochastic_sample_count=int(stochastic_signal.size),
        stochastic_seed=seed,
    )
