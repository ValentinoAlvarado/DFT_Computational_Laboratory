"""Numerical reference models for DFT-STUDIO V4.2 Act I, Scenes 1 and 2."""
from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

FloatArray = NDArray[np.float64]


def _positive_integer(value: int, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{name} must be a positive integer.")
    return value


def heat_step_coefficients(modes: int = 81) -> FloatArray:
    """Sine coefficients of a unit hot segment on [1/4, 3/4] in [0, 1]."""
    count = _positive_integer(modes, "modes")
    n = np.arange(1, count + 1, dtype=float)
    return 2.0 / (n * np.pi) * (np.cos(n * np.pi / 4) - np.cos(3 * n * np.pi / 4))


def heat_solution(x: ArrayLike, dimensionless_time: float, modes: int = 81) -> FloatArray:
    """Truncated Dirichlet heat solution; tau = alpha*t/L**2 for L=1."""
    if not np.isfinite(dimensionless_time) or dimensionless_time < 0:
        raise ValueError("dimensionless_time must be finite and non-negative.")
    count = _positive_integer(modes, "modes")
    values = np.asarray(x, dtype=float)
    if not np.all(np.isfinite(values)) or np.any((values < 0) | (values > 1)):
        raise ValueError("x must contain finite values in [0, 1].")
    n = np.arange(1, count + 1, dtype=float)
    basis = np.sin(np.pi * np.multiply.outer(values.reshape(-1), n))
    decay = np.exp(-(np.pi**2) * n**2 * dimensionless_time)
    return (basis @ (heat_step_coefficients(count) * decay)).reshape(values.shape)


def heat_modal_amplitudes(dimensionless_time: float, modes: int = 7) -> FloatArray:
    """Return b_n exp(-n^2*pi^2*tau) for the first spatial modes."""
    if not np.isfinite(dimensionless_time) or dimensionless_time < 0:
        raise ValueError("dimensionless_time must be finite and non-negative.")
    count = _positive_integer(modes, "modes")
    n = np.arange(1, count + 1, dtype=float)
    return heat_step_coefficients(count) * np.exp(-(np.pi**2) * n**2 * dimensionless_time)


def conjugate_harmonic_pair(
    coefficient: complex, harmonic: int, time: float, fundamental_angular_frequency: float = 1.0
) -> tuple[complex, complex, complex]:
    """Return the +k phasor, its conjugate -k partner and their real sum."""
    _positive_integer(harmonic, "harmonic")
    if not np.isfinite(time) or not np.isfinite(fundamental_angular_frequency):
        raise ValueError("time and fundamental_angular_frequency must be finite.")
    positive = complex(coefficient) * np.exp(1j * harmonic * fundamental_angular_frequency * time)
    negative = np.conjugate(complex(coefficient)) * np.exp(
        -1j * harmonic * fundamental_angular_frequency * time
    )
    return positive, negative, positive + negative


def square_wave_partial_sum(x: ArrayLike, highest_harmonic: int = 125) -> FloatArray:
    """Odd-harmonic Fourier partial sum of sign(sin(x)), with period 2*pi."""
    limit = _positive_integer(highest_harmonic, "highest_harmonic")
    values = np.asarray(x, dtype=float)
    if not np.all(np.isfinite(values)):
        raise ValueError("x must contain only finite values.")
    odd = np.arange(1, limit + 1, 2, dtype=float)
    result = np.sin(np.multiply.outer(values.reshape(-1), odd)) @ (1.0 / odd)
    return (4.0 / np.pi * result).reshape(values.shape)


def square_wave_l2_error_mean(highest_harmonic: int) -> float:
    """Return (1/(2*pi))*integral |f-S_N|^2 for the unit square wave."""
    limit = _positive_integer(highest_harmonic, "highest_harmonic")
    odd = np.arange(1, limit + 1, 2, dtype=float)
    return float(max(0.0, 1.0 - 8.0 / np.pi**2 * np.sum(1.0 / odd**2)))


def square_wave_gibbs_peak(highest_harmonic: int, samples: int = 50_000) -> tuple[float, float]:
    """Numerically locate the first positive Gibbs crest in (0, pi/2)."""
    limit = _positive_integer(highest_harmonic, "highest_harmonic")
    count = _positive_integer(samples, "samples")
    x_values = np.linspace(1e-7, np.pi / 2, count, dtype=float)
    values = square_wave_partial_sum(x_values, limit)
    index = int(np.argmax(values))
    return float(x_values[index]), float(values[index])


def square_wave_linf_error_lower_bound() -> float:
    """For the jump +/-1, the essential-supremum error is at least |Delta|/2=1."""
    return 1.0



def causal_exponential_norms(decay_rate: float) -> tuple[float, float]:
    """Return exact L1 norm and squared L2 norm of exp(-a*t) u(t), a > 0."""
    if not np.isfinite(decay_rate) or decay_rate <= 0:
        raise ValueError("decay_rate must be finite and strictly positive.")
    return 1.0 / decay_rate, 1.0 / (2.0 * decay_rate)


def causal_exponential_inner_product(rate_x: float, rate_y: float) -> float:
    """Real L2 inner product of exp(-rate_x*t)u(t) and exp(-rate_y*t)u(t)."""
    if (
        not np.isfinite(rate_x)
        or not np.isfinite(rate_y)
        or rate_x <= 0
        or rate_y <= 0
    ):
        raise ValueError("Both exponential decay rates must be finite and positive.")
    return 1.0 / (rate_x + rate_y)


def sinc_squared_integral() -> float:
    """Return integral_R (sin(t)/t)^2 dt = pi for the unnormalized sinc."""
    return float(np.pi)


def fourier_phasor_chain_points(
    coefficients: dict[int, complex],
    time: float,
    fundamental_angular_frequency: float = 1.0,
) -> NDArray[np.complex128]:
    """Return origin and cumulative endpoints of c_k*exp(i*k*omega0*t) phasors."""
    if not coefficients:
        raise ValueError("coefficients must contain at least one Fourier mode.")
    if not np.isfinite(time) or not np.isfinite(fundamental_angular_frequency):
        raise ValueError("time and fundamental angular frequency must be finite.")
    if fundamental_angular_frequency <= 0:
        raise ValueError("fundamental_angular_frequency must be positive.")
    if any(isinstance(k, bool) or not isinstance(k, int) for k in coefficients):
        raise TypeError("Fourier mode indices must be integers.")
    if any(not np.isfinite(complex(value).real) or not np.isfinite(complex(value).imag)
           for value in coefficients.values()):
        raise ValueError("Fourier coefficients must be finite complex values.")
    points = np.zeros(len(coefficients) + 1, dtype=np.complex128)
    for index, harmonic in enumerate(sorted(coefficients)):
        phasor = complex(coefficients[harmonic]) * np.exp(
            1j * harmonic * fundamental_angular_frequency * time
        )
        points[index + 1] = points[index] + phasor
    return points


def sampling_period(sampling_frequency: float) -> float:
    """Return Ts=1/fs for a finite positive sampling frequency in hertz."""
    if not np.isfinite(sampling_frequency) or sampling_frequency <= 0:
        raise ValueError("sampling_frequency must be finite and positive.")
    return 1.0 / sampling_frequency


def alias_frequency(frequency: float, sampling_frequency: float) -> float:
    """Fold a real tone frequency into the Nyquist interval [0, fs/2]."""
    if not np.isfinite(frequency) or not np.isfinite(sampling_frequency):
        raise ValueError("Frequencies must be finite.")
    if sampling_frequency <= 0:
        raise ValueError("sampling_frequency must be positive.")
    folded = abs(
        (frequency + sampling_frequency / 2.0) % sampling_frequency
        - sampling_frequency / 2.0
    )
    return float(folded)


def sampled_cosine(
    sample_indices: ArrayLike,
    frequency: float,
    sampling_frequency: float,
    amplitude: float = 1.0,
    phase: float = 0.0,
) -> FloatArray:
    """Evaluate a cosine at integer sample indices n for a chosen fs."""
    indices = np.asarray(sample_indices, dtype=float)
    if not np.all(np.isfinite(indices)):
        raise ValueError("sample_indices must be finite.")
    if not np.isfinite(frequency) or not np.isfinite(amplitude) or not np.isfinite(phase):
        raise ValueError("frequency, amplitude and phase must be finite.")
    period = sampling_period(sampling_frequency)
    times = indices * period
    return np.asarray(amplitude * np.cos(2.0 * np.pi * frequency * times + phase), dtype=float)


def sinc_reconstruction(
    times: ArrayLike,
    sample_values: ArrayLike,
    sample_indices: ArrayLike,
    sampling_frequency: float,
) -> FloatArray:
    """Finite Whittaker-Shannon interpolation using sinc(u)=sin(pi*u)/(pi*u)."""
    target_times = np.asarray(times, dtype=float)
    values = np.asarray(sample_values, dtype=float)
    indices = np.asarray(sample_indices, dtype=float)
    if values.ndim != 1 or indices.ndim != 1 or values.size != indices.size:
        raise ValueError("sample_values and sample_indices must be equally sized 1D arrays.")
    finite_inputs = (
        np.all(np.isfinite(target_times))
        and np.all(np.isfinite(values))
        and np.all(np.isfinite(indices))
    )
    if not finite_inputs:
        raise ValueError("Times and sample arrays must be finite.")
    period = sampling_period(sampling_frequency)
    normalized_times = target_times.reshape(-1) / period
    kernel_arguments = np.multiply.outer(normalized_times, np.ones_like(indices)) - indices
    kernel = np.sinc(kernel_arguments)
    return np.asarray(kernel @ values, dtype=float).reshape(target_times.shape)


def spectral_replica_frequencies(
    baseband_frequencies: ArrayLike,
    sampling_frequency: float,
    replica_indices: ArrayLike,
) -> FloatArray:
    """Return f+k*fs for each supplied baseband frequency and integer replica."""
    frequencies = np.asarray(baseband_frequencies, dtype=float)
    replicas = np.asarray(replica_indices, dtype=int)
    if frequencies.ndim != 1 or replicas.ndim != 1:
        raise ValueError("Frequency and replica inputs must be 1D arrays.")
    if not np.all(np.isfinite(frequencies)):
        raise ValueError("baseband_frequencies must be finite.")
    fs = float(sampling_frequency)
    if not np.isfinite(fs) or fs <= 0:
        raise ValueError("sampling_frequency must be finite and positive.")
    return (replicas.reshape(-1, 1) * fs + frequencies.reshape(1, -1)).astype(float)



def dft_matrix(size: int, unitary: bool = False) -> NDArray[np.complex128]:
    """Return the N-point Fourier matrix, optionally divided by sqrt(N)."""
    count = _positive_integer(size, "size")
    indices = np.arange(count, dtype=float)
    matrix = np.exp(-2j * np.pi * np.outer(indices, indices) / count)
    if unitary:
        matrix = matrix / np.sqrt(count)
    return np.asarray(matrix, dtype=np.complex128)


def dft_transform(samples: ArrayLike, unitary: bool = False) -> NDArray[np.complex128]:
    """Evaluate the finite DFT by matrix multiplication."""
    values = np.asarray(samples, dtype=np.complex128)
    if values.ndim != 1 or values.size < 1:
        raise ValueError("samples must be a non-empty one-dimensional array.")
    if not np.all(np.isfinite(values.real)) or not np.all(np.isfinite(values.imag)):
        raise ValueError("samples must contain only finite complex values.")
    return dft_matrix(int(values.size), unitary=unitary) @ values


def radix2_fft(samples: ArrayLike) -> NDArray[np.complex128]:
    """Iterative radix-2 decimation-in-time FFT with bit-reversed input ordering."""
    values = np.asarray(samples, dtype=np.complex128)
    if values.ndim != 1 or values.size < 1:
        raise ValueError("samples must be a non-empty one-dimensional array.")
    if not np.all(np.isfinite(values.real)) or not np.all(np.isfinite(values.imag)):
        raise ValueError("samples must contain only finite complex values.")
    count = int(values.size)
    if count & (count - 1):
        raise ValueError("radix2_fft requires a power-of-two sample count.")

    bits = count.bit_length() - 1
    indices = np.arange(count, dtype=np.int64)
    reversed_indices = np.zeros(count, dtype=np.int64)
    for bit in range(bits):
        reversed_indices = (reversed_indices << 1) | ((indices >> bit) & 1)

    result = values[reversed_indices].copy()
    block_size = 2
    while block_size <= count:
        half = block_size // 2
        twiddles = np.exp(-2j * np.pi * np.arange(half) / block_size)
        for start in range(0, count, block_size):
            even = result[start : start + half].copy()
            odd = result[start + half : start + block_size].copy() * twiddles
            result[start : start + half] = even + odd
            result[start + half : start + block_size] = even - odd
        block_size *= 2
    return result


def dft_operation_counts(size: int) -> tuple[int, int]:
    """Return direct N² products and radix-2 nontrivial FFT products."""
    count = _positive_integer(size, "size")
    if count & (count - 1):
        raise ValueError("FFT operation estimate requires a power-of-two size.")
    direct = count**2
    fft = (count // 2) * int(np.log2(count)) if count > 1 else 0
    return direct, fft


def dirichlet_kernel(offsets: ArrayLike, sample_count: int) -> NDArray[np.complex128]:
    """Evaluate the finite geometric sum sum_{n=0}^{N-1} exp(-i*n*offset)."""
    count = _positive_integer(sample_count, "sample_count")
    delta = np.asarray(offsets, dtype=float)
    if not np.all(np.isfinite(delta)):
        raise ValueError("offsets must contain only finite values.")
    indices = np.arange(count, dtype=float)
    values = np.exp(-1j * np.multiply.outer(delta.reshape(-1), indices)).sum(axis=1)
    return np.asarray(values, dtype=np.complex128).reshape(delta.shape)


def window_coefficients(kind: str, sample_count: int) -> FloatArray:
    """Return common finite windows using symmetric NumPy window conventions."""
    count = _positive_integer(sample_count, "sample_count")
    if count < 2:
        raise ValueError("sample_count must be at least 2.")
    normalized = kind.strip().lower()
    if normalized in {"rect", "rectangular"}:
        return np.ones(count, dtype=float)
    if normalized == "hann":
        return np.hanning(count).astype(float)
    if normalized == "hamming":
        return np.hamming(count).astype(float)
    if normalized == "blackman":
        return np.blackman(count).astype(float)
    raise ValueError("kind must be rectangular, hann, hamming or blackman.")


def window_spectrum_db(
    kind: str,
    sample_count: int = 256,
    fft_size: int = 8192,
    floor_db: float = -100.0,
) -> tuple[FloatArray, FloatArray]:
    """Return normalized frequency bins and window magnitude in decibels."""
    count = _positive_integer(sample_count, "sample_count")
    nfft = _positive_integer(fft_size, "fft_size")
    if nfft < count:
        raise ValueError("fft_size must be greater than or equal to sample_count.")
    if not np.isfinite(floor_db) or floor_db >= 0:
        raise ValueError("floor_db must be finite and negative.")
    window = window_coefficients(kind, count)
    spectrum = np.fft.fftshift(np.fft.fft(window, n=nfft))
    magnitude = np.abs(spectrum)
    peak = float(magnitude.max())
    normalized = np.maximum(magnitude / peak, 10.0 ** (floor_db / 20.0))
    levels_db = 20.0 * np.log10(normalized)
    frequencies = np.fft.fftshift(np.fft.fftfreq(nfft))
    return frequencies.astype(float), levels_db.astype(float)


def rayleigh_resolution(sampling_frequency: float, sample_count: int) -> float:
    """Return the rectangular-window Rayleigh bin spacing fs/N in hertz."""
    count = _positive_integer(sample_count, "sample_count")
    if not np.isfinite(sampling_frequency) or sampling_frequency <= 0:
        raise ValueError("sampling_frequency must be finite and positive.")
    return float(sampling_frequency / count)



def periodic_fourier_signal(
    coefficients: dict[int, complex],
    times: ArrayLike,
    fundamental_angular_frequency: float,
) -> NDArray[np.complex128]:
    """Evaluate a finite complex Fourier series at the supplied time samples."""
    if not coefficients:
        raise ValueError("coefficients must contain at least one Fourier mode.")
    if not np.isfinite(fundamental_angular_frequency) or fundamental_angular_frequency <= 0:
        raise ValueError("fundamental_angular_frequency must be finite and positive.")
    t = np.asarray(times, dtype=float)
    if not np.all(np.isfinite(t)):
        raise ValueError("times must contain only finite values.")
    result = np.zeros(t.shape, dtype=np.complex128)
    for harmonic, coefficient in coefficients.items():
        if isinstance(harmonic, bool) or not isinstance(harmonic, int):
            raise TypeError("Fourier mode indices must be integers.")
        value = complex(coefficient)
        if not np.isfinite(value.real) or not np.isfinite(value.imag):
            raise ValueError("Fourier coefficients must be finite.")
        result += value * np.exp(1j * harmonic * fundamental_angular_frequency * t)
    return result


def fourier_parseval_period_energy(
    coefficients: dict[int, complex],
    period: float,
) -> float:
    """Return E_T0 = T0 * sum_k |c_k|^2 for a finite periodic Fourier series."""
    if not np.isfinite(period) or period <= 0:
        raise ValueError("period must be finite and positive.")
    if not coefficients:
        raise ValueError("coefficients must contain at least one Fourier mode.")
    spectral_power = 0.0
    for harmonic, coefficient in coefficients.items():
        if isinstance(harmonic, bool) or not isinstance(harmonic, int):
            raise TypeError("Fourier mode indices must be integers.")
        value = complex(coefficient)
        if not np.isfinite(value.real) or not np.isfinite(value.imag):
            raise ValueError("Fourier coefficients must be finite.")
        spectral_power += abs(value) ** 2
    return float(period * spectral_power)


def resistor_period_energy_and_mean_power(
    coefficients: dict[int, complex],
    period: float,
    resistance: float,
) -> tuple[float, float]:
    """Return (E_R[J], P_R[W]) for voltage Fourier coefficients across R."""
    if not np.isfinite(resistance) or resistance <= 0:
        raise ValueError("resistance must be finite and positive.")
    energy = fourier_parseval_period_energy(coefficients, period) / resistance
    power = energy / period
    return float(energy), float(power)


def complex_harmonic_pair(
    times: ArrayLike,
    c_positive: complex,
    c_negative: complex,
    harmonic: int = 1,
    fundamental_angular_frequency: float = 1.0,
) -> NDArray[np.complex128]:
    """Evaluate c_{+k}e^{ikω0t}+c_{-k}e^{-ikω0t} in the complex plane."""
    if isinstance(harmonic, bool) or not isinstance(harmonic, int) or harmonic < 1:
        raise ValueError("harmonic must be a positive integer.")
    if not np.isfinite(fundamental_angular_frequency) or fundamental_angular_frequency <= 0:
        raise ValueError("fundamental_angular_frequency must be finite and positive.")
    t = np.asarray(times, dtype=float)
    if not np.all(np.isfinite(t)):
        raise ValueError("times must contain only finite values.")
    positive = complex(c_positive)
    negative = complex(c_negative)
    values = (positive.real, positive.imag, negative.real, negative.imag)
    if not all(np.isfinite(value) for value in values):
        raise ValueError("Fourier coefficients must be finite.")
    phase = harmonic * fundamental_angular_frequency * t
    return positive * np.exp(1j * phase) + negative * np.exp(-1j * phase)


def complex_harmonic_ellipse_parameters(
    c_positive: complex,
    c_negative: complex,
) -> tuple[float, float, float, str]:
    """Return (semi-major, semi-minor, orientation, direction) for a ±k pair."""
    positive = complex(c_positive)
    negative = complex(c_negative)
    values = (positive.real, positive.imag, negative.real, negative.imag)
    if not all(np.isfinite(value) for value in values):
        raise ValueError("Fourier coefficients must be finite.")
    magnitude_positive = abs(positive)
    magnitude_negative = abs(negative)
    semi_major = magnitude_positive + magnitude_negative
    semi_minor = abs(magnitude_positive - magnitude_negative)
    orientation = 0.5 * (np.angle(positive) + np.angle(negative))
    if np.isclose(magnitude_positive, magnitude_negative, rtol=1e-12, atol=1e-12):
        direction = "degenerate"
    elif magnitude_positive > magnitude_negative:
        direction = "counterclockwise"
    else:
        direction = "clockwise"
    return (
        float(semi_major),
        float(semi_minor),
        float(orientation),
        direction,
    )



def quantization_step(full_scale_range: float, bits: int) -> float:
    """Return the uniform quantizer step Δ=V_FSR/2^B."""
    if not np.isfinite(full_scale_range) or full_scale_range <= 0:
        raise ValueError("full_scale_range must be finite and positive.")
    if isinstance(bits, bool) or not isinstance(bits, int) or bits < 1:
        raise ValueError("bits must be a positive integer.")
    return float(full_scale_range / (2**bits))


def uniform_midrise_quantize(
    samples: ArrayLike,
    full_scale_range: float,
    bits: int,
) -> tuple[FloatArray, FloatArray]:
    """Return mid-rise quantized samples and errors for the FSR interval."""
    step = quantization_step(full_scale_range, bits)
    values = np.asarray(samples, dtype=float)
    if not np.all(np.isfinite(values)):
        raise ValueError("samples must contain only finite values.")
    level_count = 2**bits
    indices = np.floor((values + full_scale_range / 2.0) / step)
    indices = np.clip(indices, 0, level_count - 1)
    quantized = -full_scale_range / 2.0 + (indices + 0.5) * step
    quantized = np.asarray(quantized, dtype=float)
    return quantized, np.asarray(values - quantized, dtype=float)


def ideal_uniform_quantization_noise_power(full_scale_range: float, bits: int) -> float:
    """Return the idealized uniform error-noise variance Δ²/12."""
    step = quantization_step(full_scale_range, bits)
    return float(step**2 / 12.0)


def full_scale_sinusoid_sqnr_db(bits: int) -> float:
    """Return the ideal full-scale sinusoid SQNR approximation in decibels."""
    if isinstance(bits, bool) or not isinstance(bits, int) or bits < 1:
        raise ValueError("bits must be a positive integer.")
    return float(6.02 * bits + 1.76)



def dpss_concentration_matrix(sample_count: int, half_bandwidth: float) -> NDArray[np.float64]:
    """Return the N×N discrete prolate concentration matrix with B[n,n]=2W."""
    count = _positive_integer(sample_count, "sample_count")
    if not np.isfinite(half_bandwidth) or not 0.0 < half_bandwidth < 0.5:
        raise ValueError("half_bandwidth must lie strictly between 0 and 0.5.")
    indices = np.arange(count, dtype=float)
    differences = indices[:, None] - indices[None, :]
    matrix = np.empty((count, count), dtype=float)
    diagonal = differences == 0.0
    matrix[diagonal] = 2.0 * half_bandwidth
    off_diagonal = ~diagonal
    matrix[off_diagonal] = (
        np.sin(2.0 * np.pi * half_bandwidth * differences[off_diagonal])
        / (np.pi * differences[off_diagonal])
    )
    return matrix


def dpss_eigenpairs(
    sample_count: int,
    half_bandwidth: float,
) -> tuple[FloatArray, NDArray[np.float64]]:
    """Return descending DPSS concentration eigenvalues and eigenvectors."""
    matrix = dpss_concentration_matrix(sample_count, half_bandwidth)
    eigenvalues, eigenvectors = np.linalg.eigh(matrix)
    order = np.argsort(eigenvalues)[::-1]
    sorted_values = np.clip(eigenvalues[order], 0.0, 1.0)
    sorted_vectors = eigenvectors[:, order]
    return sorted_values.astype(float), sorted_vectors.astype(float)


def dpss_nominal_degrees_of_freedom(
    sample_count: int,
    half_bandwidth: float,
) -> float:
    """Return the Shannon number 2NW for the DPSS concentration problem."""
    count = _positive_integer(sample_count, "sample_count")
    if not np.isfinite(half_bandwidth) or not 0.0 < half_bandwidth < 0.5:
        raise ValueError("half_bandwidth must lie strictly between 0 and 0.5.")
    return float(2.0 * count * half_bandwidth)



def _next_power_of_two(value: int) -> int:
    return 1 << (value - 1).bit_length()


def overlap_add_convolution(
    signal: ArrayLike,
    kernel: ArrayLike,
    block_length: int,
    fft_length: int | None = None,
) -> FloatArray:
    """Linear convolution by overlap-add; each FFT block needs Nfft >= L+M-1."""
    x = np.asarray(signal, dtype=float)
    h = np.asarray(kernel, dtype=float)
    length = _positive_integer(block_length, "block_length")
    if x.ndim != 1 or h.ndim != 1 or x.size < 1 or h.size < 1:
        raise ValueError("signal and kernel must be non-empty 1D arrays.")
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(h)):
        raise ValueError("signal and kernel must contain finite values.")
    minimum_fft = length + h.size - 1
    nfft = (
        _next_power_of_two(minimum_fft)
        if fft_length is None
        else _positive_integer(fft_length, "fft_length")
    )
    if nfft < minimum_fft:
        raise ValueError("fft_length must satisfy Nfft >= block_length + kernel_length - 1.")
    kernel_spectrum = np.fft.rfft(h, n=nfft)
    output = np.zeros(x.size + h.size - 1, dtype=float)
    for start in range(0, x.size, length):
        block = x[start : start + length]
        transformed = np.fft.irfft(np.fft.rfft(block, n=nfft) * kernel_spectrum, n=nfft)
        stop = min(start + nfft, output.size)
        output[start:stop] += transformed[: stop - start]
    return output


def overlap_save_convolution(
    signal: ArrayLike,
    kernel: ArrayLike,
    block_length: int,
    fft_length: int | None = None,
) -> FloatArray:
    """Linear convolution by overlap-save, discarding the first M-1 circular samples."""
    x = np.asarray(signal, dtype=float)
    h = np.asarray(kernel, dtype=float)
    length = _positive_integer(block_length, "block_length")
    if x.ndim != 1 or h.ndim != 1 or x.size < 1 or h.size < 1:
        raise ValueError("signal and kernel must be non-empty 1D arrays.")
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(h)):
        raise ValueError("signal and kernel must contain finite values.")
    minimum_fft = length + h.size - 1
    nfft = (
        _next_power_of_two(minimum_fft)
        if fft_length is None
        else _positive_integer(fft_length, "fft_length")
    )
    if nfft < minimum_fft:
        raise ValueError("fft_length must satisfy Nfft >= block_length + kernel_length - 1.")
    output_length = x.size + h.size - 1
    padded = np.pad(x, (h.size - 1, h.size - 1))
    kernel_spectrum = np.fft.rfft(h, n=nfft)
    output = np.zeros(output_length, dtype=float)
    for start in range(0, output_length, length):
        block = padded[start : start + nfft]
        if block.size < nfft:
            block = np.pad(block, (0, nfft - block.size))
        circular = np.fft.irfft(np.fft.rfft(block, n=nfft) * kernel_spectrum, n=nfft)
        valid = circular[h.size - 1 : h.size - 1 + length]
        stop = min(start + valid.size, output_length)
        output[start:stop] = valid[: stop - start]
    return output


