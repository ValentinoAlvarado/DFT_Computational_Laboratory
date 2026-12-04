from dft_studio.experiments.moving_average_cascade import (
    run_moving_average_cascade_experiment,
)
from dft_studio.experiments.spectral_leakage import run_spectral_leakage_experiment


def test_zero_padding_changes_grid_not_observation_time() -> None:
    result = run_spectral_leakage_experiment()
    assert result.zero_padded_bin_spacing_hz < result.original_bin_spacing_hz
    assert result.observation_time_s == result.sample_count / result.sample_rate_hz


def test_moving_average_experiment_has_expected_length() -> None:
    result = run_moving_average_cascade_experiment((3, 4))
    assert result.coefficients.size == 3 + 4 - 1
    assert result.response.size == 2049
