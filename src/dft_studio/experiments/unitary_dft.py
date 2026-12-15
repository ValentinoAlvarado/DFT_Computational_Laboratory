"""Deterministic numerical model for the unitary DFT and finite Parseval scene."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

ComplexArray = NDArray[np.complex128]

SHOT_DURATIONS_SECONDS = (24, 34, 40, 32, 40, 26)
SCENE_DURATION_SECONDS = sum(SHOT_DURATIONS_SECONDS)


@dataclass(frozen=True, slots=True)
class UnitaryDFTExperiment:
    """Computed data and diagnostics for one finite-dimensional DFT experiment."""

    n_points: int
    samples: ComplexArray
    dft_matrix: ComplexArray
    unitary_matrix: ComplexArray
    spectrum: ComplexArray
    unitary_spectrum: ComplexArray
    reconstruction: ComplexArray
    unitarity_error: float
    energy_ratio_unnormalized: float
    energy_ratio_unitary: float
    reconstruction_error: float


def _validate_length(n_points: int) -> None:
    if isinstance(n_points, bool) or not isinstance(n_points, int) or n_points < 2:
        raise ValueError("n_points must be an integer greater than or equal to 2.")


def unitary_dft_matrix(n_points: int) -> ComplexArray:
    """Return U_N with entries exp(-2πikn/N)/sqrt(N)."""
    _validate_length(n_points)
    indices = np.arange(n_points, dtype=np.float64)
    fourier = np.exp(
        -2j * np.pi * np.outer(indices, indices) / float(n_points)
    )
    return np.asarray(fourier / np.sqrt(float(n_points)), dtype=np.complex128)


def compute_unitary_dft_experiment(n_points: int) -> UnitaryDFTExperiment:
    """Compute the deterministic complex test vector and DFT diagnostics.

    The signal combines two coherent harmonics on the N=8 reference grid with
    a non-bin-centred complex exponential. The same formula is used for N=8
    and N=64 so the comparison changes the transform dimension, not the
    signal definition.
    """
    _validate_length(n_points)
    sample_index = np.arange(n_points, dtype=np.float64)
    samples = (
        1.2 * np.exp(1j * 2.0 * np.pi * sample_index / 8.0)
        + 0.7 * np.exp(-1j * 2.0 * np.pi * 2.0 * sample_index / 8.0)
        + 0.35 * np.exp(1j * (0.4 * sample_index + 0.8))
    ).astype(np.complex128)

    unitary = unitary_dft_matrix(n_points)
    fourier = np.asarray(unitary * np.sqrt(float(n_points)), dtype=np.complex128)
    spectrum = np.asarray(fourier @ samples, dtype=np.complex128)
    unitary_spectrum = np.asarray(unitary @ samples, dtype=np.complex128)
    reconstruction = np.asarray(
        unitary.conj().T @ unitary_spectrum,
        dtype=np.complex128,
    )
    sample_energy = float(np.vdot(samples, samples).real)
    if sample_energy <= 0.0:
        raise ValueError("The deterministic test vector must have non-zero energy.")

    return UnitaryDFTExperiment(
        n_points=n_points,
        samples=samples,
        dft_matrix=fourier,
        unitary_matrix=unitary,
        spectrum=spectrum,
        unitary_spectrum=unitary_spectrum,
        reconstruction=reconstruction,
        unitarity_error=float(
            np.linalg.norm(
                unitary.conj().T @ unitary - np.eye(n_points),
                ord="fro",
            )
        ),
        energy_ratio_unnormalized=float(
            np.vdot(spectrum, spectrum).real / sample_energy
        ),
        energy_ratio_unitary=float(
            np.vdot(unitary_spectrum, unitary_spectrum).real / sample_energy
        ),
        reconstruction_error=float(
            np.linalg.norm(samples - reconstruction) / np.linalg.norm(samples)
        ),
    )


def fractional_bin_dft(fractional_bin: float, n_points: int) -> ComplexArray:
    """Return the unnormalised DFT of exp(2πi*fractional_bin*n/N)."""
    _validate_length(n_points)
    if not np.isfinite(fractional_bin):
        raise ValueError("fractional_bin must be finite.")

    sample_index = np.arange(n_points, dtype=np.float64)
    tone = np.exp(2j * np.pi * fractional_bin * sample_index / float(n_points))
    fourier = np.exp(
        -2j
        * np.pi
        * np.outer(np.arange(n_points, dtype=np.float64), sample_index)
        / float(n_points)
    )
    return np.asarray(fourier @ tone, dtype=np.complex128)


def partial_idft_reconstruction(
    experiment: UnitaryDFTExperiment,
    modes: int,
) -> ComplexArray:
    """Reconstruct a sequence from its first modes DFT coefficients."""
    _validate_length(experiment.n_points)
    if isinstance(modes, bool) or not isinstance(modes, int):
        raise ValueError("modes must be an integer.")
    if not 1 <= modes <= experiment.n_points:
        raise ValueError("modes must lie between 1 and n_points.")

    sample_index = np.arange(experiment.n_points, dtype=np.float64)
    frequency_index = np.arange(modes, dtype=np.float64)
    inverse_basis = np.exp(
        2j
        * np.pi
        * np.outer(sample_index, frequency_index)
        / float(experiment.n_points)
    )
    return np.asarray(
        inverse_basis @ experiment.spectrum[:modes] / float(experiment.n_points),
        dtype=np.complex128,
    )