def stft_complex(
    signal: ArrayLike,
    window: ArrayLike,
    hop_length: int,
    fft_length: int | None = None,
) -> NDArray[np.complex128]:
    """Return complex, two-sided STFT frames; magnitude/power alone omit phase."""
    x = np.asarray(signal, dtype=float)
    w = np.asarray(window, dtype=float)
    hop = _positive_integer(hop_length, "hop_length")
    if x.ndim != 1 or w.ndim != 1 or x.size < 1 or w.size < 2:
        raise ValueError("signal and window must be 1D; window must have at least two samples.")
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(w)):
        raise ValueError("signal and window must contain finite values.")
    nfft = w.size if fft_length is None else _positive_integer(fft_length, "fft_length")
    if nfft < w.size:
        raise ValueError("fft_length must be at least the window length.")
    if x.size < w.size:
        return np.empty((0, nfft), dtype=np.complex128)
    starts = range(0, x.size - w.size + 1, hop)
    frames = [
        np.fft.fft(x[start : start + w.size] * w, n=nfft)
        for start in starts
    ]
    return np.asarray(frames, dtype=np.complex128)



def fir_linear_phase_type(
    impulse_response: ArrayLike,
    tolerance: float = 1e-10,
) -> str | None:
    """Return 'symmetric', 'antisymmetric', or None for the FIR linear-phase test."""
    taps = np.asarray(impulse_response, dtype=float)
    if taps.ndim != 1 or taps.size < 2 or not np.all(np.isfinite(taps)):
        raise ValueError("impulse_response must be a finite 1D array with at least two taps.")
    if not np.isfinite(tolerance) or tolerance < 0:
        raise ValueError("tolerance must be finite and non-negative.")
    if np.allclose(taps, taps[::-1], rtol=0.0, atol=tolerance):
        return "symmetric"
    if np.allclose(taps, -taps[::-1], rtol=0.0, atol=tolerance):
        return "antisymmetric"
    return None


