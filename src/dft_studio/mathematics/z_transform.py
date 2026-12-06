"""Finite-support bilateral Z-transform model and ROC membership checks."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True, slots=True)
class FiniteZTransform:
    """Evaluate X(z) = sum_n x[n] z^(-n) for a finite sequence.

    This model represents a finite Laurent polynomial. If any nonzero sample
    has n > 0, z=0 is excluded because the expression contains a negative power.
    Otherwise the expression is finite at every finite complex z.
    """

    indices: tuple[int, ...]
    samples: tuple[complex, ...]

    def __post_init__(self) -> None:
        if len(self.indices) != len(self.samples):
            raise ValueError("indices and samples must have identical lengths.")
        if len(set(self.indices)) != len(self.indices):
            raise ValueError("Sequence indices must be unique.")
        if not self.indices:
            raise ValueError("At least one sequence sample is required.")

    @property
    def singular_at_zero(self) -> bool:
        return any(index > 0 and sample != 0 for index, sample in zip(
            self.indices, self.samples, strict=True
        ))

    def roc_contains(self, z: NDArray[np.complexfloating] | complex) -> NDArray[np.bool_]:
        """Return whether each finite z sample belongs to the finite model's ROC."""
        values = np.asarray(z, dtype=np.complex128)
        finite = np.isfinite(values.real) & np.isfinite(values.imag)
        if self.singular_at_zero:
            return finite & (values != 0)
        return finite

    def evaluate(
        self,
        z: NDArray[np.complexfloating] | complex,
    ) -> NDArray[np.complex128] | np.complex128:
        """Evaluate the Laurent polynomial; raise if any point lies outside its ROC."""
        values = np.asarray(z, dtype=np.complex128)
        if not np.all(self.roc_contains(values)):
            raise ValueError("Z-transform evaluation requested outside its ROC.")
        result = np.zeros(values.shape, dtype=np.complex128)
        with np.errstate(divide="raise", invalid="raise", over="raise"):
            for index, sample in zip(self.indices, self.samples, strict=True):
                if sample != 0:
                    result += complex(sample) * np.power(values, -int(index))
        return np.asarray(result, dtype=np.complex128)
