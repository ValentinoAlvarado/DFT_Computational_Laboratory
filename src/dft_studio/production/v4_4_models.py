from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]


def _positive_integer(value: int, name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{name} must be a positive integer.")


def heat_sine_series_coefficients(
    n_modes: int,
    length: float,
    *,
    amplitude: float = 1.0,
    left_fraction: float = 1.0 / 3.0,
    right_fraction: float = 2.0 / 3.0,
) -> FloatArray:
    """Fourier-sine coefficients for a rectangular initial heat profile.

    The initial condition is amplitude on
    left_fraction * length < x < right_fraction * length and zero elsewhere.
    """
    _positive_integer(n_modes, "n_modes")
    if not np.isfinite(length) or length <= 0.0:
        raise ValueError("length must be positive and finite.")
    if not np.isfinite(amplitude):
        raise ValueError("amplitude must be finite.")
    if (
        not np.isfinite(left_fraction)
        or not np.isfinite(right_fraction)
        or not 0.0 <= left_fraction < right_fraction <= 1.0
    ):
        raise ValueError("fractions must satisfy 0 <= left < right <= 1.")

    n = np.arange(1, n_modes + 1, dtype=np.float64)
    return (
        2.0
        * amplitude
        / (n * np.pi)
        * (np.cos(n * np.pi * left_fraction) - np.cos(n * np.pi * right_fraction))
    )


def heat_equation_profile(
    x: NDArray[np.floating],
    time: float,
    *,
    length: float,
    diffusivity: float,
    n_modes: int = 36,
    amplitude: float = 1.0,
) -> FloatArray:
    """Evaluate the truncated Dirichlet heat-equation sine series."""
    _positive_integer(n_modes, "n_modes")
    positions = np.asarray(x, dtype=np.float64)
    if positions.ndim != 1 or positions.size < 2:
        raise ValueError("x must be a one-dimensional array with at least two points.")
    if not np.all(np.isfinite(positions)):
        raise ValueError("x must contain only finite values.")
    if not np.isfinite(length) or length <= 0.0:
        raise ValueError("length must be positive and finite.")
    if np.any((positions < 0.0) | (positions > length)):
        raise ValueError("x values must lie in [0, length].")
    if not np.isfinite(time) or time < 0.0:
        raise ValueError("time must be non-negative and finite.")
    if not np.isfinite(diffusivity) or diffusivity < 0.0:
        raise ValueError("diffusivity must be non-negative and finite.")

    n = np.arange(1, n_modes + 1, dtype=np.float64)
    coefficients = heat_sine_series_coefficients(
        n_modes,
        length,
        amplitude=amplitude,
    )
    spatial_modes = np.sin(np.outer(n * np.pi / length, positions))
    decay = np.exp(-diffusivity * (n * np.pi / length) ** 2 * time)
    return (coefficients * decay) @ spatial_modes


def square_wave_fourier(
    x: NDArray[np.floating],
    n_terms: int,
) -> FloatArray:
    """Evaluate the first n_terms odd harmonics of sign(sin(x))."""
    _positive_integer(n_terms, "n_terms")
    values = np.asarray(x, dtype=np.float64)
    if values.ndim != 1 or values.size < 1:
        raise ValueError("x must be a one-dimensional array.")
    if not np.all(np.isfinite(values)):
        raise ValueError("x must contain only finite values.")

    odd_harmonics = 2.0 * np.arange(1, n_terms + 1, dtype=np.float64) - 1.0
    return (4.0 / np.pi) * (np.sin(np.outer(odd_harmonics, values)) / odd_harmonics[:, None]).sum(
        axis=0
    )


def alias_frequency_hz(frequency_hz: float, sampling_hz: float) -> float:
    """Fold a real sinusoidal frequency into the first Nyquist zone."""
    if not np.isfinite(frequency_hz) or frequency_hz < 0.0:
        raise ValueError("frequency_hz must be non-negative and finite.")
    if not np.isfinite(sampling_hz) or sampling_hz <= 0.0:
        raise ValueError("sampling_hz must be positive and finite.")
    return float(abs((frequency_hz + sampling_hz / 2.0) % sampling_hz - sampling_hz / 2.0))


def radix2_nontrivial_complex_multiplications(size: int) -> int:
    """Return (N/2) log2(N) for a radix-2 Cooley–Tukey FFT."""
    _positive_integer(size, "size")
    if size & (size - 1):
        raise ValueError("size must be a power of two.")
    return (size // 2) * (size.bit_length() - 1)


def dpss_concentration_matrix(
    n_samples: int,
    time_bandwidth: float,
) -> FloatArray:
    """Build the finite prolate concentration matrix B for DPSS.

    W = NW / N is the half-bandwidth in cycles/sample and B[n,n] = 2W.
    """
    _positive_integer(n_samples, "n_samples")
    if not np.isfinite(time_bandwidth) or time_bandwidth <= 0.0:
        raise ValueError("time_bandwidth must be positive and finite.")
    if time_bandwidth >= n_samples / 2.0:
        raise ValueError("time_bandwidth must be smaller than n_samples / 2.")

    half_bandwidth = time_bandwidth / n_samples
    indices = np.arange(n_samples, dtype=np.float64)
    differences = indices[:, None] - indices[None, :]
    matrix = np.empty((n_samples, n_samples), dtype=np.float64)
    off_diagonal = differences != 0.0
    matrix[off_diagonal] = np.sin(2.0 * np.pi * half_bandwidth * differences[off_diagonal]) / (
        np.pi * differences[off_diagonal]
    )
    np.fill_diagonal(matrix, 2.0 * half_bandwidth)
    return matrix


def dpss_eigensystem(
    n_samples: int,
    time_bandwidth: float,
) -> tuple[FloatArray, FloatArray]:
    """Return descending DPSS concentration eigenvalues and eigenvectors."""
    matrix = dpss_concentration_matrix(n_samples, time_bandwidth)
    eigenvalues, eigenvectors = np.linalg.eigh(matrix)
    order = np.argsort(eigenvalues)[::-1]
    return eigenvalues[order], eigenvectors[:, order]


def sinc_interpolate(
    sample_indices: NDArray[np.floating],
    sample_values: NDArray[np.floating],
    query_indices: NDArray[np.floating],
) -> FloatArray:
    """Evaluate the finite Whittaker-Shannon sinc interpolant on normalized sample time."""
    indices = np.asarray(sample_indices, dtype=np.float64)
    values = np.asarray(sample_values, dtype=np.float64)
    query = np.asarray(query_indices, dtype=np.float64)
    if indices.ndim != 1 or values.ndim != 1 or query.ndim != 1:
        raise ValueError("sample_indices, sample_values and query_indices must be vectors.")
    if indices.size == 0 or values.shape != indices.shape:
        raise ValueError("sample indices and values must have the same non-empty shape.")
    if not np.all(np.isfinite(indices)) or not np.all(np.isfinite(values)):
        raise ValueError("sample indices and values must be finite.")
    if not np.all(np.isfinite(query)):
        raise ValueError("query indices must be finite.")
    if np.unique(indices).size != indices.size:
        raise ValueError("sample indices must be unique.")
    kernel = np.sinc(query[:, np.newaxis] - indices[np.newaxis, :])
    return kernel @ values


def ideal_antialias_response(
    frequency_hz: NDArray[np.floating],
    sampling_hz: float,
) -> FloatArray:
    """Return the ideal brick-wall low-pass response with cutoff at Nyquist."""
    frequencies = np.asarray(frequency_hz, dtype=np.float64)
    if not np.isfinite(sampling_hz) or sampling_hz <= 0.0:
        raise ValueError("sampling_hz must be positive and finite.")
    if not np.all(np.isfinite(frequencies)):
        raise ValueError("frequency_hz must contain only finite values.")
    return (np.abs(frequencies) <= sampling_hz / 2.0).astype(np.float64)


def bilateral_harmonic_pair(
    parameter: NDArray[np.floating],
    c_positive: complex,
    c_negative: complex,
) -> NDArray[np.complex128]:
    """Evaluate c_+ exp(i t) + c_- exp(-i t) on a parameter array."""
    values = np.asarray(parameter, dtype=np.float64)
    if values.ndim != 1 or not np.all(np.isfinite(values)):
        raise ValueError("parameter must be a finite one-dimensional array.")
    if not np.isfinite(c_positive.real) or not np.isfinite(c_positive.imag):
        raise ValueError("c_positive must be finite.")
    if not np.isfinite(c_negative.real) or not np.isfinite(c_negative.imag):
        raise ValueError("c_negative must be finite.")
    return c_positive * np.exp(1j * values) + c_negative * np.exp(-1j * values)


def bilateral_pair_ellipse_parameters(
    c_positive: complex,
    c_negative: complex,
) -> tuple[float, float, float]:
    """Return ellipse semiaxes and major-axis orientation for a ±1 pair."""
    if not np.isfinite(c_positive.real) or not np.isfinite(c_positive.imag):
        raise ValueError("c_positive must be finite.")
    if not np.isfinite(c_negative.real) or not np.isfinite(c_negative.imag):
        raise ValueError("c_negative must be finite.")
    radius_positive = abs(c_positive)
    radius_negative = abs(c_negative)
    semimajor = radius_positive + radius_negative
    semiminor = abs(radius_positive - radius_negative)
    orientation = 0.5 * (np.angle(c_positive) + np.angle(c_negative))
    return float(semimajor), float(semiminor), float(orientation)


def fir_frequency_response(
    coefficients: NDArray[np.floating],
    omega: NDArray[np.floating],
) -> NDArray[np.complex128]:
    """Evaluate H(e^jΩ) for FIR coefficients in ascending delay order."""
    taps = np.asarray(coefficients, dtype=np.float64)
    frequencies = np.asarray(omega, dtype=np.float64)
    if taps.ndim != 1 or taps.size == 0 or not np.all(np.isfinite(taps)):
        raise ValueError("coefficients must be a non-empty finite vector.")
    if frequencies.ndim != 1 or not np.all(np.isfinite(frequencies)):
        raise ValueError("omega must be a finite one-dimensional vector.")
    delays = np.arange(taps.size, dtype=np.float64)
    return np.exp(-1j * np.outer(frequencies, delays)) @ taps


def iir_frequency_response(
    numerator: NDArray[np.floating],
    denominator: NDArray[np.floating],
    omega: NDArray[np.floating],
) -> NDArray[np.complex128]:
    """Evaluate a rational digital transfer function on the unit circle."""
    b = np.asarray(numerator, dtype=np.float64)
    a = np.asarray(denominator, dtype=np.float64)
    frequencies = np.asarray(omega, dtype=np.float64)
    if b.ndim != 1 or b.size == 0 or not np.all(np.isfinite(b)):
        raise ValueError("numerator must be a non-empty finite vector.")
    if a.ndim != 1 or a.size == 0 or not np.all(np.isfinite(a)):
        raise ValueError("denominator must be a non-empty finite vector.")
    if a[0] == 0.0:
        raise ValueError("denominator leading coefficient must be non-zero.")
    if frequencies.ndim != 1 or not np.all(np.isfinite(frequencies)):
        raise ValueError("omega must be a finite one-dimensional vector.")

    z_inverse = np.exp(-1j * frequencies)
    numerator_values = np.polynomial.polynomial.polyval(z_inverse, b)
    denominator_values = np.polynomial.polynomial.polyval(z_inverse, a)
    return numerator_values / denominator_values


def moving_average_frequency_response(
    n_taps: int,
    omega: NDArray[np.floating],
) -> NDArray[np.complex128]:
    """Evaluate the N-tap moving-average FIR response, including its DC limit."""
    _positive_integer(n_taps, "n_taps")
    return fir_frequency_response(
        np.full(n_taps, 1.0 / n_taps, dtype=np.float64),
        omega,
    )


def moving_average_zeros(n_taps: int) -> NDArray[np.complex128]:
    """Return the N−1 nontrivial unit-circle zeros of an N-tap moving average."""
    _positive_integer(n_taps, "n_taps")
    indices = np.arange(1, n_taps, dtype=np.float64)
    return np.exp(2j * np.pi * indices / n_taps)


def uniform_quantize(
    signal: NDArray[np.floating],
    bits: int,
    full_scale: float = 1.0,
) -> tuple[FloatArray, float]:
    """Mid-rise uniform quantization with symmetric full-scale bounds."""
    _positive_integer(bits, "bits")
    values = np.asarray(signal, dtype=np.float64)
    if values.ndim != 1 or not np.all(np.isfinite(values)):
        raise ValueError("signal must be a finite one-dimensional vector.")
    if not np.isfinite(full_scale) or full_scale <= 0.0:
        raise ValueError("full_scale must be positive and finite.")
    step = 2.0 * full_scale / (2**bits)
    indices = np.floor((values + full_scale) / step)
    quantized = -full_scale + (indices + 0.5) * step
    quantized = np.clip(
        quantized,
        -full_scale + step / 2.0,
        full_scale - step / 2.0,
    )
    return quantized.astype(np.float64), float(step)


def theoretical_sine_sqnr_db(bits: int) -> float:
    """Ideal SQNR in dB for a full-scale sinusoid and a uniform B-bit quantizer."""
    _positive_integer(bits, "bits")
    return float(6.02 * bits + 1.76)


def windowed_spectrum_db(
    signal: NDArray[np.floating],
    window: NDArray[np.floating],
    n_fft: int,
) -> tuple[FloatArray, FloatArray]:
    """Return normalized one-sided magnitude spectrum in dB after zero-padding."""
    values = np.asarray(signal, dtype=np.float64)
    taper = np.asarray(window, dtype=np.float64)
    _positive_integer(n_fft, "n_fft")
    if values.ndim != 1 or values.size == 0 or not np.all(np.isfinite(values)):
        raise ValueError("signal must be a non-empty finite vector.")
    if taper.shape != values.shape or not np.all(np.isfinite(taper)):
        raise ValueError("window must be finite and match the signal shape.")
    if n_fft < values.size:
        raise ValueError("n_fft must be greater than or equal to signal length.")

    spectrum = np.fft.rfft(values * taper, n=n_fft)
    magnitude = np.abs(spectrum)
    peak = float(np.max(magnitude))
    if peak == 0.0:
        raise ValueError("windowed signal has zero spectral magnitude.")
    magnitude_db = 20.0 * np.log10(np.maximum(magnitude / peak, 1e-12))
    frequency = np.fft.rfftfreq(n_fft)
    return frequency.astype(np.float64), magnitude_db.astype(np.float64)


def discrete_fourier_transform(
    sequence: NDArray[np.complexfloating],
) -> NDArray[np.complex128]:
    """Compute the length-N DFT using the negative-exponent convention."""
    values = np.asarray(sequence, dtype=np.complex128)
    if values.ndim != 1 or values.size == 0:
        raise ValueError("sequence must be a non-empty one-dimensional vector.")
    if not np.all(np.isfinite(values)):
        raise ValueError("sequence must contain only finite values.")
    return np.fft.fft(values)


def unitary_dft_matrix(size: int) -> NDArray[np.complex128]:
    """Return U_N[k,n] = exp(-i 2πkn/N) / sqrt(N)."""
    _positive_integer(size, "size")
    indices = np.arange(size, dtype=np.float64)
    kernel = np.exp(-2j * np.pi * np.outer(indices, indices) / size)
    return (kernel / np.sqrt(size)).astype(np.complex128)


def real_trigonometric_to_complex(
    a_coefficients: dict[int, float],
    b_coefficients: dict[int, float],
    *,
    a0: float = 0.0,
) -> dict[int, complex]:
    """Convert a real trigonometric Fourier series into signed complex coefficients."""
    if not np.isfinite(a0):
        raise ValueError("a0 must be finite.")
    if set(a_coefficients) != set(b_coefficients):
        raise ValueError("a and b coefficient maps must have identical positive indices.")
    result: dict[int, complex] = {0: complex(a0 / 2.0, 0.0)}
    for harmonic in a_coefficients:
        if isinstance(harmonic, bool) or not isinstance(harmonic, int) or harmonic <= 0:
            raise ValueError("harmonic indices must be positive integers.")
        a_n = float(a_coefficients[harmonic])
        b_n = float(b_coefficients[harmonic])
        if not np.isfinite(a_n) or not np.isfinite(b_n):
            raise ValueError("trigonometric coefficients must be finite.")
        result[harmonic] = complex(a_n / 2.0, -b_n / 2.0)
        result[-harmonic] = complex(a_n / 2.0, b_n / 2.0)
    return result


def complex_fourier_partial_sum(
    coefficients: dict[int, complex],
    parameter: NDArray[np.floating],
    fundamental_frequency: float = 1.0,
) -> NDArray[np.complex128]:
    """Evaluate a finite bilateral complex Fourier series."""
    values = np.asarray(parameter, dtype=np.float64)
    if values.ndim != 1 or not np.all(np.isfinite(values)):
        raise ValueError("parameter must be a finite one-dimensional vector.")
    if not np.isfinite(fundamental_frequency):
        raise ValueError("fundamental_frequency must be finite.")
    if not coefficients:
        return np.zeros(values.shape, dtype=np.complex128)
    result = np.zeros(values.shape, dtype=np.complex128)
    for harmonic, coefficient in coefficients.items():
        if isinstance(harmonic, bool) or not isinstance(harmonic, int):
            raise TypeError("harmonic indices must be integers.")
        if not np.isfinite(coefficient.real) or not np.isfinite(coefficient.imag):
            raise ValueError("Fourier coefficients must be finite.")
        result += coefficient * np.exp(1j * harmonic * fundamental_frequency * values)
    return result


def discrete_inner_product(
    first: NDArray[np.complexfloating],
    second: NDArray[np.complexfloating],
) -> complex:
    """Hermitian inner product, linear in the first argument."""
    x = np.asarray(first, dtype=np.complex128)
    y = np.asarray(second, dtype=np.complex128)
    if x.shape != y.shape or x.ndim != 1 or x.size == 0:
        raise ValueError("vectors must be non-empty, one-dimensional and equal-shaped.")
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
        raise ValueError("vectors must contain finite values.")
    return complex(np.sum(x * np.conjugate(y)))


def orthogonal_projection(
    vector: NDArray[np.complexfloating],
    basis: NDArray[np.complexfloating],
) -> tuple[NDArray[np.complex128], NDArray[np.complex128], NDArray[np.complex128]]:
    """Project a vector onto the full-column-rank subspace spanned by basis."""
    x = np.asarray(vector, dtype=np.complex128)
    matrix = np.asarray(basis, dtype=np.complex128)
    if x.ndim != 1 or x.size == 0:
        raise ValueError("vector must be a non-empty one-dimensional array.")
    if matrix.ndim != 2 or matrix.shape[0] != x.size or matrix.shape[1] == 0:
        raise ValueError("basis must be a non-empty 2D matrix with matching rows.")
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(matrix)):
        raise ValueError("vector and basis must contain only finite values.")
    gram = matrix.conj().T @ matrix
    if np.linalg.matrix_rank(gram) != gram.shape[0]:
        raise ValueError("basis columns must be linearly independent.")
    coefficients = np.linalg.solve(gram, matrix.conj().T @ x)
    projection = matrix @ coefficients
    residual = x - projection
    return projection, residual, coefficients


def bessel_partial_energy(
    coefficients: NDArray[np.complexfloating],
) -> float:
    """Compute the finite partial sum of squared Fourier coefficient magnitudes."""
    values = np.asarray(coefficients, dtype=np.complex128)
    if values.ndim != 1 or not np.all(np.isfinite(values)):
        raise ValueError("coefficients must be a finite one-dimensional vector.")
    return float(np.sum(np.abs(values) ** 2))


def parseval_periodic_energy(
    coefficients: NDArray[np.complexfloating],
    period: float,
) -> float:
    """Return T0 * sum |c_k|^2 for a periodic Fourier coefficient set."""
    if not np.isfinite(period) or period <= 0.0:
        raise ValueError("period must be positive and finite.")
    return float(period * bessel_partial_energy(coefficients))


def gaussian_fourier_transform(
    omega: NDArray[np.floating],
    sigma: float = 1.0,
) -> FloatArray:
    """Fourier transform of exp(-t²/(2 sigma²)) under the engineering convention."""
    frequencies = np.asarray(omega, dtype=np.float64)
    if frequencies.ndim != 1 or not np.all(np.isfinite(frequencies)):
        raise ValueError("omega must be a finite one-dimensional vector.")
    if not np.isfinite(sigma) or sigma <= 0.0:
        raise ValueError("sigma must be positive and finite.")
    return sigma * np.sqrt(2.0 * np.pi) * np.exp(-0.5 * (sigma * frequencies) ** 2)


def gaussian_time_signal(
    time: NDArray[np.floating],
    sigma: float = 1.0,
) -> FloatArray:
    """Evaluate exp(-t²/(2 sigma²))."""
    values = np.asarray(time, dtype=np.float64)
    if values.ndim != 1 or not np.all(np.isfinite(values)):
        raise ValueError("time must be a finite one-dimensional vector.")
    if not np.isfinite(sigma) or sigma <= 0.0:
        raise ValueError("sigma must be positive and finite.")
    return np.exp(-0.5 * (values / sigma) ** 2)


def periodized_gaussian_fourier_coefficients(
    harmonics: NDArray[np.integer],
    period: float,
    sigma: float = 1.0,
) -> NDArray[np.complex128]:
    """Fourier-series coefficients of a periodized Gaussian: c_n = X(2πn/T0)/T0."""
    indices = np.asarray(harmonics)
    if indices.ndim != 1 or indices.size == 0 or not np.issubdtype(indices.dtype, np.integer):
        raise ValueError("harmonics must be a non-empty integer vector.")
    if not np.isfinite(period) or period <= 0.0:
        raise ValueError("period must be positive and finite.")
    omega = 2.0 * np.pi * indices.astype(np.float64) / period
    return (gaussian_fourier_transform(omega, sigma) / period).astype(np.complex128)


def gaussian_derivative_fourier_transform(
    omega: NDArray[np.floating],
    sigma: float = 1.0,
) -> NDArray[np.complex128]:
    """Fourier transform of the time derivative of the Gaussian."""
    frequencies = np.asarray(omega, dtype=np.float64)
    return (1j * frequencies * gaussian_fourier_transform(frequencies, sigma)).astype(np.complex128)


def causal_exponential_lti_eigenvalue(
    s: NDArray[np.complexfloating],
    decay_rate: float = 1.0,
) -> NDArray[np.complex128]:
    """Eigenvalue H(s)=1/(decay_rate+s) for h(t)=exp(-a t)u(t)."""
    values = np.asarray(s, dtype=np.complex128)
    if not np.all(np.isfinite(values)):
        raise ValueError("s must contain only finite complex values.")
    if not np.isfinite(decay_rate) or decay_rate <= 0.0:
        raise ValueError("decay_rate must be positive and finite.")
    if np.any(values.real <= -decay_rate):
        raise ValueError("s must lie in the open ROC Re(s) > -decay_rate.")
    return 1.0 / (decay_rate + values)


def load_svg_polyline(path: str | Path) -> FloatArray:
    """Load an SVG path made only of M/L/Z commands into an Nx2 point array."""
    source = Path(path)
    root = ET.parse(source).getroot()
    path_element = next(
        (node for node in root.iter() if node.tag.rsplit("}", 1)[-1] == "path"),
        None,
    )
    if path_element is None or "d" not in path_element.attrib:
        raise ValueError("SVG must contain a path element with a d attribute.")
    data = path_element.attrib["d"]
    tokens = re.findall(
        r"[MLZmlz]|[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?",
        data,
    )
    points: list[tuple[float, float]] = []
    command: str | None = None
    index = 0
    closed = False
    while index < len(tokens):
        token = tokens[index]
        if token.upper() in {"M", "L", "Z"}:
            command = token.upper()
            closed = closed or command == "Z"
            index += 1
            if command == "Z":
                continue
        if command not in {"M", "L"} or index + 1 >= len(tokens):
            raise ValueError("SVG path must use only M, L and Z commands.")
        x_value = float(tokens[index])
        y_value = float(tokens[index + 1])
        points.append((x_value, y_value))
        index += 2
        if command == "M":
            command = "L"
    array = np.asarray(points, dtype=np.float64)
    if array.ndim != 2 or array.shape[0] < 3 or not np.all(np.isfinite(array)):
        raise ValueError("SVG contour must contain at least three finite points.")
    if closed and np.allclose(array[0], array[-1]):
        array = array[:-1]
    return array


def closed_contour_metrics(points: NDArray[np.floating]) -> dict[str, float]:
    """Return perimeter, signed area, arc-length centroid and area centroid."""
    vertices = np.asarray(points, dtype=np.float64)
    if (
        vertices.ndim != 2
        or vertices.shape[1] != 2
        or vertices.shape[0] < 3
        or not np.all(np.isfinite(vertices))
    ):
        raise ValueError("points must be a finite Nx2 polygon with N >= 3.")
    following = np.roll(vertices, -1, axis=0)
    segments = following - vertices
    lengths = np.linalg.norm(segments, axis=1)
    perimeter = float(np.sum(lengths))
    if perimeter <= 0.0:
        raise ValueError("contour perimeter must be positive.")
    arc_centroid = (
        np.sum(
            ((vertices + following) / 2.0) * lengths[:, None],
            axis=0,
        )
        / perimeter
    )

    cross = vertices[:, 0] * following[:, 1] - following[:, 0] * vertices[:, 1]
    signed_area = 0.5 * float(np.sum(cross))
    if abs(signed_area) <= np.finfo(float).eps:
        raise ValueError("polygon area is numerically zero.")
    area_centroid = np.array(
        [
            np.sum((vertices[:, 0] + following[:, 0]) * cross) / (6.0 * signed_area),
            np.sum((vertices[:, 1] + following[:, 1]) * cross) / (6.0 * signed_area),
        ],
        dtype=np.float64,
    )
    return {
        "perimeter": perimeter,
        "signed_area": signed_area,
        "arc_centroid_x": float(arc_centroid[0]),
        "arc_centroid_y": float(arc_centroid[1]),
        "area_centroid_x": float(area_centroid[0]),
        "area_centroid_y": float(area_centroid[1]),
    }


def resample_closed_contour_arclength(
    points: NDArray[np.floating],
    n_samples: int,
) -> FloatArray:
    """Uniformly resample a closed polygon by arc length."""
    _positive_integer(n_samples, "n_samples")
    vertices = np.asarray(points, dtype=np.float64)
    if vertices.ndim != 2 or vertices.shape[1] != 2 or vertices.shape[0] < 3:
        raise ValueError("points must be an Nx2 polygon with N >= 3.")
    closed = np.vstack([vertices, vertices[0]])
    segment_lengths = np.linalg.norm(np.diff(closed, axis=0), axis=1)
    cumulative = np.concatenate([[0.0], np.cumsum(segment_lengths)])
    perimeter = float(cumulative[-1])
    if not np.isfinite(perimeter) or perimeter <= 0.0:
        raise ValueError("contour perimeter must be positive and finite.")
    targets = np.linspace(0.0, perimeter, n_samples, endpoint=False)
    x = np.interp(targets, cumulative, closed[:, 0])
    y = np.interp(targets, cumulative, closed[:, 1])
    return np.column_stack([x, y]).astype(np.float64)


def signed_contour_curvature(
    points: NDArray[np.floating],
) -> FloatArray:
    """Estimate signed Frenet curvature on equally spaced closed contour samples."""
    vertices = np.asarray(points, dtype=np.float64)
    if vertices.ndim != 2 or vertices.shape[1] != 2 or vertices.shape[0] < 5:
        raise ValueError("points must be an Nx2 array with N >= 5.")
    if not np.all(np.isfinite(vertices)):
        raise ValueError("points must contain only finite values.")
    complex_values = vertices[:, 0] + 1j * vertices[:, 1]
    following = np.roll(complex_values, -1)
    previous = np.roll(complex_values, 1)
    spacing = float(np.sum(np.abs(following - complex_values)) / len(vertices))
    if spacing <= 0.0:
        raise ValueError("contour spacing must be positive.")
    first = (following - previous) / (2.0 * spacing)
    second = (following - 2.0 * complex_values + previous) / (spacing**2)
    denominator = np.abs(first) ** 3
    curvature = np.zeros(len(vertices), dtype=np.float64)
    valid = denominator > 1e-12
    curvature[valid] = np.imag(np.conjugate(first[valid]) * second[valid]) / denominator[valid]
    return curvature


def complex_contour_fourier_coefficients(
    points: NDArray[np.floating],
) -> dict[int, complex]:
    """Compute signed Fourier coefficients of equally spaced complex contour samples."""
    vertices = np.asarray(points, dtype=np.float64)
    if vertices.ndim != 2 or vertices.shape[1] != 2 or vertices.shape[0] < 2:
        raise ValueError("points must be an Nx2 array with N >= 2.")
    complex_values = vertices[:, 0] + 1j * vertices[:, 1]
    coefficients = np.fft.fft(complex_values) / len(complex_values)
    frequencies = np.rint(
        np.fft.fftfreq(
            len(complex_values),
            d=1.0 / len(complex_values),
        )
    ).astype(int)
    return {
        int(harmonic): complex(coefficient)
        for harmonic, coefficient in zip(frequencies, coefficients, strict=True)
    }


def circular_gaussian_smooth(
    samples: NDArray[np.floating],
    sigma_samples: float,
) -> FloatArray:
    """Apply a periodic Gaussian low-pass filter to equally spaced contour samples."""
    values = np.asarray(samples, dtype=np.float64)
    if values.ndim != 2 or values.shape[0] < 3 or values.shape[1] != 2:
        raise ValueError("samples must be an Nx2 array with N >= 3.")
    if not np.all(np.isfinite(values)):
        raise ValueError("samples must contain only finite values.")
    if not np.isfinite(sigma_samples) or sigma_samples < 0.0:
        raise ValueError("sigma_samples must be non-negative and finite.")
    if sigma_samples == 0.0:
        return values.copy()
    frequencies = np.fft.fftfreq(values.shape[0])
    transfer = np.exp(-2.0 * (np.pi * sigma_samples * frequencies) ** 2)
    spectrum = np.fft.fft(values, axis=0)
    smoothed = np.fft.ifft(spectrum * transfer[:, None], axis=0).real
    return smoothed.astype(np.float64)


def exponential_s_to_z(
    s: NDArray[np.complexfloating],
    sample_period: float,
) -> NDArray[np.complex128]:
    """Map the continuous s-plane to z with z = exp(s*T_s)."""
    values = np.asarray(s, dtype=np.complex128)
    if not np.all(np.isfinite(values)):
        raise ValueError("s must contain only finite values.")
    if not np.isfinite(sample_period) or sample_period <= 0.0:
        raise ValueError("sample_period must be positive and finite.")
    return np.exp(values * sample_period)


def bilinear_s_to_z(
    s: NDArray[np.complexfloating],
    sample_period: float,
) -> NDArray[np.complex128]:
    """Inverse bilinear (Möbius) map z=(1+s*T_s/2)/(1-s*T_s/2)."""
    values = np.asarray(s, dtype=np.complex128)
    if not np.all(np.isfinite(values)):
        raise ValueError("s must contain only finite values.")
    if not np.isfinite(sample_period) or sample_period <= 0.0:
        raise ValueError("sample_period must be positive and finite.")
    denominator = 1.0 - values * sample_period / 2.0
    if np.any(np.abs(denominator) < 1e-14):
        raise ValueError("s maps to the point at infinity under the bilinear transform.")
    return (1.0 + values * sample_period / 2.0) / denominator


def sampled_spectrum_replicas(
    omega: NDArray[np.floating],
    sampling_angular_frequency: float,
    *,
    replicas: int = 2,
    sigma: float = 1.0,
) -> FloatArray:
    """Evaluate the ideal sampled Gaussian spectrum as periodic spectral replicas."""
    frequencies = np.asarray(omega, dtype=np.float64)
    _positive_integer(replicas, "replicas")
    if frequencies.ndim != 1 or not np.all(np.isfinite(frequencies)):
        raise ValueError("omega must be a finite one-dimensional vector.")
    if not np.isfinite(sampling_angular_frequency) or sampling_angular_frequency <= 0.0:
        raise ValueError("sampling_angular_frequency must be positive and finite.")
    sample_period = 2.0 * np.pi / sampling_angular_frequency
    result = np.zeros_like(frequencies)
    for shift in range(-replicas, replicas + 1):
        result += gaussian_fourier_transform(
            frequencies - shift * sampling_angular_frequency,
            sigma,
        )
    return (result / sample_period).astype(np.float64)


def overlap_add_convolution(
    signal: NDArray[np.floating],
    impulse_response: NDArray[np.floating],
    block_length: int,
) -> FloatArray:
    """Compute linear convolution by overlap-add with finite signal blocks."""
    x = np.asarray(signal, dtype=np.float64)
    h = np.asarray(impulse_response, dtype=np.float64)
    _positive_integer(block_length, "block_length")
    if x.ndim != 1 or x.size == 0 or not np.all(np.isfinite(x)):
        raise ValueError("signal must be a non-empty finite vector.")
    if h.ndim != 1 or h.size == 0 or not np.all(np.isfinite(h)):
        raise ValueError("impulse_response must be a non-empty finite vector.")
    output = np.zeros(x.size + h.size - 1, dtype=np.float64)
    for start in range(0, x.size, block_length):
        block = x[start : start + block_length]
        partial = np.convolve(block, h, mode="full")
        output[start : start + len(partial)] += partial
    return output


def short_time_fourier_transform(
    signal: NDArray[np.floating],
    window: NDArray[np.floating],
    hop_length: int,
    n_fft: int,
) -> NDArray[np.complex128]:
    """Return a one-sided STFT matrix with frames stored along the first axis."""
    x = np.asarray(signal, dtype=np.float64)
    taper = np.asarray(window, dtype=np.float64)
    _positive_integer(hop_length, "hop_length")
    _positive_integer(n_fft, "n_fft")
    if x.ndim != 1 or x.size == 0 or not np.all(np.isfinite(x)):
        raise ValueError("signal must be a non-empty finite vector.")
    if taper.ndim != 1 or taper.size == 0 or not np.all(np.isfinite(taper)):
        raise ValueError("window must be a non-empty finite vector.")
    if n_fft < taper.size:
        raise ValueError("n_fft must be greater than or equal to window length.")
    starts = range(0, max(1, x.size - taper.size + 1), hop_length)
    frames = []
    for start in starts:
        frame = np.zeros(taper.size, dtype=np.float64)
        segment = x[start : start + taper.size]
        frame[: len(segment)] = segment
        frames.append(np.fft.rfft(frame * taper, n=n_fft))
    return np.asarray(frames, dtype=np.complex128)


def stokes_spectral_parameters(
    p_uu: NDArray[np.floating],
    p_vv: NDArray[np.floating],
    p_uv: NDArray[np.complexfloating],
) -> tuple[FloatArray, FloatArray, FloatArray, FloatArray]:
    """Compute S0..S3 from a 2x2 cross-spectral matrix convention."""
    uu = np.asarray(p_uu, dtype=np.float64)
    vv = np.asarray(p_vv, dtype=np.float64)
    uv = np.asarray(p_uv, dtype=np.complex128)
    if uu.shape != vv.shape or uu.shape != uv.shape or uu.ndim != 1:
        raise ValueError("cross-spectral inputs must be equal-shaped vectors.")
    if not np.all(np.isfinite(uu)) or not np.all(np.isfinite(vv)):
        raise ValueError("auto-spectral values must be finite.")
    if not np.all(np.isfinite(uv)):
        raise ValueError("cross-spectral values must be finite.")
    s0 = uu + vv
    s1 = uu - vv
    s2 = 2.0 * uv.real
    s3 = 2.0 * uv.imag
    return s0, s1, s2, s3


def wind_transfer_function(
    angular_frequency: NDArray[np.floating],
    wind_scale: float,
    filter_time_constant: float,
) -> NDArray[np.complex128]:
    """Evaluate G_F(iω)=V_F/(1+iωT_F)^(5/6)."""
    omega = np.asarray(angular_frequency, dtype=np.float64)
    if omega.ndim != 1 or not np.all(np.isfinite(omega)):
        raise ValueError("angular_frequency must be a finite vector.")
    if not np.isfinite(wind_scale) or wind_scale <= 0.0:
        raise ValueError("wind_scale must be positive and finite.")
    if not np.isfinite(filter_time_constant) or filter_time_constant <= 0.0:
        raise ValueError("filter_time_constant must be positive and finite.")
    return (wind_scale / (1.0 + 1j * omega * filter_time_constant) ** (5.0 / 6.0)).astype(
        np.complex128
    )


def vehicle_acceleration_psd(
    spatial_frequency: NDArray[np.floating],
    speed: float,
    road_displacement_psd: NDArray[np.floating],
) -> FloatArray:
    """Map spatial road PSD to temporal acceleration PSD using the v^3 law."""
    n = np.asarray(spatial_frequency, dtype=np.float64)
    road_psd = np.asarray(road_displacement_psd, dtype=np.float64)
    if n.shape != road_psd.shape or n.ndim != 1:
        raise ValueError("spatial_frequency and road PSD must be equal-shaped vectors.")
    if not np.all(np.isfinite(n)) or np.any(n < 0.0):
        raise ValueError("spatial frequencies must be finite and non-negative.")
    if not np.all(np.isfinite(road_psd)) or np.any(road_psd < 0.0):
        raise ValueError("road PSD must be finite and non-negative.")
    if not np.isfinite(speed) or speed <= 0.0:
        raise ValueError("speed must be positive and finite.")
    return ((2.0 * np.pi * n) ** 4) * (speed**3) * road_psd


def one_bit_dither_quantize(
    signal: NDArray[np.floating],
    dither: NDArray[np.floating],
) -> NDArray[np.int8]:
    """Quantize signal plus additive dither to the two levels -1/+1."""
    x = np.asarray(signal, dtype=np.float64)
    d = np.asarray(dither, dtype=np.float64)
    if x.shape != d.shape or x.ndim != 1:
        raise ValueError("signal and dither must be equal-shaped vectors.")
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(d)):
        raise ValueError("signal and dither must contain only finite values.")
    return np.where(x + d >= 0.0, 1, -1).astype(np.int8)


