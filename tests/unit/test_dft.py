import numpy as np
import pytest

from dft_studio.signals.fourier.dft import dft, dft_matrix, frequency_bins, idft


@pytest.mark.parametrize("size", [1, 2, 7, 16])
def test_dft_inverse_round_trip(size: int) -> None:
    signal = np.arange(size) + 1j * np.arange(size)[::-1]
    np.testing.assert_allclose(idft(dft(signal)), signal, atol=1e-12)


def test_unitary_matrix_and_parseval() -> None:
    signal = np.array([1.0, -2.0, 0.5, 3.0])
    matrix = dft_matrix(signal.size, unitary=True)
    np.testing.assert_allclose(matrix.conj().T @ matrix, np.eye(signal.size), atol=1e-12)
    spectrum = dft(signal)
    np.testing.assert_allclose(np.sum(abs(signal) ** 2), np.sum(abs(spectrum) ** 2) / signal.size)


def test_centered_frequency_bins() -> None:
    np.testing.assert_allclose(frequency_bins(4, 8, centered=True), [-4, -2, 0, 2])


def test_reject_empty_transform_axis() -> None:
    with pytest.raises(ValueError):
        dft(np.array([]))
