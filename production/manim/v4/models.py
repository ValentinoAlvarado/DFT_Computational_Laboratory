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
