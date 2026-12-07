import numpy as np
import pytest

from dft_studio.mathematics.bessel import BesselProjectionModel


def test_fourier_basis_is_orthonormal_under_complex_inner_product() -> None:
    model = BesselProjectionModel(maximum_mode=6)
    t = np.linspace(-np.pi, np.pi, 20_001)
    for m in range(-3, 4):
        for n in range(-3, 4):
            value = model.inner_product(model.basis_function(m, t), model.basis_function(n, t), t)
            expected = 1.0 if m == n else 0.0
            assert value == pytest.approx(expected, abs=2e-4)


def test_bessel_partial_energy_is_monotone_and_bounded() -> None:
    model = BesselProjectionModel(maximum_mode=24)
    metrics = model.metrics_sequence((0, 1, 2, 4, 8, 12, 24))
    energies = [m.projected_energy for m in metrics]
    assert all(a <= b + 1e-12 for a, b in zip(energies, energies[1:], strict=False))
    assert all(m.projected_energy <= m.total_energy + 1e-12 for m in metrics)


def test_bessel_gap_equals_unprojected_residual_energy() -> None:
    model = BesselProjectionModel(maximum_mode=18)
    metrics = model.metrics(5)
    assert metrics.bessel_gap == pytest.approx(metrics.residual_energy, abs=1e-14)
    assert metrics.projected_energy + metrics.residual_energy == pytest.approx(model.total_energy)


def test_projection_reconstructs_signal_when_all_modes_are_included() -> None:
    model = BesselProjectionModel(maximum_mode=12)
    t = np.linspace(-np.pi, np.pi, 1024, endpoint=False)
    assert np.allclose(model.projection(t, 12), model.signal(t), atol=1e-12)
    assert model.metrics(12).residual_energy == pytest.approx(0.0, abs=1e-12)


def test_projection_and_metrics_reject_negative_order() -> None:
    model = BesselProjectionModel()
    with pytest.raises(ValueError):
        model.metrics(-1)
    with pytest.raises(ValueError):
        model.projection(np.linspace(-1, 1, 20), -1)
