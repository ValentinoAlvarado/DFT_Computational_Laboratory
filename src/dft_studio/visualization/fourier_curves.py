"""GPU-accelerated Fourier analysis of closed complex parametric curves.

Curve callbacks remain host-side because their callable contract is arbitrary
Python/NumPy. Sampled Fourier transforms, reconstruction and error metrics run
on the configured PyTorch device.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy

ComplexArray = NDArray[np.complex128]
FloatArray = NDArray[np.float64]
PeriodicCurve = Callable[[FloatArray], ComplexArray]


def _validated_coefficients(coefficients: Mapping[int, complex], order: int | None):
    if not coefficients:
        raise ValueError("At least one Fourier coefficient is required.")
    harmonics: list[int] = []
    values: list[complex] = []
    for harmonic, coefficient in coefficients.items():
        if isinstance(harmonic, bool) or not isinstance(harmonic, (int, np.integer)):
            raise TypeError("Fourier coefficient keys must be integer harmonics.")
        if order is not None and abs(int(harmonic)) > order:
            continue
        value = complex(coefficient)
        if not np.isfinite(value.real) or not np.isfinite(value.imag):
            raise ValueError(f"Coefficient for harmonic {harmonic} is not finite.")
        harmonics.append(int(harmonic))
        values.append(value)
    return harmonics, values


def reconstruct_periodic_curve(
    coefficients: Mapping[int, complex],
    parameters: NDArray[np.floating] | list[float] | float,
    *,
    order: int | None = None,
) -> ComplexArray:
    """Evaluate a complex Fourier series using a CUDA complex matrix product."""
    if order is not None:
        if isinstance(order, bool) or not isinstance(order, (int, np.integer)):
            raise TypeError("order must be a non-negative integer or None.")
        if order < 0:
            raise ValueError("order must be a non-negative integer or None.")
    t = np.asarray(parameters, dtype=np.float64)
    if not np.all(np.isfinite(t)):
        raise ValueError("parameters must contain only finite values.")
    harmonics, values = _validated_coefficients(coefficients, order)
    torch = get_torch()
    device = get_device()
    time = torch.as_tensor(t, dtype=torch.float64, device=device)
    if not harmonics:
        return np.zeros(t.shape, dtype=np.complex128)
    k = torch.as_tensor(harmonics, dtype=torch.float64, device=device)
    c = torch.as_tensor(values, dtype=torch.complex128, device=device)
    phase = torch.exp(2j * torch.pi * k.reshape((-1,) + (1,) * t.ndim) * time.unsqueeze(0))
    result = torch.sum(c.reshape((-1,) + (1,) * t.ndim) * phase, dim=0)
    return np.asarray(to_numpy(result), dtype=np.complex128)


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
        return reconstruct_periodic_curve(self.coefficients, parameters, order=order)

    def truncation_rms(self, order: int) -> float:
        if isinstance(order, bool) or not isinstance(order, int):
            raise TypeError("order must be an integer.")
        if order < 0 or order > self.max_harmonic:
            raise ValueError(f"order must lie in [0, {self.max_harmonic}].")
        torch = get_torch()
        device = get_device()
        approximation = torch.as_tensor(
            self.reconstruct(self.parameters, order=order),
            dtype=torch.complex128,
            device=device,
        )
        reference = torch.as_tensor(self.samples, dtype=torch.complex128, device=device)
        return float(torch.sqrt(torch.mean(torch.abs(reference - approximation).square())).item())

    def truncation_rms_parseval(self, order: int) -> float:
        if isinstance(order, bool) or not isinstance(order, int):
            raise TypeError("order must be an integer.")
        if order < 0 or order > self.max_harmonic:
            raise ValueError(f"order must lie in [0, {self.max_harmonic}].")
        torch = get_torch()
        omitted = [
            abs(value) ** 2
            for harmonic, value in self.coefficients.items()
            if abs(harmonic) > order
        ]
        energy = torch.tensor(omitted, dtype=torch.float64, device=get_device()).sum()
        return float(torch.sqrt(energy).item())

    def relative_truncation_rms(self, order: int) -> float:
        torch = get_torch()
        samples = torch.as_tensor(self.samples, dtype=torch.complex128, device=get_device())
        reference_rms = float(torch.sqrt(torch.mean(samples.abs().square())).item())
        if reference_rms == 0.0:
            return 0.0 if self.truncation_rms(order) == 0.0 else float("inf")
        return self.truncation_rms(order) / reference_rms


def analyze_periodic_curve(
    curve: PeriodicCurve,
    *,
    max_harmonic: int,
    sample_count: int = 4096,
) -> FourierCurveAnalysis:
    """Sample a curve on CPU, then estimate the full coefficient bank on CUDA."""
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

    torch = get_torch()
    device = get_device()
    # The FFT acts directly on sampled complex values; parameters define their order.
    signal = torch.as_tensor(samples, dtype=torch.complex128, device=device)
    spectrum = torch.fft.fft(signal) / sample_count
    requested = np.arange(-max_harmonic, max_harmonic + 1, dtype=np.int64)
    bins = torch.remainder(
        torch.as_tensor(requested, dtype=torch.int64, device=device),
        sample_count,
    )
    values = spectrum[bins]
    coefficients = {
        int(harmonic): complex(value)
        for harmonic, value in zip(requested, to_numpy(values), strict=True)
    }

    parameters.setflags(write=False)
    samples.setflags(write=False)
    return FourierCurveAnalysis(
        parameters=parameters,
        samples=samples,
        coefficients=coefficients,
        max_harmonic=max_harmonic,
    )
