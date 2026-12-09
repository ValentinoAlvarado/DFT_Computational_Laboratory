"""GPU-accelerated finite Fourier series represented by conjugate complex phasor pairs."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy


@dataclass(frozen=True, slots=True)
class PhasorSnapshot:
    """Positive and negative rotating components of one real harmonic."""

    positive: NDArray[np.complex128]
    negative: NDArray[np.complex128]
    resultant: NDArray[np.complex128]

    @property
    def imaginary_residual(self) -> NDArray[np.float64]:
        return np.asarray(self.resultant.imag, dtype=np.float64)


@dataclass(frozen=True, slots=True)
class ConjugateFourierPair:
    """One real harmonic represented in the complex plane."""

    harmonic: int
    omega0_rad_s: float
    coefficient_positive: complex
    coefficient_negative: complex

    def __post_init__(self) -> None:
        if self.harmonic < 1:
            raise ValueError("Harmonic index must be a positive integer.")
        if self.omega0_rad_s <= 0:
            raise ValueError("Fundamental angular frequency must be positive.")
        if not np.isclose(
            self.coefficient_negative,
            np.conjugate(self.coefficient_positive),
            rtol=1e-12,
            atol=1e-12,
        ):
            raise ValueError("A real-valued harmonic requires conjugate coefficients.")

    @classmethod
    def from_real_coefficients(
        cls,
        harmonic: int,
        omega0_rad_s: float,
        cosine_coefficient: float,
        sine_coefficient: float,
    ) -> ConjugateFourierPair:
        positive = (float(cosine_coefficient) - 1j * float(sine_coefficient)) / 2.0
        return cls(
            harmonic=harmonic,
            omega0_rad_s=omega0_rad_s,
            coefficient_positive=complex(positive),
            coefficient_negative=complex(np.conjugate(positive)),
        )

    def evaluate(self, time_seconds: NDArray[np.float64] | float) -> PhasorSnapshot:
        torch = get_torch()
        device = get_device()
        time = torch.as_tensor(
            np.asarray(time_seconds, dtype=np.float64),
            dtype=torch.float64,
            device=device,
        )
        phase = self.harmonic * self.omega0_rad_s * time
        positive = self.coefficient_positive * torch.exp(1j * phase)
        negative = self.coefficient_negative * torch.exp(-1j * phase)
        resultant = positive + negative
        return PhasorSnapshot(
            positive=np.asarray(to_numpy(positive), dtype=np.complex128),
            negative=np.asarray(to_numpy(negative), dtype=np.complex128),
            resultant=np.asarray(to_numpy(resultant), dtype=np.complex128),
        )

    def evaluate_real(self, time_seconds: NDArray[np.float64] | float) -> NDArray[np.float64]:
        result = self.evaluate(time_seconds).resultant
        return np.asarray(result.real, dtype=np.float64)


@dataclass(frozen=True, slots=True)
class FiniteFourierSeries:
    """Real finite trigonometric series built from conjugate phasor pairs."""

    constant_coefficient: float
    pairs: tuple[ConjugateFourierPair, ...]

    def __post_init__(self) -> None:
        harmonics = [pair.harmonic for pair in self.pairs]
        if len(set(harmonics)) != len(harmonics):
            raise ValueError("A Fourier series cannot contain duplicate harmonic indices.")
        if len({pair.omega0_rad_s for pair in self.pairs}) > 1:
            raise ValueError("All harmonics must share the same fundamental frequency.")

    def evaluate_complex(
        self,
        time_seconds: NDArray[np.float64] | float,
    ) -> NDArray[np.complex128]:
        time_array = np.asarray(time_seconds, dtype=np.float64)
        torch = get_torch()
        device = get_device()
        time = torch.as_tensor(time_array, dtype=torch.float64, device=device)
        result = torch.full(
            time.shape,
            self.constant_coefficient / 2.0,
            dtype=torch.complex128,
            device=device,
        )
        if self.pairs:
            harmonics = torch.tensor(
                [pair.harmonic for pair in self.pairs],
                dtype=torch.float64,
                device=device,
            )
            omega0 = self.pairs[0].omega0_rad_s
            positive = torch.tensor(
                [pair.coefficient_positive for pair in self.pairs],
                dtype=torch.complex128,
                device=device,
            )
            negative = torch.tensor(
                [pair.coefficient_negative for pair in self.pairs],
                dtype=torch.complex128,
                device=device,
            )
            phase = harmonics.reshape((-1,) + (1,) * time.ndim) * omega0 * time.unsqueeze(0)
            result = result + torch.sum(
                positive.reshape((-1,) + (1,) * time.ndim) * torch.exp(1j * phase)
                + negative.reshape((-1,) + (1,) * time.ndim) * torch.exp(-1j * phase),
                dim=0,
            )
        return np.asarray(to_numpy(result), dtype=np.complex128)

    def evaluate_real(
        self,
        time_seconds: NDArray[np.float64] | float,
    ) -> NDArray[np.float64]:
        return np.asarray(self.evaluate_complex(time_seconds).real, dtype=np.float64)

    @classmethod
    def square_wave_partial(
        cls,
        highest_odd_harmonic: int,
        omega0_rad_s: float = 1.0,
    ) -> FiniteFourierSeries:
        """Construct the odd-harmonic Fourier partial sum of a unit square wave."""
        if highest_odd_harmonic < 1 or highest_odd_harmonic % 2 == 0:
            raise ValueError("highest_odd_harmonic must be a positive odd integer.")
        pairs = tuple(
            ConjugateFourierPair.from_real_coefficients(
                harmonic=n,
                omega0_rad_s=omega0_rad_s,
                cosine_coefficient=0.0,
                sine_coefficient=4.0 / (np.pi * n),
            )
            for n in range(1, highest_odd_harmonic + 1, 2)
        )
        return cls(constant_coefficient=0.0, pairs=pairs)
