"""Symbolic complex-analysis models backed by SymPy.

This module is deliberately a thin adapter: exact differentiation, residue
calculation and NumPy code generation are delegated to SymPy. Numerical grids,
domain coloring and animation remain the responsibility of SciPy/NumPy/Manim.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable

import numpy as np
from numpy.typing import NDArray
import sympy as sp


ComplexArray = NDArray[np.complex128]
ComplexFunction = Callable[[ComplexArray], ComplexArray]


def lambdify_complex_expression(
    expression: sp.Expr,
    variable: sp.Symbol,
) -> ComplexFunction:
    """Compile a single-variable SymPy expression into a vectorized NumPy function."""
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
    compiled = sp.lambdify(variable, expression, modules="numpy", cse=True)

    def evaluate(values: ComplexArray) -> ComplexArray:
        points = np.asarray(values, dtype=np.complex128)
        with np.errstate(all="ignore"):
            result = compiled(points)
        return np.asarray(result, dtype=np.complex128)

    return evaluate


def complex_residues(
    expression: sp.Expr,
    variable: sp.Symbol,
    poles: Iterable[sp.Expr],
    *,
    precision: int = 30,
) -> tuple[complex, ...]:
    """Evaluate exact SymPy residues at the supplied isolated poles."""
    if not isinstance(expression, sp.Expr):
        raise TypeError("expression must be a SymPy expression.")
    if not isinstance(variable, sp.Symbol):
        raise TypeError("variable must be a SymPy Symbol.")
    if (
        isinstance(precision, bool)
        or int(precision) != precision
        or precision < 16
    ):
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
