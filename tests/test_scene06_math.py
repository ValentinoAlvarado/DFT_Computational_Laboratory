from __future__ import annotations

import numpy as np

from dft_studio.experiments.scene_06_qft_stokes_bearings import (
    SOURCE_REPORTED_METRICS,
    clarke_concordia_full,
    concentration_kernel_matrix,
    degree_of_polarization,
    qft_i_hermitian_residual,
    qft_j_axis,
    stokes_parameters,
    synthetic_bearing_diagnostic,
)


def test_concordia_is_orthonormal_including_zero_sequence() -> None:
    rng = np.random.default_rng(12)
    phases = rng.normal(size=(3, 1024))
    alpha, beta, zero = clarke_concordia_full(*phases)
    np.testing.assert_allclose(
        phases[0] ** 2 + phases[1] ** 2 + phases[2] ** 2,
        alpha**2 + beta**2 + zero**2,
        rtol=1e-12,
        atol=1e-12,
    )


def test_qft_uses_exactly_two_numpy_ffts(monkeypatch) -> None:
    original = np.fft.fft
    calls = 0

    def counted(*args, **kwargs):
        nonlocal calls
        calls += 1
        return original(*args, **kwargs)

    monkeypatch.setattr(np.fft, "fft", counted)
    values = np.linspace(-1.0, 1.0, 512)
    result = qft_j_axis(values, values[::-1], norm="ortho")
    assert result.shape == (512, 4)
    assert calls == 2


def test_qft_i_hermitian_symmetry_for_non_circular_signal() -> None:
    rng = np.random.default_rng(21)
    u, v = rng.normal(size=(2, 257))
    assert qft_i_hermitian_residual(qft_j_axis(u, v, norm="ortho")) < 1e-12


def test_qft_parseval_isometry() -> None:
    rng = np.random.default_rng(23)
    u, v = rng.normal(size=(2, 1024))
    spectrum = qft_j_axis(u, v, norm="ortho")
    lhs, rhs = float(np.sum(spectrum**2)), float(np.sum(u**2 + v**2))
    assert abs(lhs - rhs) / rhs < 1e-12


def test_stokes_degree_of_polarization_is_bounded() -> None:
    rng = np.random.default_rng(25)
    spectrum = qft_j_axis(rng.normal(size=512), rng.normal(size=512), norm="ortho")
    phi = degree_of_polarization(stokes_parameters(spectrum))
    assert np.all(np.isfinite(phi))
    assert np.all(phi >= -1e-12)
    assert np.all(phi <= 1.0 + 1e-12)


def test_sinc_concentration_operator_is_symmetric_psd() -> None:
    matrix = concentration_kernel_matrix(18, 0.125)
    np.testing.assert_allclose(matrix, matrix.T, atol=1e-13)
    assert np.linalg.eigvalsh(matrix).min() > -1e-10
    assert abs(float(np.trace(matrix)) - 4.5) < 1e-12


def test_synthetic_lda_is_explicit_s1_and_has_twelve_classes() -> None:
    result = synthetic_bearing_diagnostic(n_per_class=4, n_samples=1536)
    assert result["evidence_class"] == "S1"
    assert result["confusion_matrix"].shape == (12, 12)
    assert 0.0 <= result["accuracy"] <= 1.0


def test_unresolved_published_metrics_are_not_relabelled() -> None:
    assert SOURCE_REPORTED_METRICS["classification_accuracy_percent"] == {"S0": 94.2, "S3": 93.8}
    assert SOURCE_REPORTED_METRICS["additional_tabulated_percent_unresolved_label"] == 91.7
    assert SOURCE_REPORTED_METRICS["unmapped_value_0_99991"] is None
