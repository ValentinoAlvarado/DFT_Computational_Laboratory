"""Reusable mathematical models for the DFT-STUDIO film pipeline."""

from dft_studio.mathematics.complex_domain import ComplexPlaneGrid, ComplexPolynomial
from dft_studio.mathematics.dirichlet import DirichletLimits, DirichletSquareWave
from dft_studio.mathematics.gibbs import GibbsPeak, GibbsPhenomenon
from dft_studio.mathematics.fourier import (
    ConjugateFourierPair,
    FiniteFourierSeries,
    PhasorSnapshot,
)
from dft_studio.mathematics.z_transform import FiniteZTransform

__all__ = [
    "ComplexPlaneGrid",
    "ComplexPolynomial",
    "DirichletLimits",
    "DirichletSquareWave",
    "ConjugateFourierPair",
    "FiniteFourierSeries",
    "FiniteZTransform",
    "GibbsPeak",
    "GibbsPhenomenon",
    "PhasorSnapshot",
]
