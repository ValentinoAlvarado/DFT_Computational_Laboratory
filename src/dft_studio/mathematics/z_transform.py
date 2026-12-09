"""GPU-backed finite-support bilateral Z-transform model and ROC membership checks."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy


@dataclass(frozen=True, slots=True)
class FiniteZTransform:
    """Evaluate X(z)=sum_n x[n]z^(-n) for a finite sequence."""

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
        return any(
            index > 0 and sample != 0
            for index, sample in zip(self.indices, self.samples, strict=True)
        )

    def roc_contains(self, z: NDArray[np.complexfloating] | complex) -> NDArray[np.bool_]:
        """Return whether each finite z sample belongs to the finite model's ROC."""
        torch = get_torch()
        values = torch.as_tensor(
            np.asarray(z, dtype=np.complex128),
            dtype=torch.complex128,
            device=get_device(),
        )
        finite = torch.isfinite(values.real) & torch.isfinite(values.imag)
        if self.singular_at_zero:
            finite = finite & (values != 0)
        return np.asarray(to_numpy(finite), dtype=np.bool_)

    def evaluate(
        self,
        z: NDArray[np.complexfloating] | complex,
    ) -> NDArray[np.complex128] | np.complex128:
        """Evaluate the Laurent polynomial on the accelerator; reject points outside its ROC."""
        raw = np.asarray(z, dtype=np.complex128)
        if not np.all(self.roc_contains(raw)):
            raise ValueError("Z-transform evaluation requested outside its ROC.")
        torch = get_torch()
        device = get_device()
        values = torch.as_tensor(raw, dtype=torch.complex128, device=device)
        result = torch.zeros_like(values)
        for index, sample in zip(self.indices, self.samples, strict=True):
            if sample != 0:
                result = result + complex(sample) * torch.pow(values, -int(index))
        host = np.asarray(to_numpy(result), dtype=np.complex128)
        return np.complex128(host.item()) if raw.ndim == 0 else host