def state_space_minimality_ranks(
    state_matrix: ArrayLike,
    input_matrix: ArrayLike,
    output_matrix: ArrayLike,
    tolerance: float | None = None,
) -> tuple[int, int, bool]:
    """Return controllability rank, observability rank and minimality for an LTI realization."""
    state = np.asarray(state_matrix, dtype=float)
    input_map = np.asarray(input_matrix, dtype=float)
    output_map = np.asarray(output_matrix, dtype=float)
    if state.ndim != 2 or state.shape[0] != state.shape[1] or state.shape[0] < 1:
        raise ValueError("state_matrix must be a non-empty square matrix.")
    count = state.shape[0]
    if input_map.ndim == 1:
        input_map = input_map.reshape(count, 1)
    if output_map.ndim == 1:
        output_map = output_map.reshape(1, count)
    if input_map.ndim != 2 or input_map.shape[0] != count:
        raise ValueError("input_matrix must have shape (n, m).")
    if output_map.ndim != 2 or output_map.shape[1] != count:
        raise ValueError("output_matrix must have shape (p, n).")
    if (
        not np.all(np.isfinite(state))
        or not np.all(np.isfinite(input_map))
        or not np.all(np.isfinite(output_map))
    ):
        raise ValueError("state-space matrices must contain only finite values.")
    controllability = np.hstack(
        [np.linalg.matrix_power(state, order) @ input_map for order in range(count)]
    )
    observability = np.vstack(
        [output_map @ np.linalg.matrix_power(state, order) for order in range(count)]
    )
    controllability_rank = int(np.linalg.matrix_rank(controllability, tol=tolerance))
    observability_rank = int(np.linalg.matrix_rank(observability, tol=tolerance))
    return (
        controllability_rank,
        observability_rank,
        controllability_rank == count and observability_rank == count,
    )


