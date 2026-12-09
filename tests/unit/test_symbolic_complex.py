from __future__ import annotations

import numpy as np
import pytest
import sympy as sp

from dft_studio.mathematics.symbolic_complex import (
    complex_residues,
    lambdify_complex_expression,
)


def test_sympy_lambdify_compiles_complex_array_expression() -> None:
    z = sp.symbols("z")
    compiled = lambdify_complex_expression(z**3 + sp.I * z, z)
    values = np.array([1 + 1j, -2 + 0.5j], dtype=np.complex128)
    expected = values**3 + 1j * values
    np.testing.assert_allclose(compiled(values), expected, rtol=1e-13, atol=1e-13)


def test_sympy_residues_are_exact_before_numeric_conversion() -> None:
    z = sp.symbols("z")
    expression = 1 / ((z - sp.I) * (z - 1 - sp.I))
    residues = complex_residues(expression, z, (sp.I, 1 + sp.I))
    assert residues == (-1 + 0j, 1 + 0j)


def test_sympy_lambdify_rejects_unsupported_free_symbols() -> None:
    z, a = sp.symbols("z a")
    with pytest.raises(ValueError, match="unsupported free symbols"):
        lambdify_complex_expression(z + a, z)


def test_sympy_residue_precision_must_be_an_integer_at_least_16() -> None:
    z = sp.symbols("z")
    with pytest.raises(ValueError, match="precision"):
        complex_residues(1 / z, z, (0,), precision=12)
    with pytest.raises(ValueError, match="precision"):
        complex_residues(1 / z, z, (0,), precision=16.5)


def test_torch_lambdify_compiles_elementary_complex_functions() -> None:
    z = sp.symbols("z")
    compiled = lambdify_complex_expression(sp.Abs(z) + sp.exp(z), z)
    values = np.array([0.5 + 0.2j, -1.0 + 0.4j], dtype=np.complex128)
    expected = np.abs(values) + np.exp(values)
    np.testing.assert_allclose(compiled(values), expected, rtol=1e-13, atol=1e-13)

