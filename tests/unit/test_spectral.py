import numpy as np
import pytest

from dft_studio.signals.fourier.spectral import periodogram, welch_psd


def test_periodogram_density_integrates_to_mean_square_for_bin_tone() -> None:
    fs = 1024.0
    n = 1024
    x = np.cos(2 * np.pi * 64 * np.arange(n) / fs)
    f, pxx = periodogram(x, fs, window="boxcar", scaling="density")
    df = f[1] - f[0]
    assert np.isclose(np.sum(pxx) * df, np.mean(x**2), rtol=1e-12)


def test_welch_returns_finite_nonnegative_density() -> None:
    x = np.random.default_rng(7).normal(size=2048)
    f, pxx = welch_psd(x, 1000.0, nperseg=256, noverlap=128)
    assert f.shape == pxx.shape
    assert np.all(np.isfinite(pxx))
    assert np.all(pxx >= 0)


def test_reject_invalid_overlap() -> None:
    with pytest.raises(ValueError):
        welch_psd(np.ones(32), 10.0, nperseg=8, noverlap=8)