def moving_average_cascade_magnitude(
    frequencies_hz: ArrayLike,
    window_durations_s: ArrayLike,
) -> FloatArray:
    """Return ideal cascade magnitude for continuous boxcar windows of durations T_w."""
    frequencies = np.asarray(frequencies_hz, dtype=float)
    durations = np.asarray(window_durations_s, dtype=float)
    if frequencies.ndim != 1 or durations.ndim != 1 or durations.size < 1:
        raise ValueError("frequencies and window durations must be 1D arrays.")
    if not np.all(np.isfinite(frequencies)) or not np.all(np.isfinite(durations)):
        raise ValueError("frequencies and durations must be finite.")
    if np.any(durations <= 0):
        raise ValueError("all moving-average durations must be positive.")
    response = np.ones(frequencies.size, dtype=float)
    for duration in durations:
        response *= np.abs(np.sinc(frequencies * duration))
    return response


def moving_average_cascade_db(
    frequencies_hz: ArrayLike,
    window_durations_s: ArrayLike,
    floor_db: float = -240.0,
) -> FloatArray:
    """Return cascade magnitude in decibels with a finite display floor."""
    magnitude = moving_average_cascade_magnitude(
        frequencies_hz, window_durations_s
    )
    if not np.isfinite(floor_db) or floor_db >= 0:
        raise ValueError("floor_db must be finite and negative.")
    return 20.0 * np.log10(np.maximum(magnitude, 10.0 ** (floor_db / 20.0)))



