"""Reusable models and coordinate grids for the complex plane."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True, slots=True)
class ComplexPlaneGrid:
    """Uniform Cartesian sampling grid for a complex domain."""

    real_min: float
    real_max: float
    imag_min: float
    imag_max: float
    columns: int = 401
    rows: int = 301

    def __post_init__(self) -> None:
        if self.real_max <= self.real_min:
            raise ValueError("real_max must exceed real_min.")
        if self.imag_max <= self.imag_min:
            raise ValueError("imag_max must exceed imag_min.")
        if self.columns < 2 or self.rows < 2:
            raise ValueError("A complex grid requires at least two samples per axis.")

    def coordinates(self) -> NDArray[np.complex128]:
        """Return a complex mesh Z = X + iY, shaped (rows, columns)."""
        real = np.linspace(self.real_min, self.real_max, self.columns)
        imag = np.linspace(self.imag_min, self.imag_max, self.rows)
        x, y = np.meshgrid(real, imag, indexing="xy")
        return np.asarray(x + 1j * y, dtype=np.complex128)

    def axes(self) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
        """Return the real and imaginary coordinate axes."""
        return (
            np.linspace(self.real_min, self.real_max, self.columns, dtype=np.float64),
            np.linspace(self.imag_min, self.imag_max, self.rows, dtype=np.float64),
        )


@dataclass(frozen=True, slots=True)
class ComplexPolynomial:
    """Polynomial p(z) = a_0 + a_1 z + ... + a_n z^n.

    Coefficients use ascending-power order to match NumPy's polynomial API.
    """

    coefficients_ascending: tuple[complex, ...]

    def __post_init__(self) -> None:
        if not self.coefficients_ascending:
            raise ValueError("At least one polynomial coefficient is required.")
        if not any(complex(value) != 0 for value in self.coefficients_ascending):
            raise ValueError("The zero polynomial has no finite root set.")

    @property
    def degree(self) -> int:
        coefficients = list(self.coefficients_ascending)
        while len(coefficients) > 1 and coefficients[-1] == 0:
            coefficients.pop()
        return len(coefficients) - 1

    def evaluate(
        self,
        z: NDArray[np.complexfloating] | complex,
    ) -> NDArray[np.complex128] | np.complex128:
        values = np.asarray(z, dtype=np.complex128)
        result = np.polynomial.polynomial.polyval(
            values, np.asarray(self.coefficients_ascending, dtype=np.complex128)
        )
        return np.asarray(result, dtype=np.complex128)

    def roots(self) -> NDArray[np.complex128]:
        """Return roots in the complex plane using ascending coefficients."""
        coefficients = np.asarray(self.coefficients_ascending, dtype=np.complex128)
        while coefficients.size > 1 and coefficients[-1] == 0:
            coefficients = coefficients[:-1]
        if coefficients.size <= 1:
            return np.empty(0, dtype=np.complex128)
        return np.asarray(np.polynomial.polynomial.polyroots(coefficients), dtype=np.complex128)
