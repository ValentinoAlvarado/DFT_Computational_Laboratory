"""Numerical primitives shared by continuous and discrete phasor animations."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]
ComplexArray = NDArray[np.complex128]


def _positive_integer(value: int, name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, np.integer)) or value < 1:
        raise ValueError(f"{name} must be a positive integer.")


def _complex_vector(values: NDArray | list[complex], name: str) -> ComplexArray:
    result = np.asarray(values, dtype=np.complex128)
    if result.ndim != 1 or result.size == 0:
        raise ValueError(f"{name} must be a non-empty one-dimensional array.")
    if not np.all(np.isfinite(result.real)) or not np.all(np.isfinite(result.imag)):
        raise ValueError(f"{name} must contain only finite values.")
    return result


def lissajous_curve(
    parameter: NDArray[np.floating] | list[float] | float,
    *,
    amplitude_x: float = 1.0,
    amplitude_y: float = 1.0,
    frequency_x: int = 3,
    frequency_y: int = 2,
    phase_x: float = 0.0,
    phase_y: float = 0.0,
    center: complex = 0j,
) -> ComplexArray:
    """Evaluate a closed Lissajous curve on normalized parameter time [0, 1]."""
    _positive_integer(frequency_x, "frequency_x")
    _positive_integer(frequency_y, "frequency_y")
    t = np.asarray(parameter, dtype=np.float64)
    if not np.all(np.isfinite(t)):
        raise ValueError("parameter must contain only finite values.")
    scalars = (amplitude_x, amplitude_y, phase_x, phase_y, center.real, center.imag)
    if not all(np.isfinite(value) for value in scalars):
        raise ValueError("Lissajous parameters must be finite.")
    x = amplitude_x * np.cos(2.0 * np.pi * frequency_x * t + phase_x)
    y = amplitude_y * np.sin(2.0 * np.pi * frequency_y * t + phase_y)
    return np.asarray(center + x + 1j * y, dtype=np.complex128)


def lissajous_fourier_coefficients(
    *,
    amplitude_x: float = 1.0,
    amplitude_y: float = 1.0,
    frequency_x: int = 3,
    frequency_y: int = 2,
    phase_x: float = 0.0,
    phase_y: float = 0.0,
    center: complex = 0j,
) -> dict[int, complex]:
    """Return the exact sparse complex Fourier coefficients of a Lissajous curve."""
    _positive_integer(frequency_x, "frequency_x")
    _positive_integer(frequency_y, "frequency_y")
    values = (amplitude_x, amplitude_y, phase_x, phase_y, center.real, center.imag)
    if not all(np.isfinite(value) for value in values):
        raise ValueError("Lissajous parameters must be finite.")

    coefficients: dict[int, complex] = {0: complex(center)}

    def accumulate(harmonic: int, value: complex) -> None:
        coefficients[harmonic] = coefficients.get(harmonic, 0j) + value

    accumulate(frequency_x, 0.5 * amplitude_x * np.exp(1j * phase_x))
    accumulate(-frequency_x, 0.5 * amplitude_x * np.exp(-1j * phase_x))
    accumulate(frequency_y, 0.5 * amplitude_y * np.exp(1j * phase_y))
    accumulate(-frequency_y, -0.5 * amplitude_y * np.exp(-1j * phase_y))
    return dict(sorted((k, v) for k, v in coefficients.items() if abs(v) > 1e-15))


def phasor_chain_geometry(
    components: NDArray | list[complex],
    *,
    origin: complex = 0j,
) -> tuple[ComplexArray, ComplexArray, complex]:
    """Return vector starts, ends and exact resultant for a head-to-tail chain."""
    vectors = _complex_vector(components, "components")
    if not np.isfinite(origin.real) or not np.isfinite(origin.imag):
        raise ValueError("origin must be finite.")
    cumulative = np.cumsum(vectors, dtype=np.complex128)
    starts = np.concatenate(([complex(origin)], complex(origin) + cumulative[:-1]))
    ends = complex(origin) + cumulative
    return starts, ends, complex(ends[-1])


def aggregate_phasor_vectors(
    components: NDArray | list[complex],
    *,
    max_vectors: int = 256,
) -> ComplexArray:
    """Coarse-grain consecutive vectors while preserving their exact resultant."""
    vectors = _complex_vector(components, "components")
    _positive_integer(max_vectors, "max_vectors")
    if vectors.size <= max_vectors:
        return vectors.copy()
    blocks = np.array_split(np.arange(vectors.size), max_vectors)
    return np.asarray([np.sum(vectors[index]) for index in blocks], dtype=np.complex128)


def dft_phasor_blocks(
    samples: NDArray | list[complex],
    bin_index: int,
    *,
    block_count: int | None = None,
) -> ComplexArray:
    """Group consecutive DFT summands into exact block-resultant vectors.

    The returned vectors sum to the unnormalized DFT coefficient X[bin_index].
    Grouping is a rendering optimization, not an approximation of the DFT.
    """
    values = _complex_vector(samples, "samples")
    if isinstance(bin_index, bool) or not isinstance(bin_index, (int, np.integer)):
        raise TypeError("bin_index must be an integer.")
    if block_count is None:
        block_count = min(values.size, 128)
    _positive_integer(block_count, "block_count")
    if block_count > values.size:
        raise ValueError("block_count cannot exceed the sample count.")
    indices = np.arange(values.size)
    summands = values * np.exp(-2j * np.pi * int(bin_index) * indices / values.size)
    blocks = np.array_split(np.arange(values.size), block_count)
    return np.asarray([np.sum(summands[index]) for index in blocks], dtype=np.complex128)


def discrete_mode_phasors(
    poles: NDArray | list[complex],
    residues: NDArray | list[complex],
    sample_index: int,
) -> ComplexArray:
    """Return the modal vectors r_k p_k^n of a causal discrete-time response."""
    pole_values = _complex_vector(poles, "poles")
    residue_values = _complex_vector(residues, "residues")
    if pole_values.shape != residue_values.shape:
        raise ValueError("poles and residues must have the same shape.")
    if isinstance(sample_index, bool) or not isinstance(sample_index, (int, np.integer)):
        raise TypeError("sample_index must be a non-negative integer.")
    if sample_index < 0:
        raise ValueError("sample_index must be a non-negative integer.")
    return np.asarray(residue_values * pole_values**int(sample_index), dtype=np.complex128)


def crank_slider_displacement(
    angle: NDArray[np.floating] | list[float] | float,
    *,
    crank_radius: float,
    rod_length: float,
) -> FloatArray:
    """Slider position along the crank axis for a centered slider-crank linkage."""
    theta = np.asarray(angle, dtype=np.float64)
    if not np.all(np.isfinite(theta)):
        raise ValueError("angle must contain only finite values.")
    if not np.isfinite(crank_radius) or crank_radius <= 0.0:
        raise ValueError("crank_radius must be positive and finite.")
    if not np.isfinite(rod_length) or rod_length < crank_radius:
        raise ValueError("rod_length must be finite and at least crank_radius.")
    radicand = rod_length**2 - crank_radius**2 * np.sin(theta) ** 2
    return np.asarray(crank_radius * np.cos(theta) + np.sqrt(radicand), dtype=np.float64)


def damped_oscillator_state(
    time: NDArray[np.floating] | list[float] | float,
    *,
    natural_frequency: float,
    damping_ratio: float,
    initial_displacement: float = 1.0,
    initial_velocity: float = 0.0,
) -> tuple[FloatArray, FloatArray]:
    """Solve x'' + 2ζωₙx' + ωₙ²x = 0 for under-, critical and overdamping."""
    t = np.asarray(time, dtype=np.float64)
    if not np.all(np.isfinite(t)) or np.any(t < 0.0):
        raise ValueError("time must contain finite non-negative values.")
    if not np.isfinite(natural_frequency) or natural_frequency <= 0.0:
        raise ValueError("natural_frequency must be positive and finite.")
    if not np.isfinite(damping_ratio) or damping_ratio < 0.0:
        raise ValueError("damping_ratio must be non-negative and finite.")
    if not np.isfinite(initial_displacement) or not np.isfinite(initial_velocity):
        raise ValueError("initial conditions must be finite.")

    omega_n = float(natural_frequency)
    zeta = float(damping_ratio)
    x0 = float(initial_displacement)
    v0 = float(initial_velocity)
    alpha = zeta * omega_n

    if zeta < 1.0 - 1e-10:
        omega_d = omega_n * np.sqrt(1.0 - zeta**2)
        sine_coefficient = (v0 + alpha * x0) / omega_d
        cosine = np.cos(omega_d * t)
        sine = np.sin(omega_d * t)
        envelope = np.exp(-alpha * t)
        position = envelope * (x0 * cosine + sine_coefficient * sine)
        velocity = envelope * (
            -x0 * omega_d * sine
            + sine_coefficient * omega_d * cosine
            - alpha * (x0 * cosine + sine_coefficient * sine)
        )
    elif zeta <= 1.0 + 1e-10:
        repeated_root = -omega_n
        linear_coefficient = v0 - repeated_root * x0
        envelope = np.exp(repeated_root * t)
        position = (x0 + linear_coefficient * t) * envelope
        velocity = (
            linear_coefficient
            + repeated_root * (x0 + linear_coefficient * t)
        ) * envelope
    else:
        radical = omega_n * np.sqrt(zeta**2 - 1.0)
        root_1 = -alpha + radical
        root_2 = -alpha - radical
        coefficient_1 = (v0 - root_2 * x0) / (root_1 - root_2)
        coefficient_2 = (root_1 * x0 - v0) / (root_1 - root_2)
        mode_1 = coefficient_1 * np.exp(root_1 * t)
        mode_2 = coefficient_2 * np.exp(root_2 * t)
        position = mode_1 + mode_2
        velocity = root_1 * mode_1 + root_2 * mode_2

    return np.asarray(position, dtype=np.float64), np.asarray(velocity, dtype=np.float64)