def block_response_frequency(sampling_frequency: float, sample_count: int) -> float:
    """Return the block response spacing fs/M in hertz."""
    if not np.isfinite(sampling_frequency) or sampling_frequency <= 0:
        raise ValueError("sampling_frequency must be finite and positive.")
    count = _positive_integer(sample_count, "sample_count")
    return float(sampling_frequency / count)


def sampling_frequency_from_period(sample_period_s: float) -> float:
    """Return fs=1/dt in hertz for a finite positive sample period."""
    if not np.isfinite(sample_period_s) or sample_period_s <= 0:
        raise ValueError("sample_period_s must be finite and positive.")
    return float(1.0 / sample_period_s)


def cross_spectral_stokes_terms(cross_spectrum: complex) -> tuple[float, float]:
    """Return S2=2 Re(Puv) and S3=2 Im(Puv) for the cited Stokes convention."""
    value = complex(cross_spectrum)
    if not np.isfinite(value.real) or not np.isfinite(value.imag):
        raise ValueError("cross_spectrum must be finite.")
    return 2.0 * value.real, 2.0 * value.imag


def symmetric_sideband_frequencies(
    carrier_frequency_hz: float,
    modulation_frequency_hz: float,
) -> tuple[float, float]:
    """Return carrier-minus and carrier-plus sidebands in hertz."""
    if (
        not np.isfinite(carrier_frequency_hz)
        or not np.isfinite(modulation_frequency_hz)
        or carrier_frequency_hz <= 0
        or modulation_frequency_hz < 0
        or modulation_frequency_hz >= carrier_frequency_hz
    ):
        raise ValueError("Require finite f0>0 and 0<=fb<f0.")
    return (
        float(carrier_frequency_hz - modulation_frequency_hz),
        float(carrier_frequency_hz + modulation_frequency_hz),
    )


