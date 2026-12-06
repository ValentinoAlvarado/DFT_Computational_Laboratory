import numpy as np

from dft_studio.mathematics.complex_domain import ComplexPlaneGrid, ComplexPolynomial


def test_complex_grid_builds_expected_rectangular_domain() -> None:
    grid = ComplexPlaneGrid(-1.0, 1.0, -2.0, 2.0, columns=5, rows=3)

    z = grid.coordinates()

    assert z.shape == (3, 5)
    assert z[0, 0] == -1.0 - 2.0j
    assert z[-1, -1] == 1.0 + 2.0j
    assert np.allclose(z.real[1], np.linspace(-1.0, 1.0, 5))


def test_complex_polynomial_evaluates_and_finds_roots() -> None:
    # p(z) = z^2 - 1 = (z - 1)(z + 1)
    polynomial = ComplexPolynomial((-1.0, 0.0, 1.0))

    assert polynomial.degree == 2
    assert np.allclose(polynomial.evaluate(np.array([-1, 0, 1])), [0, -1, 0])
    assert np.allclose(np.sort_complex(polynomial.roots()), [-1, 1])
