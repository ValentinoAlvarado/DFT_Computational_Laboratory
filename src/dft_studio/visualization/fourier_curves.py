"""Fourier analysis of closed, complex-valued parametric curves.

The parameter is normalized to [0, 1), so the fundamental angular frequency
is 2π. Coefficients are estimated by the periodic trapezoidal rule (uniform
sampling), which is spectrally accurate for smooth periodic curves.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

ComplexArray = NDArray[np.complex128]
FloatArray = NDArray[np.float64]
PeriodicCurve = Callable[[FloatArray], ComplexArray]


def reconstruct_periodic_curve(
    coefficients: Mapping[int, complex],
    parameters: NDArray[np.floating] | list[float] | float,
    *,
    order: int | None = None,
) -> ComplexArray:
    """Evaluate a complex Fourier series at normalized parameter values."""
    if not coefficients:
        raise ValueError("At least one Fourier coefficient is required.")
    if order is not None:
        if isinstance(order, bool) or not isinstance(order, (int, np.integer)):
            raise TypeError("order must be a non-negative integer or None.")
        if order < 0:
            raise ValueError("order must be a non-negative integer or None.")

    t = np.asarray(parameters, dtype=np.float64)
    if not np.all(np.isfinite(t)):
        raise ValueError("parameters must contain only finite values.")

    result = np.zeros(t.shape, dtype=np.complex128)
    for harmonic, coefficient in coefficients.items():
        if isinstance(harmonic, bool) or not isinstance(harmonic, (int, np.integer)):
            raise TypeError("Fourier coefficient keys must be integer harmonics.")
        if order is not None and abs(int(harmonic)) > order:
            continue
        value = complex(coefficient)
        if not np.isfinite(value.real) or not np.isfinite(value.imag):
            raise ValueError(f"Coefficient for harmonic {harmonic} is not finite.")
        result += value * np.exp(2j * np.pi * int(harmonic) * t)
    return result


@dataclass(frozen=True, slots=True)
class FourierCurveAnalysis:
    """Sampled periodic curve and its estimated complex Fourier coefficients."""

    parameters: FloatArray
    samples: ComplexArray
    coefficients: dict[int, complex]
    max_harmonic: int

    def reconstruct(
        self,
        parameters: NDArray[np.floating] | list[float] | float,
        *,
        order: int | None = None,
    ) -> ComplexArray:
        """Evaluate the full or order-truncated reconstruction."""
        return reconstruct_periodic_curve(
            self.coefficients,
            parameters,
            order=order,
        )

    def truncation_rms(self, order: int) -> float:
        """Return absolute RMS error against the sampled source curve."""
        if isinstance(order, bool) or not isinstance(order, int):
            raise TypeError("order must be an integer.")
        if order < 0 or order > self.max_harmonic:
            raise ValueError(f"order must lie in [0, {self.max_harmonic}].")
        approximation = self.reconstruct(self.parameters, order=order)
        residual = self.samples - approximation
        return float(np.sqrt(np.mean(np.abs(residual) ** 2)))

    def truncation_rms_parseval(self, order: int) -> float:
        """Predict sampled RMS error from omitted coefficients in this model.

        This is a Parseval identity over the coefficient set estimated by this
        object. It does not detect energy outside the configured harmonic band.
        """
        if isinstance(order, bool) or not isinstance(order, int):
            raise TypeError("order must be an integer.")
        if order < 0 or order > self.max_harmonic:
            raise ValueError(f"order must lie in [0, {self.max_harmonic}].")
        omitted_energy = sum(
            abs(value) ** 2
            for harmonic, value in self.coefficients.items()
            if abs(harmonic) > order
        )
        return float(np.sqrt(omitted_energy))

    def relative_truncation_rms(self, order: int) -> float:
        """Return truncation RMS divided by the curve's sampled RMS magnitude."""
        reference_rms = float(np.sqrt(np.mean(np.abs(self.samples) ** 2)))
        if reference_rms == 0.0:
            return 0.0 if self.truncation_rms(order) == 0.0 else float("inf")
        return self.truncation_rms(order) / reference_rms


def analyze_periodic_curve(
    curve: PeriodicCurve,
    *,
    max_harmonic: int,
    sample_count: int = 4096,
) -> FourierCurveAnalysis:
    """Sample a periodic curve and estimate coefficients c_k for -K <= k <= K.

    c_k = integral_0^1 z(t) exp(-j 2π k t) dt

    The integral is approximated by the mean over equally spaced periodic
    samples. The sample count must exceed twice the largest retained
    harmonic to avoid Nyquist ambiguity.
    """
    if isinstance(max_harmonic, bool) or not isinstance(max_harmonic, int):
        raise TypeError("max_harmonic must be an integer.")
    if max_harmonic < 0:
        raise ValueError("max_harmonic must be non-negative.")
    if isinstance(sample_count, bool) or not isinstance(sample_count, int):
        raise TypeError("sample_count must be an integer.")
    if sample_count < 8 or sample_count <= 2 * max_harmonic:
        raise ValueError("sample_count must be >= 8 and > 2 * max_harmonic.")

    parameters = np.arange(sample_count, dtype=np.float64) / sample_count
    samples = np.asarray(curve(parameters), dtype=np.complex128)
    if samples.shape != parameters.shape:
        raise ValueError("curve(t) must return one complex value for every parameter value.")
    if not np.all(np.isfinite(samples.real)) or not np.all(np.isfinite(samples.imag)):
        raise ValueError("curve(t) returned non-finite complex samples.")

    harmonics = range(-max_harmonic, max_harmonic + 1)
    coefficients = {
        harmonic: complex(
            np.mean(samples * np.exp(-2j * np.pi * harmonic * parameters))
        )
        for harmonic in harmonics
    }

    parameters.setflags(write=False)
    samples.setflags(write=False)
    return FourierCurveAnalysis(
        parameters=parameters,
        samples=samples,
        coefficients=coefficients,
        max_harmonic=max_harmonic,
    )