def kolmogorov_power_law(frequencies_hz: ArrayLike) -> FloatArray:
    """Return the normalized f^(-5/3) inertial-range power-law shape."""
    frequencies = np.asarray(frequencies_hz, dtype=float)
    if not np.all(np.isfinite(frequencies)) or np.any(frequencies <= 0):
        raise ValueError("frequencies_hz must be finite and strictly positive.")
    return np.asarray(frequencies ** (-5.0 / 3.0), dtype=float)



def linear_frequency_drift_signal(
    sampling_frequency: float,
    duration: float,
    start_frequency: float,
    end_frequency: float,
    amplitude: float = 1.0,
    phase: float = 0.0,
) -> tuple[FloatArray, FloatArray]:
    """Generate an illustrative linear frequency-drift sinusoid."""
    values = (sampling_frequency, duration, start_frequency, end_frequency, amplitude, phase)
    if not all(np.isfinite(value) for value in values):
        raise ValueError("All signal parameters must be finite.")
    if sampling_frequency <= 0 or duration <= 0:
        raise ValueError("sampling_frequency and duration must be positive.")
    if start_frequency < 0 or end_frequency < 0:
        raise ValueError("Frequencies must be non-negative.")
    count = int(round(sampling_frequency * duration))
    if count < 2:
        raise ValueError("The requested signal must contain at least two samples.")
    times = np.arange(count, dtype=float) / sampling_frequency
    slope = (end_frequency - start_frequency) / duration
    phase_track = 2.0 * np.pi * (
        start_frequency * times + 0.5 * slope * times**2
    ) + phase
    return times, np.asarray(amplitude * np.cos(phase_track), dtype=float)


