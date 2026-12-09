"""Exact symbolic complex analysis with CUDA-backed numerical evaluation.

SymPy remains responsible for exact algebra, differentiation and residues.
Compiled pointwise evaluation of supported elementary complex expressions uses
PyTorch on the configured accelerator and returns NumPy arrays at the public API.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable

import numpy as np
import sympy as sp
from numpy.typing import NDArray

from dft_studio.accelerators.gpu import get_device, get_torch, to_numpy

ComplexArray = NDArray[np.complex128]
ComplexFunction = Callable[[ComplexArray], ComplexArray]


def _torch_lambdify_modules() -> dict[str, object]:
    """Map common SymPy elementary functions to CUDA-capable torch operations."""
    torch = get_torch()
    return {
        "sin": torch.sin,
        "cos": torch.cos,
        "tan": torch.tan,
        "asin": torch.asin,
        "acos": torch.acos,
        "atan": torch.atan,
        "sinh": torch.sinh,
        "cosh": torch.cosh,
        "tanh": torch.tanh,
        "asinh": torch.asinh,
        "acosh": torch.acosh,
        "atanh": torch.atanh,
        "exp": torch.exp,
        "log": torch.log,
        "sqrt": torch.sqrt,
        "Abs": torch.abs,
        "abs": torch.abs,
        "conjugate": torch.conj,
        "re": torch.real,
        "im": torch.imag,
        "arg": torch.angle,
        "sign": torch.sgn,
    }


def lambdify_complex_expression(
    expression: sp.Expr,
    variable: sp.Symbol,
) -> ComplexFunction:
    """Compile a SymPy expression; supported numerical kernels run on CUDA."""
    if not isinstance(expression, sp.Expr):
        raise TypeError("expression must be a SymPy expression.")
    if not isinstance(variable, sp.Symbol):
        raise TypeError("variable must be a SymPy Symbol.")
    free_symbols = expression.free_symbols
    if variable not in free_symbols:
        raise ValueError("The selected variable must occur in the expression.")
    unexpected = free_symbols - {variable}
    if unexpected:
        raise ValueError(
            f"Expression contains unsupported free symbols: {sorted(map(str, unexpected))}."
        )
    compiled = sp.lambdify(
        variable,
        expression,
        modules=[_torch_lambdify_modules(), "numpy"],
        cse=True,
    )

    def evaluate(values: ComplexArray) -> ComplexArray:
        torch = get_torch()
        points = np.asarray(values, dtype=np.complex128)
        tensor = torch.as_tensor(
            points,
            dtype=torch.complex128,
            device=get_device(),
        )
        result = compiled(tensor)
        if not isinstance(result, torch.Tensor):
            result = torch.as_tensor(result, device=get_device())
        return np.asarray(to_numpy(result), dtype=np.complex128)

    return evaluate


def complex_residues(
    expression: sp.Expr,
    variable: sp.Symbol,
    poles: Iterable[sp.Expr],
    *,
    precision: int = 30,
) -> tuple[complex, ...]:
    """Evaluate exact SymPy residues at the supplied isolated poles on CPU."""
    if not isinstance(expression, sp.Expr):
        raise TypeError("expression must be a SymPy expression.")
    if not isinstance(variable, sp.Symbol):
        raise TypeError("variable must be a SymPy Symbol.")
    if isinstance(precision, bool) or int(precision) != precision or precision < 16:
        raise ValueError("precision must be an integer of at least 16 digits.")

    results: list[complex] = []
    for pole in poles:
        exact_residue = sp.residue(expression, variable, pole)
        numeric_residue = sp.N(exact_residue, int(precision))
        if numeric_residue.free_symbols:
            raise ValueError(f"Residue at {pole} is not numerically determined.")
        value = complex(numeric_residue)
        if not (np.isfinite(value.real) and np.isfinite(value.imag)):
            raise ValueError(f"Residue at {pole} is not finite.")
        results.append(value)
    return tuple(results)
