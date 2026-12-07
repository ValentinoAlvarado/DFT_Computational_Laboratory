import numpy as np
import pytest

from dft_studio.mathematics.parseval import ParsevalEnergyModel


def test_parseval_time_and_spectral_energy_are_equal_for_complete_basis() -> None:
    model = ParsevalEnergyModel(maximum_mode=24, sample_count=4096)
    metrics = model.metrics(24)
    assert metrics.total_time_energy == pytest.approx(metrics.spectral_energy, abs=1e-13)
    assert metrics.projected_time_energy == pytest.approx(metrics.spectral_energy, abs=1e-13)
    assert metrics.residual_energy == pytest.approx(0.0, abs=1e-14)
    assert metrics.closure_error == pytest.approx(0.0, abs=1e-13)

def test_partial_spectral_energy_is_monotone_and_bounded() -> None:
    model = ParsevalEnergyModel(maximum_mode=24)
    metrics = model.metrics_sequence((0, 1, 2, 4, 8, 12, 24))
    energy = [item.spectral_energy for item in metrics]
    assert all(left <= right + 1e-14 for left, right in zip(energy, energy[1:], strict=False))
    assert all(item.spectral_energy <= item.total_time_energy + 1e-13 for item in metrics)

def test_projection_energy_matches_spectral_energy_for_every_partial_basis() -> None:
    model = ParsevalEnergyModel(maximum_mode=18)
    for order in (0, 1, 2, 4, 8, 12, 18):
        metrics = model.metrics(order)
        assert metrics.projected_time_energy == pytest.approx(metrics.spectral_energy, abs=1e-13)
        assert metrics.residual_energy == pytest.approx(
            model.total_spectral_energy - metrics.spectral_energy, abs=1e-14
        )

def test_energy_density_and_spectral_energy_share_the_same_coefficients() -> None:
    model = ParsevalEnergyModel(maximum_mode=12, sample_count=2048)
    time_energy = float(np.mean(model.energy_density(model.time_grid)))
    modal_energy = float(np.sum(model.spectral_energy_by_mode()))
    assert time_energy == pytest.approx(modal_energy, abs=1e-13)

def test_invalid_order_and_underresolved_grid_are_rejected() -> None:
    with pytest.raises(ValueError, match="sample_count"):
        ParsevalEnergyModel(maximum_mode=24, sample_count=80)
    model = ParsevalEnergyModel(maximum_mode=8)
    with pytest.raises(ValueError, match="non-negative integer"):
        model.metrics(-1)
    with pytest.raises(ValueError, match="maximum_mode"):
        model.metrics(9)