def linear_chirp_signal(
    sampling_frequency: float,
    duration: float,
    start_frequency: float,
    end_frequency: float,
    amplitude: float = 1.0,
) -> tuple[FloatArray, FloatArray]:
    """Generate a sampled linear chirp for a model-identification illustration."""
    return linear_frequency_drift_signal(
        sampling_frequency,
        duration,
        start_frequency,
        end_frequency,
        amplitude,
    )


def concordia_stokes_spectrum(
    u_signal: ArrayLike,
    v_signal: ArrayLike,
    sampling_frequency: float,
) -> tuple[FloatArray, FloatArray, FloatArray, FloatArray]:
    """Return f, S0, S2 and S3=2 Im(Puv) from a one-sided Hann-windowed cross spectrum."""
    u = np.asarray(u_signal, dtype=float)
    v = np.asarray(v_signal, dtype=float)
    if u.ndim != 1 or v.ndim != 1 or u.size != v.size or u.size < 4:
        raise ValueError("u_signal and v_signal must be equal-length 1D arrays.")
    if not np.all(np.isfinite(u)) or not np.all(np.isfinite(v)):
        raise ValueError("u_signal and v_signal must contain finite values.")
    if not np.isfinite(sampling_frequency) or sampling_frequency <= 0:
        raise ValueError("sampling_frequency must be finite and positive.")
    window = np.hanning(u.size)
    scale = np.sum(window**2)
    u_spectrum = np.fft.rfft((u - np.mean(u)) * window)
    v_spectrum = np.fft.rfft((v - np.mean(v)) * window)
    p_uu = np.abs(u_spectrum) ** 2 / scale
    p_vv = np.abs(v_spectrum) ** 2 / scale
    p_uv = u_spectrum * np.conjugate(v_spectrum) / scale
    s0 = p_uu + p_vv
    s2 = 2.0 * np.real(p_uv)
    s3 = 2.0 * np.imag(p_uv)
    frequencies = np.fft.rfftfreq(u.size, d=1.0 / sampling_frequency)
    return (
        frequencies.astype(float),
        s0.astype(float),
        s2.astype(float),
        s3.astype(float),
    )


