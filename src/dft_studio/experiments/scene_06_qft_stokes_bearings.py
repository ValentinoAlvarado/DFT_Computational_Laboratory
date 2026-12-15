"""Quaternion Fourier analysis and bearing-diagnostic experiments for Scene 6.

The module deliberately separates:
- mathematical identities (Concordia, right-sided j-axis QFT, Stokes);
- a Welch QPSD estimator and reusable LDA utilities; and
- a clearly labelled S1 synthetic bearing demonstration.

Published R2 metrics are recorded as source metadata only.  They are not generated
or claimed to be reproduced by the synthetic experiment in this module.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

FloatArray = np.ndarray


# Published values transcribed from the Scene 6 master specification and the cited
# paper.  The 91.7% field is intentionally left semantically unresolved because the
# extracted specification loses its associated label.  It must not be relabelled.
SOURCE_REPORTED_METRICS: dict[str, Any] = {
    "citation": (
        "L. Egole Rikam, L. Bitjoka, A. Nketsa, Mechanical Systems and Signal Processing, "
        "168 (2022), 108656"
    ),
    "doi": "10.1016/j.ymssp.2021.108656",
    "classification_accuracy_percent": {"S0": 94.2, "S3": 93.8},
    "classification_errors": {"S0": 64, "S3": 68},
    "additional_tabulated_percent_unresolved_label": 91.7,
    "single_phase_table_percent": {"phase_1": 85.5, "phase_2": 82.6, "phase_3": 84.3},
    "single_phase_text_percent_discrepancy": {"phase_1": 83.9, "phase_2": 85.5, "phase_3": 85.6},
    "welch": {"nfft": 512, "noverlap": 300, "window": "periodic Hamming"},
    "reported_bearing_band_hz": {"center": 54.0, "half_width": 0.5},
    "signals_reported": 1200,
    "classes_as_described": {"healthy": 1, "fault_severity": 11, "total": 12},
    "unmapped_value_0_99991": None,
    "notes": [
        "The article abstract independently supports the 94.2% and 93.8% classification rates.",
        "The master document reports a discrepancy between prose and Table 7 for the three "
        "single-phase values; Table 7 values are retained separately above.",
        "The master document mentions 0.99991 but the extracted table context does not preserve "
        "its metric label; it is intentionally not plotted or attributed.",
        "The shot description calls the confusion matrix 11x11, while 100 healthy plus 11 fault "
        "classes implies 12 categories. The S1 generator uses 12 classes and does not fabricate "
        "the R2 source confusion matrix.",
        "The 4 kHz narration, NFFT=512 and 54 Hz +/- 0.5 Hz band are not mutually sufficient "
        "to resolve a 1 Hz band: df=7.8125 Hz. The estimator rejects unresolved bands rather "
        "than silently changing source parameters.",
    ],
}


def _as_real_vector(name: str, values: np.ndarray) -> FloatArray:
    """Return a finite, one-dimensional float64 vector."""
    array = np.asarray(values, dtype=np.float64)
    if array.ndim != 1:
        raise ValueError(f"{name} must be a one-dimensional array; got shape {array.shape}.")
    if array.size == 0:
        raise ValueError(f"{name} must not be empty.")
    if not np.all(np.isfinite(array)):
        raise ValueError(f"{name} must contain only finite values.")
    return array


def clarke_concordia_full(
    i1: np.ndarray, i2: np.ndarray, i3: np.ndarray
) -> tuple[FloatArray, FloatArray, FloatArray]:
    """Apply the orthonormal three-axis Clarke/Concordia transformation.

    The returned alpha, beta and zero-sequence coordinates form an orthonormal
    transform, so their squared norm equals the three-phase squared norm samplewise.
    """
    phase_1 = _as_real_vector("i1", i1)
    phase_2 = _as_real_vector("i2", i2)
    phase_3 = _as_real_vector("i3", i3)
    if not (phase_1.shape == phase_2.shape == phase_3.shape):
        raise ValueError("i1, i2 and i3 must have identical shapes.")

    root_2_over_3 = np.sqrt(2.0 / 3.0)
    alpha = root_2_over_3 * (phase_1 - 0.5 * phase_2 - 0.5 * phase_3)
    beta = root_2_over_3 * (np.sqrt(3.0) / 2.0) * (phase_2 - phase_3)
    zero = (phase_1 + phase_2 + phase_3) / np.sqrt(3.0)
    return alpha, beta, zero


def clarke_concordia(
    i1: np.ndarray, i2: np.ndarray, i3: np.ndarray
) -> tuple[FloatArray, FloatArray]:
    """Return the alpha-beta Concordia vector, as required by the scene API.

    This two-coordinate form preserves energy only when the zero-sequence component
    vanishes.  Use :func:`clarke_concordia_full` when zero sequence may be present.
    """
    alpha, beta, _zero = clarke_concordia_full(i1, i2, i3)
    return alpha, beta


def inverse_clarke_concordia(
    alpha: np.ndarray, beta: np.ndarray, zero: np.ndarray | None = None
) -> tuple[FloatArray, FloatArray, FloatArray]:
    """Invert the orthonormal Concordia transform (zero sequence defaults to 0)."""
    alpha_array = _as_real_vector("alpha", alpha)
    beta_array = _as_real_vector("beta", beta)
    zero_array = np.zeros_like(alpha_array) if zero is None else _as_real_vector("zero", zero)
    if not (alpha_array.shape == beta_array.shape == zero_array.shape):
        raise ValueError("alpha, beta and zero must have identical shapes.")

    root_2_over_3 = np.sqrt(2.0 / 3.0)
    i1 = root_2_over_3 * alpha_array + zero_array / np.sqrt(3.0)
    i2 = -alpha_array / np.sqrt(6.0) + beta_array / np.sqrt(2.0) + zero_array / np.sqrt(3.0)
    i3 = -alpha_array / np.sqrt(6.0) - beta_array / np.sqrt(2.0) + zero_array / np.sqrt(3.0)
    return i1, i2, i3


def qft_j_axis(
    u: np.ndarray,
    v: np.ndarray,
    *,
    norm: str | None = "ortho",
) -> FloatArray:
    r"""Right-sided j-axis QFT of ``q[n] = u[n] + i v[n]``.

    The kernel is ``exp(-j 2 pi k n / N)``.  The symplectic decomposition
    uses exactly two complex FFT calls.  The result is stored as real quaternion
    components ``(a, b, c, d)`` for ``a + i b + j c + k d``.

    ``norm='ortho'`` makes the transform an isometry, which is the default and
    the convention used by the Parseval tests.  Welch periodograms call this with
    ``norm='backward'`` to use the usual spectral-density normalization.
    """
    u_array = _as_real_vector("u", u)
    v_array = _as_real_vector("v", v)
    if u_array.shape != v_array.shape:
        raise ValueError("u and v must have identical shapes.")
    if norm not in {"backward", "ortho", "forward", None}:
        raise ValueError("norm must be 'backward', 'ortho', 'forward' or None.")

    # Exactly two FFTs: keep this decomposition explicit for auditability.
    fft_u = np.fft.fft(u_array, norm=norm)
    fft_v = np.fft.fft(v_array, norm=norm)
    return np.stack((fft_u.real, fft_v.real, fft_u.imag, fft_v.imag), axis=-1)


def qft_i_hermitian_residual(qft: np.ndarray) -> float:
    r"""Return max residual for ``Q[-k] = -i Q[k] i``.

    Under the ``(a,b,c,d)`` storage convention this involution is
    ``(a,b,c,d) -> (a,b,-c,-d)``.
    """
    spectrum = np.asarray(qft, dtype=np.float64)
    if spectrum.ndim != 2 or spectrum.shape[1] != 4 or spectrum.shape[0] == 0:
        raise ValueError("qft must have shape (N, 4) with N > 0.")
    indices = (-np.arange(spectrum.shape[0])) % spectrum.shape[0]
    expected = spectrum.copy()
    expected[:, 2:] *= -1.0
    return float(np.max(np.abs(spectrum[indices] - expected)))


def concordia_spectral_symmetry_demo(
    *,
    fs: float = 200.0,
    n_samples: int = 800,
    fundamental_hz: float = 50.0,
    am_frequency_hz: float = 15.0,
    pm_frequency_hz: float = 25.0,
    am_depth: float = 0.08,
    pm_index_rad: float = 0.08,
) -> dict[str, Any]:
    """Return balanced/unbalanced three-phase S1 records and FFT/QFT spectra.

    The carrier and the 15/25 Hz AM/PM modulations are coherent in the default
    200 Hz, 800-sample record.  The modulation depth/index and imbalance offsets
    are explicitly synthetic calibration values: the master extraction does not
    preserve their exact numerical values, and this is not the paper's acquisition.
    """
    scalar_parameters = (
        fs, fundamental_hz, am_frequency_hz, pm_frequency_hz, am_depth, pm_index_rad
    )
    if not all(np.isfinite(value) for value in scalar_parameters) or fs <= 0.0:
        raise ValueError("All signal parameters must be finite and fs must be positive.")
    if not isinstance(n_samples, int) or n_samples < 8:
        raise ValueError("n_samples must be an integer >= 8.")
    if not 0.0 < fundamental_hz < fs / 2.0:
        raise ValueError("fundamental_hz must lie strictly between zero and Nyquist.")
    if not 0.0 < am_frequency_hz < fs / 2.0 or not 0.0 < pm_frequency_hz < fs / 2.0:
        raise ValueError("AM and PM frequencies must lie strictly between zero and Nyquist.")
    if abs(am_depth) >= 1.0:
        raise ValueError("am_depth must have magnitude below one to keep the envelope positive.")
    frequencies = np.asarray([fundamental_hz, am_frequency_hz, pm_frequency_hz])
    bin_positions = frequencies * n_samples / fs
    if not np.allclose(bin_positions, np.round(bin_positions), rtol=0.0, atol=1e-12):
        raise ValueError("Carrier, AM and PM frequencies must lie exactly on DFT bins.")

    time = np.arange(n_samples, dtype=np.float64) / fs
    amplitude = 1.0 + am_depth * np.cos(2.0 * np.pi * am_frequency_hz * time)
    phase = (
        2.0 * np.pi * fundamental_hz * time
        + pm_index_rad * np.sin(2.0 * np.pi * pm_frequency_hz * time)
    )
    phase_offsets = np.asarray([0.0, -2.0 * np.pi / 3.0, 2.0 * np.pi / 3.0])
    balanced_currents = tuple(
        amplitude * np.cos(phase + offset) for offset in phase_offsets
    )
    gains = (1.00, 1.08, 0.92)
    phase_imbalance = (0.0, 0.035, -0.025)
    unbalanced_currents = tuple(
        gains[index] * amplitude * np.cos(phase + phase_offsets[index] + phase_imbalance[index])
        for index in range(3)
    )
    alpha_balanced, beta_balanced = clarke_concordia(*balanced_currents)
    alpha_unbalanced, beta_unbalanced = clarke_concordia(*unbalanced_currents)
    fft_balanced = np.fft.fft(alpha_balanced + 1j * beta_balanced, norm="ortho")
    fft_unbalanced = np.fft.fft(alpha_unbalanced + 1j * beta_unbalanced, norm="ortho")
    qft_unbalanced = qft_j_axis(alpha_unbalanced, beta_unbalanced, norm="ortho")
    frequency_display = np.arange(n_samples, dtype=np.float64) * fs / n_samples
    negative_wrap = frequency_display > fs / 2.0
    total_energy = float(np.sum(np.abs(fft_unbalanced) ** 2))
    negative_frequency_energy_ratio = float(
        np.sum(np.abs(fft_unbalanced[negative_wrap]) ** 2) / max(total_energy, np.finfo(float).tiny)
    )
    return {
        "evidence_class": "S1",
        "fs_hz": float(fs),
        "n_samples": n_samples,
        "fundamental_hz": float(fundamental_hz),
        "am_frequency_hz": float(am_frequency_hz),
        "pm_frequency_hz": float(pm_frequency_hz),
        "am_depth_s1": float(am_depth),
        "pm_index_rad_s1": float(pm_index_rad),
        "nyquist_hz": float(fs / 2.0),
        "frequency_hz_unshifted": frequency_display,
        "balanced_currents": balanced_currents,
        "unbalanced_currents": unbalanced_currents,
        "alpha_balanced": alpha_balanced,
        "beta_balanced": beta_balanced,
        "alpha_unbalanced": alpha_unbalanced,
        "beta_unbalanced": beta_unbalanced,
        "fft_balanced": fft_balanced,
        "fft_unbalanced": fft_unbalanced,
        "qft_unbalanced": qft_unbalanced,
        "qft_i_hermitian_residual": qft_i_hermitian_residual(qft_unbalanced),
        "negative_frequency_energy_ratio": negative_frequency_energy_ratio,
    }


def analytic_qft_windowed_tone(
    n_samples: int,
    bin_index: int,
    A: float,
    B: float,
    C: float,
    D: float,
    *,
    window: np.ndarray | None = None,
) -> FloatArray:
    r"""Evaluate the closed-form QFT of a windowed two-component tone.

    For ``u[n]=w[n](A cos(phi_n)+B sin(phi_n))`` and
    ``v[n]=w[n](C cos(phi_n)+D sin(phi_n))``, ``phi_n=2 pi k0 n/N``,
    this evaluates the two shifted window spectra analytically:

    ``U[k]=1/2[(A-iB)Psi[k-k0]+(A+iB)Psi[k+k0]]``

    with the analogous expression for ``V``.  It returns the quaternion
    component layout ``(Re U, Re V, Im U, Im V)`` used by :func:`qft_j_axis`.
    This is a direct DTFT/DFT identity test, not a fitted paper result.
    """
    if not isinstance(n_samples, int) or n_samples < 2:
        raise ValueError("n_samples must be an integer >= 2.")
    if not isinstance(bin_index, int) or not 0 <= bin_index < n_samples:
        raise ValueError("bin_index must lie in [0, n_samples).")
    coefficients = (A, B, C, D)
    if not all(np.isfinite(value) for value in coefficients):
        raise ValueError("A, B, C and D must be finite real coefficients.")
    win = (
        np.ones(n_samples, dtype=np.float64)
        if window is None
        else _as_real_vector("window", window)
    )
    if win.shape != (n_samples,):
        raise ValueError("window must have exactly n_samples entries.")

    window_spectrum = np.fft.fft(win)
    bins = np.arange(n_samples)
    psi_minus = window_spectrum[(bins - bin_index) % n_samples]
    psi_plus = window_spectrum[(bins + bin_index) % n_samples]
    spectrum_u = 0.5 * ((A - 1j * B) * psi_minus + (A + 1j * B) * psi_plus)
    spectrum_v = 0.5 * ((C - 1j * D) * psi_minus + (C + 1j * D) * psi_plus)
    return np.stack(
        (spectrum_u.real, spectrum_v.real, spectrum_u.imag, spectrum_v.imag),
        axis=-1,
    )


def stokes_parameters(quaternion_spectrum: np.ndarray) -> dict[str, FloatArray]:
    r"""Compute quaternionic Stokes parameters from ``(a,b,c,d)`` coefficients.

    ``|X|^2 = S0`` and ``X j conjugate(X) = i S3 + j S1 + k S2``.
    The ordering is intentionally ``S0,S1,S2,S3`` to match the film's labels.
    """
    components = np.asarray(quaternion_spectrum, dtype=np.float64)
    if components.ndim < 1 or components.shape[-1] != 4:
        raise ValueError("quaternion_spectrum must have final dimension 4.")
    if not np.all(np.isfinite(components)):
        raise ValueError("quaternion_spectrum must contain finite values.")

    a, b, c, d = np.moveaxis(components, -1, 0)
    s0 = a * a + b * b + c * c + d * d
    s1 = a * a + c * c - b * b - d * d
    s2 = 2.0 * (a * b + c * d)
    s3 = 2.0 * (b * c - a * d)
    return {"S0": s0, "S1": s1, "S2": s2, "S3": s3}


def degree_of_polarization(stokes: dict[str, np.ndarray]) -> FloatArray:
    """Compute the degree of polarization, clipped only for round-off safety."""
    s0 = np.asarray(stokes["S0"], dtype=np.float64)
    vector_norm = np.sqrt(
        np.asarray(stokes["S1"], dtype=np.float64) ** 2
        + np.asarray(stokes["S2"], dtype=np.float64) ** 2
        + np.asarray(stokes["S3"], dtype=np.float64) ** 2
    )
    result = np.divide(vector_norm, s0, out=np.zeros_like(vector_norm), where=s0 > 0.0)
    # Correct only floating-point overshoot at the physical boundary.  A material
    # violation is preserved so that validation can detect it instead of hiding it.
    return np.where((result > 1.0) & (result <= 1.0 + 1e-12), 1.0, result)


def _periodic_hamming(length: int) -> FloatArray:
    if length < 2:
        raise ValueError("A Hamming window requires at least two samples.")
    index = np.arange(length, dtype=np.float64)
    return 0.54 - 0.46 * np.cos(2.0 * np.pi * index / length)


def qpsd_stokes(
    u: np.ndarray,
    v: np.ndarray,
    fs: float,
    nperseg: int = 512,
    noverlap: int = 300,
    *,
    nfft: int | None = None,
) -> dict[str, Any]:
    r"""Estimate the two-sided quaternion PSD and its four Stokes components.

    Welch averaging uses a periodic Hamming window and density scaling
    ``1 / (fs * sum(window**2))``.  Unlike a real one-sided PSD, the two-sided
    QPSD is not doubled.  The output frequency axis is in unshifted FFT order.
    """
    u_array = _as_real_vector("u", u)
    v_array = _as_real_vector("v", v)
    if u_array.shape != v_array.shape:
        raise ValueError("u and v must have identical shapes.")
    if not np.isfinite(fs) or fs <= 0.0:
        raise ValueError("fs must be positive and finite.")
    if not isinstance(nperseg, int) or nperseg < 2 or nperseg > u_array.size:
        raise ValueError("nperseg must be an integer between 2 and the signal length.")
    if not isinstance(noverlap, int) or noverlap < 0 or noverlap >= nperseg:
        raise ValueError("noverlap must satisfy 0 <= noverlap < nperseg.")
    fft_length = nperseg if nfft is None else nfft
    if not isinstance(fft_length, int) or fft_length < nperseg:
        raise ValueError("nfft must be an integer greater than or equal to nperseg.")

    window = _periodic_hamming(nperseg)
    window_energy = float(np.sum(window * window))
    scale = 1.0 / (float(fs) * window_energy)
    step = nperseg - noverlap
    starts = range(0, u_array.size - nperseg + 1, step)
    accumulated: dict[str, FloatArray] | None = None
    segment_count = 0

    for start in starts:
        stop = start + nperseg
        windowed_u = u_array[start:stop] * window
        windowed_v = v_array[start:stop] * window
        if fft_length > nperseg:
            # Zero-pad in time before the two FFTs; padding the spectrum itself
            # would be a different operation and would not evaluate the same DTFT.
            windowed_u = np.pad(windowed_u, (0, fft_length - nperseg))
            windowed_v = np.pad(windowed_v, (0, fft_length - nperseg))
        qft = qft_j_axis(windowed_u, windowed_v, norm="backward")
        current = stokes_parameters(qft)
        if accumulated is None:
            accumulated = {key: np.zeros_like(value) for key, value in current.items()}
        for key in accumulated:
            accumulated[key] += current[key] * scale
        segment_count += 1

    if accumulated is None or segment_count == 0:
        raise ValueError("The signal does not contain a complete Welch segment.")
    averaged = {key: value / segment_count for key, value in accumulated.items()}
    phi = degree_of_polarization(averaged)
    frequency = np.fft.fftfreq(fft_length, d=1.0 / float(fs))
    return {
        "frequency_hz": frequency,
        **averaged,
        "degree_of_polarization": phi,
        "fs": float(fs),
        "nperseg": nperseg,
        "noverlap": noverlap,
        "nfft": fft_length,
        "n_segments": segment_count,
        "frequency_resolution_hz": float(fs) / fft_length,
        "segment_resolution_hz": float(fs) / nperseg,
        "window": "periodic_hamming",
        "scaling": "density",
        "two_sided": True,
    }


def integrate_stokes_band(
    qpsd: dict[str, Any], center_hz: float, half_width_hz: float
) -> dict[str, float]:
    """Integrate the positive-frequency Stokes density over a closed band.

    A band with no sampled Fourier bins raises ``ValueError``.  This is deliberate:
    the Scene 6 master text pairs 4 kHz sampling with NFFT=512 and a 1 Hz-wide band,
    which would have 7.8125 Hz bin spacing and cannot resolve that band.
    """
    if not np.isfinite(center_hz) or not np.isfinite(half_width_hz) or half_width_hz <= 0:
        raise ValueError("center_hz must be finite and half_width_hz must be positive.")
    frequency = np.asarray(qpsd["frequency_hz"], dtype=np.float64)
    resolution = float(qpsd["frequency_resolution_hz"])
    segment_resolution = float(qpsd["segment_resolution_hz"])
    requested_width = 2.0 * half_width_hz
    if requested_width < segment_resolution:
        raise ValueError(
            f"Band width {requested_width:.6g} Hz is narrower than the segment "
            f"Fourier resolution {segment_resolution:.6g} Hz; zero-padding only "
            "densifies the sampled DTFT grid."
        )
    mask = (
        (frequency >= center_hz - half_width_hz)
        & (frequency <= center_hz + half_width_hz)
        & (frequency >= 0.0)
    )
    if not np.any(mask):
        raise ValueError(
            f"No positive-frequency bins fall in {center_hz:.6g} +/- "
            f"{half_width_hz:.6g} Hz (df={resolution:.6g} Hz)."
        )
    return {
        key: float(np.sum(np.asarray(qpsd[key])[mask]) * resolution)
        for key in ("S0", "S1", "S2", "S3")
    }


def bearing_qpsd_features(
    i1: np.ndarray,
    i2: np.ndarray,
    i3: np.ndarray,
    fs: float,
    *,
    nperseg: int = 512,
    noverlap: int = 300,
    nfft: int | None = None,
    sideband_hz: float = 54.0,
    sideband_half_width_hz: float = 0.5,
) -> tuple[FloatArray, dict[str, Any]]:
    """Extract normalized Stokes features from a three-phase current record."""
    alpha, beta, zero = clarke_concordia_full(i1, i2, i3)
    qpsd = qpsd_stokes(alpha, beta, fs, nperseg, noverlap, nfft=nfft)
    upper = integrate_stokes_band(qpsd, sideband_hz, sideband_half_width_hz)
    lower = integrate_stokes_band(qpsd, 2.0 * 50.0 - sideband_hz, sideband_half_width_hz)
    upper_s0 = max(upper["S0"], np.finfo(float).tiny)
    lower_s0 = max(lower["S0"], np.finfo(float).tiny)
    total_phase_energy = float(
        np.sum(np.asarray(i1) ** 2 + np.asarray(i2) ** 2 + np.asarray(i3) ** 2)
    )
    zero_ratio = float(np.sum(zero * zero) / max(total_phase_energy, np.finfo(float).tiny))
    feature = np.array(
        [
            np.log10(upper_s0),
            upper["S1"] / upper_s0,
            upper["S2"] / upper_s0,
            upper["S3"] / upper_s0,
            np.log10(lower_s0),
            lower["S3"] / lower_s0,
            zero_ratio,
        ],
        dtype=np.float64,
    )
    return feature, qpsd


def concentration_kernel_matrix(n_samples: int, half_bandwidth: float) -> FloatArray:
    r"""Construct the discrete time-limiting / band-limiting sinc kernel.

    ``A[m,n] = 2W sinc(2W(m-n))`` for normalized half-bandwidth ``0 < W < 1/2``.
    Its eigenvalues lie in [0,1], and its trace is ``2 W N`` (up to round-off).
    """
    if not isinstance(n_samples, int) or n_samples < 2:
        raise ValueError("n_samples must be an integer >= 2.")
    if not np.isfinite(half_bandwidth) or not 0.0 < half_bandwidth < 0.5:
        raise ValueError("half_bandwidth must satisfy 0 < W < 0.5.")
    indices = np.arange(n_samples, dtype=np.float64)
    differences = indices[:, None] - indices[None, :]
    return 2.0 * half_bandwidth * np.sinc(2.0 * half_bandwidth * differences)


@dataclass(frozen=True)
class LDAClassifier:
    """Fitted shared-covariance linear discriminant model."""

    classes: FloatArray
    means: FloatArray
    inverse_covariance: FloatArray
    feature_mean: FloatArray
    feature_scale: FloatArray
    log_priors: FloatArray


def fit_lda(
    features: np.ndarray,
    labels: np.ndarray,
    *,
    regularization: float = 1e-3,
) -> LDAClassifier:
    """Fit a numerically regularized, shared-covariance multiclass LDA."""
    x = np.asarray(features, dtype=np.float64)
    y = np.asarray(labels)
    if x.ndim != 2 or x.shape[0] != y.size or x.shape[0] < 3:
        raise ValueError("features must be (n_samples, n_features) and align with labels.")
    if not np.all(np.isfinite(x)):
        raise ValueError("features must be finite.")
    if not np.isfinite(regularization) or regularization <= 0.0:
        raise ValueError("regularization must be positive and finite.")
    classes, inverse, counts = np.unique(y, return_inverse=True, return_counts=True)
    if classes.size < 2 or np.any(counts < 2):
        raise ValueError("LDA requires at least two classes with at least two samples each.")

    feature_mean = np.mean(x, axis=0)
    feature_scale = np.std(x, axis=0, ddof=1)
    feature_scale = np.where(feature_scale > np.finfo(float).eps, feature_scale, 1.0)
    standardized = (x - feature_mean) / feature_scale
    means = np.vstack(
        [np.mean(standardized[inverse == index], axis=0) for index in range(classes.size)]
    )

    residuals = standardized - means[inverse]
    degrees_of_freedom = x.shape[0] - classes.size
    covariance = residuals.T @ residuals / degrees_of_freedom
    scale = max(float(np.trace(covariance) / covariance.shape[0]), 1.0)
    covariance += regularization * scale * np.eye(covariance.shape[0])
    inverse_covariance = np.linalg.pinv(covariance, hermitian=True)
    priors = counts / counts.sum()
    return LDAClassifier(
        classes=classes,
        means=means,
        inverse_covariance=inverse_covariance,
        feature_mean=feature_mean,
        feature_scale=feature_scale,
        log_priors=np.log(priors),
    )


def lda_scores(model: LDAClassifier, features: np.ndarray) -> FloatArray:
    """Return linear discriminant scores (one column per model class)."""
    x = np.asarray(features, dtype=np.float64)
    if x.ndim != 2 or x.shape[1] != model.feature_mean.size:
        raise ValueError("features have an incompatible shape for this LDA model.")
    standardized = (x - model.feature_mean) / model.feature_scale
    projected = standardized @ model.inverse_covariance
    class_quadratic = np.einsum(
        "ij,jk,ik->i", model.means, model.inverse_covariance, model.means
    )
    return projected @ model.means.T - 0.5 * class_quadratic[None, :] + model.log_priors[None, :]


def predict_lda(model: LDAClassifier, features: np.ndarray) -> FloatArray:
    """Predict class labels with the fitted LDA model."""
    return model.classes[np.argmax(lda_scores(model, features), axis=1)]


def lda_probabilities(model: LDAClassifier, features: np.ndarray) -> FloatArray:
    """Convert discriminant scores to stable softmax scores for ROC calculations."""
    scores = lda_scores(model, features)
    scores -= np.max(scores, axis=1, keepdims=True)
    exponentials = np.exp(scores)
    return exponentials / np.sum(exponentials, axis=1, keepdims=True)


def confusion_matrix(
    truth: np.ndarray, predicted: np.ndarray, classes: np.ndarray | None = None
) -> FloatArray:
    """Compute a confusion matrix without a scikit-learn dependency."""
    y_true = np.asarray(truth)
    y_pred = np.asarray(predicted)
    if y_true.shape != y_pred.shape or y_true.ndim != 1:
        raise ValueError("truth and predicted must be aligned one-dimensional arrays.")
    labels = np.unique(np.concatenate((y_true, y_pred))) if classes is None else np.asarray(classes)
    lookup = {label: index for index, label in enumerate(labels.tolist())}
    result = np.zeros((labels.size, labels.size), dtype=np.int64)
    for actual, estimate in zip(y_true, y_pred, strict=True):
        result[lookup[actual], lookup[estimate]] += 1
    return result


def roc_curve_binary(
    labels: np.ndarray, scores: np.ndarray
) -> tuple[FloatArray, FloatArray, float]:
    """Compute binary ROC coordinates and trapezoidal AUC (positive label is 1)."""
    y = np.asarray(labels, dtype=np.int8)
    score = np.asarray(scores, dtype=np.float64)
    if y.ndim != 1 or score.shape != y.shape or not np.all(np.isfinite(score)):
        raise ValueError("labels and finite scores must be aligned one-dimensional arrays.")
    positives = int(np.sum(y == 1))
    negatives = int(np.sum(y == 0))
    if positives == 0 or negatives == 0 or np.any((y != 0) & (y != 1)):
        raise ValueError("ROC requires at least one positive and one negative sample.")
    order = np.argsort(-score, kind="mergesort")
    sorted_y = y[order]
    sorted_score = score[order]
    boundaries = np.r_[np.flatnonzero(np.diff(sorted_score)), y.size - 1]
    true_positive = np.cumsum(sorted_y)[boundaries]
    false_positive = 1 + boundaries - true_positive
    tpr = np.r_[0.0, true_positive / positives]
    fpr = np.r_[0.0, false_positive / negatives]
    auc = float(np.sum(0.5 * (tpr[:-1] + tpr[1:]) * np.diff(fpr)))
    return fpr, tpr, auc


def macro_ovr_roc(
    truth: np.ndarray, probabilities: np.ndarray, classes: np.ndarray
) -> dict[str, Any]:
    """Build a macro one-vs-rest ROC curve from multiclass probabilities."""
    y = np.asarray(truth)
    proba = np.asarray(probabilities, dtype=np.float64)
    if proba.shape != (y.size, classes.size):
        raise ValueError("probabilities shape must be (n_samples, n_classes).")
    grid = np.linspace(0.0, 1.0, 101)
    curves: list[FloatArray] = []
    aucs: list[float] = []
    for index, label in enumerate(classes):
        binary = (y == label).astype(np.int8)
        fpr, tpr, auc = roc_curve_binary(binary, proba[:, index])
        curves.append(np.interp(grid, fpr, tpr))
        aucs.append(auc)
    mean_tpr = np.mean(np.vstack(curves), axis=0)
    return {
        "fpr": grid,
        "tpr": mean_tpr,
        "auc": float(np.mean(aucs)),
        "per_class_auc": np.asarray(aucs),
    }


def _synthetic_three_phase_record(
    severity_index: int,
    replicate: int,
    *,
    fs: float,
    n_samples: int,
    rng: np.random.Generator,
) -> tuple[FloatArray, FloatArray, FloatArray]:
    """Generate one explicitly synthetic three-phase record (S1, not paper data)."""
    time = np.arange(n_samples, dtype=np.float64) / fs
    severity = 0.006 * severity_index / 11.0
    severity *= 1.0 + rng.normal(0.0, 0.025)
    initial_phase = rng.uniform(-np.pi, np.pi)
    modulation_phase = rng.uniform(-np.pi, np.pi)
    carrier_phase = 2.0 * np.pi * 50.0 * time + initial_phase
    modulation = severity * np.sin(2.0 * np.pi * 4.0 * time + modulation_phase)
    space_vector = np.exp(1j * carrier_phase) * np.exp(1j * modulation)
    alpha = space_vector.real
    beta = space_vector.imag
    phases = inverse_clarke_concordia(alpha, beta)

    imbalance = rng.normal(0.0, 0.006, size=3)
    phase_noise = rng.normal(0.0, 0.0025, size=(3, n_samples))
    noisy_phases = tuple(
        (1.0 + imbalance[index]) * phases[index] + phase_noise[index]
        for index in range(3)
    )
    return noisy_phases  # type: ignore[return-value]


def synthetic_bearing_diagnostic(
    *,
    n_per_class: int = 6,
    fs: float = 200.0,
    n_samples: int = 2048,
    nperseg: int = 512,
    noverlap: int = 300,
    seed: int = 42,
) -> dict[str, Any]:
    """Run a reproducible S1 bearing-severity LDA demonstration.

    This 12-class synthetic benchmark is intentionally distinct from the 1,200
    signals and reported classification rates of Egole Rikam et al. (2022).
    """
    if not isinstance(n_per_class, int) or n_per_class < 4:
        raise ValueError("n_per_class must be an integer >= 4 for stratified train/test splits.")
    rng = np.random.default_rng(seed)
    features: list[FloatArray] = []
    labels: list[int] = []
    for severity_index in range(12):
        for replicate in range(n_per_class):
            currents = _synthetic_three_phase_record(
                severity_index,
                replicate,
                fs=fs,
                n_samples=n_samples,
                rng=rng,
            )
            feature, _qpsd = bearing_qpsd_features(
                *currents,
                fs,
                nperseg=nperseg,
                noverlap=noverlap,
            )
            features.append(feature)
            labels.append(severity_index)

    x = np.vstack(features)
    y = np.asarray(labels, dtype=np.int64)
    train_indices: list[int] = []
    test_indices: list[int] = []
    for label in np.unique(y):
        indices = np.flatnonzero(y == label)
        rng.shuffle(indices)
        split = max(2, int(np.floor(0.7 * indices.size)))
        train_indices.extend(indices[:split].tolist())
        test_indices.extend(indices[split:].tolist())
    train = np.asarray(train_indices, dtype=np.int64)
    test = np.asarray(test_indices, dtype=np.int64)

    model = fit_lda(x[train], y[train], regularization=2e-2)
    prediction = predict_lda(model, x[test])
    probabilities = lda_probabilities(model, x[test])
    matrix = confusion_matrix(y[test], prediction, classes=model.classes)
    roc = macro_ovr_roc(y[test], probabilities, model.classes)
    accuracy = float(np.mean(prediction == y[test]))
    return {
        "evidence_class": "S1",
        "description": "synthetic three-phase phase-modulation benchmark; not source measurements",
        "features": x,
        "labels": y,
        "train_indices": train,
        "test_indices": test,
        "predicted": prediction,
        "classes": model.classes,
        "confusion_matrix": matrix,
        "accuracy": accuracy,
        "macro_ovr_auc": roc["auc"],
        "roc": roc,
        "n_signals": int(y.size),
        "n_classes": int(model.classes.size),
        "fs_hz": fs,
        "n_samples": n_samples,
        "nperseg": nperseg,
        "noverlap": noverlap,
        "seed": seed,
    }


def concentration_eigen_summary(
    n_samples: int = 32, half_bandwidth: float = 0.125
) -> dict[str, Any]:
    """Return the leading concentration eigenpair and trace for Scene 6's handoff."""
    matrix = concentration_kernel_matrix(n_samples, half_bandwidth)
    values, vectors = np.linalg.eigh(matrix)
    order = np.argsort(values)[::-1]
    values = values[order]
    vectors = vectors[:, order]
    return {
        "matrix": matrix,
        "eigenvalues": values,
        "leading_eigenvector": vectors[:, 0],
        "leading_eigenvalue": float(values[0]),
        "trace": float(np.trace(matrix)),
        "trace_target_2NW": float(2.0 * n_samples * half_bandwidth),
        "n_samples": n_samples,
        "half_bandwidth": half_bandwidth,
    }