def von_neumann_sigma_threshold(gamma: float) -> float:
    """Return the exact threshold σ >= 1/4 - 1/(4γ) for γ > 0."""
    if not np.isfinite(gamma) or gamma <= 0.0:
        raise ValueError("gamma must be positive and finite.")
    return float(0.25 - 1.0 / (4.0 * gamma))


def cavity_wake_poles(q_factor: float) -> NDArray[np.complex128]:
    """Return the normalized RF cavity wake-field pole pair r±."""
    if not np.isfinite(q_factor) or q_factor <= 0.5:
        raise ValueError("q_factor must exceed 0.5 for real square-root argument.")
    radical = np.sqrt(4.0 - 1.0 / q_factor**2)
    return np.array(
        [
            0.5 * (1j / q_factor + radical),
            0.5 * (1j / q_factor - radical),
        ],
        dtype=np.complex128,
    )


def mimo_sar_vertical_wavenumber(
    k: NDArray[np.floating],
    k_xt: NDArray[np.floating],
    k_xr: NDArray[np.floating],
    k_y: NDArray[np.floating],
) -> NDArray[np.complex128]:
    """Evaluate k_hat_z = sqrt(k²-k_xt²) + sqrt(k²-k_xr²-k_y²)."""
    arrays = [np.asarray(item, dtype=np.float64) for item in (k, k_xt, k_xr, k_y)]
    if len({item.shape for item in arrays}) != 1:
        raise ValueError("all wavenumber component arrays must have equal shapes.")
    if any(not np.all(np.isfinite(item)) for item in arrays):
        raise ValueError("wavenumber components must be finite.")
    k0, kxt, kxr, ky = arrays
    return np.sqrt((k0**2 - kxt**2).astype(np.complex128)) + np.sqrt(
        (k0**2 - kxr**2 - ky**2).astype(np.complex128)
    )


def rectangular_window_sinc_response(
    frequency_offset: NDArray[np.floating],
    observation_time: float,
) -> FloatArray:
    """Normalized frequency response of a finite rectangular observation window."""
    offset = np.asarray(frequency_offset, dtype=np.float64)
    if offset.ndim != 1 or not np.all(np.isfinite(offset)):
        raise ValueError("frequency_offset must be a finite vector.")
    if not np.isfinite(observation_time) or observation_time <= 0.0:
        raise ValueError("observation_time must be positive and finite.")
    return np.sinc(offset * observation_time)