def rf_cavity_poles(quality_factor: float) -> NDArray[np.complex128]:
    """Return the conjugate pole pair r± for the normalized RF cavity model."""
    if not np.isfinite(quality_factor) or quality_factor <= 0.5:
        raise ValueError("quality_factor must be finite and greater than 0.5.")
    q = float(quality_factor)
    root = np.sqrt(4.0 - 1.0 / q**2)
    return np.asarray(
        [
            0.5 * (1j / q + root),
            0.5 * (1j / q - root),
        ],
        dtype=np.complex128,
    )


def kolmogorov_power_spectrum(
    frequencies: ArrayLike,
    reference_frequency: float = 1.0,
    reference_power: float = 1.0,
) -> FloatArray:
    """Return a normalized f^(-5/3) power-law illustration."""
    f = np.asarray(frequencies, dtype=float)
    if not np.all(np.isfinite(f)) or np.any(f <= 0):
        raise ValueError("frequencies must be finite and positive.")
    if (
        not np.isfinite(reference_frequency)
        or reference_frequency <= 0
        or not np.isfinite(reference_power)
        or reference_power <= 0
    ):
        raise ValueError("Reference frequency and power must be finite and positive.")
    return np.asarray(
        reference_power * (f / reference_frequency) ** (-5.0 / 3.0),
        dtype=float,
    )



def road_acceleration_psd(
    spatial_frequency_cycles_per_m: ArrayLike,
    vehicle_speed_mps: float,
    spatial_displacement_psd: ArrayLike,
) -> FloatArray:
    """Convert spatial road PSD to acceleration PSD using the v^3 factor."""
    spatial_frequency = np.asarray(spatial_frequency_cycles_per_m, dtype=float)
    spatial_psd = np.asarray(spatial_displacement_psd, dtype=float)
    if not np.isfinite(vehicle_speed_mps) or vehicle_speed_mps <= 0:
        raise ValueError("vehicle_speed_mps must be finite and positive.")
    if not np.all(np.isfinite(spatial_frequency)) or np.any(spatial_frequency < 0):
        raise ValueError("Spatial frequencies must be finite and non-negative.")
    if not np.all(np.isfinite(spatial_psd)) or np.any(spatial_psd < 0):
        raise ValueError("Spatial PSD values must be finite and non-negative.")
    if spatial_frequency.shape != spatial_psd.shape:
        raise ValueError("Spatial-frequency and PSD arrays must have identical shapes.")
    speed_factor = vehicle_speed_mps**3
    return np.asarray(
        (2.0 * np.pi * spatial_frequency) ** 4 * speed_factor * spatial_psd,
        dtype=float,
    )


def bistatic_vertical_wavenumber(
    wavenumber: ArrayLike,
    transmitter_lateral_wavenumber: ArrayLike,
    receiver_lateral_wavenumber: ArrayLike,
    receiver_elevation_wavenumber: ArrayLike,
) -> FloatArray:
    """Evaluate the bistatic MIMO-SAR vertical wavenumber relation."""
    k = np.asarray(wavenumber, dtype=float)
    kxt = np.asarray(transmitter_lateral_wavenumber, dtype=float)
    kxr = np.asarray(receiver_lateral_wavenumber, dtype=float)
    ky = np.asarray(receiver_elevation_wavenumber, dtype=float)
    if any(not np.all(np.isfinite(value)) for value in (k, kxt, kxr, ky)):
        raise ValueError("Wavenumber inputs must be finite.")
    if np.any(k <= 0):
        raise ValueError("The wavenumber magnitude must be positive.")
    tx_radicand = k**2 - kxt**2
    rx_radicand = k**2 - kxr**2 - ky**2
    if np.any(tx_radicand < 0) or np.any(rx_radicand < 0):
        raise ValueError("Bistatic propagation radicands must be non-negative.")
    return np.asarray(np.sqrt(tx_radicand) + np.sqrt(rx_radicand), dtype=float)



def von_neumann_sigma_threshold(gamma: float) -> float:
    """Return sigma >= 1/4 - 1/(4 gamma) for the cited (2,2) scheme."""
    if not np.isfinite(gamma) or gamma <= 0:
        raise ValueError("gamma must be finite and strictly positive.")
    return float(0.25 - 1.0 / (4.0 * gamma))


def graph_hilbert_multiplier(imaginary_eigenvalues: ArrayLike) -> NDArray[np.complex128]:
    """Return -j sign(Im(lambda_k)) for the directed-graph Hilbert transform."""
    values = np.asarray(imaginary_eigenvalues, dtype=float)
    if not np.all(np.isfinite(values)):
        raise ValueError("imaginary_eigenvalues must be finite.")
    return np.asarray(-1j * np.sign(values), dtype=np.complex128)


def gaussian_uncertainty_lower_bound(
    sigma_time: float,
    sigma_angular_frequency: float,
) -> float:
    """Return the non-negative excess over sigma_t sigma_omega >= 1/2."""
    if (
        not np.isfinite(sigma_time)
        or not np.isfinite(sigma_angular_frequency)
        or sigma_time < 0
        or sigma_angular_frequency < 0
    ):
        raise ValueError("Standard deviations must be finite and non-negative.")
    return float(sigma_time * sigma_angular_frequency - 0.5)
