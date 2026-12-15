"""Reproducible numerical models for Scene 12; Manim is presentation-only."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

SCENE_DURATION_SECONDS = 225.0
SCENE_FRAME_RATE = 60
SCENE_FRAME_COUNT = 13_500
SHOT_DURATIONS = (44.0, 42.0, 42.0, 48.0, 49.0)


def _finite(x, name):
    a = np.asarray(x, dtype=float)
    if not np.all(np.isfinite(a)):
        raise ValueError(f"{name} must be finite")
    return a


def nlse_bright_soliton(x, t, amplitude=1.0, x0=0.0):
    """Exact bright soliton for i*u_t + 0.5*u_xx + |u|²u = 0."""
    x = _finite(x, "x")
    if amplitude <= 0 or not np.isfinite(amplitude + t + x0):
        raise ValueError("invalid soliton parameters")
    return amplitude / np.cosh(amplitude * (x - x0)) * np.exp(0.5j * amplitude**2 * t)


def nlse_mass(x, u):
    x, u = _finite(x, "x"), np.asarray(u, dtype=complex)
    return float(np.trapezoid(np.abs(u) ** 2, x))


def variable_mass_hamiltonian(mass, potential, dx):
    """Hermitian finite-volume discretisation of -1/2 d(m^-1 dψ/dx)/dx + Vψ."""
    m, v = _finite(mass, "mass"), _finite(potential, "potential")
    if m.ndim != 1 or v.shape != m.shape or np.any(m <= 0) or dx <= 0:
        raise ValueError("mass, potential and dx are inconsistent")
    inv_face = 2.0 / (m[:-1] + m[1:])
    n = len(m)
    h = np.zeros((n, n), dtype=float)
    coeff = 0.5 * inv_face / dx**2
    for i, c in enumerate(coeff):
        h[i, i] += c
        h[i + 1, i + 1] += c
        h[i, i + 1] -= c
        h[i + 1, i] -= c
    h[np.diag_indices(n)] += v
    return h


def tdse_propagate(hamiltonian, psi0, times, hbar=1.0):
    h, psi, t = np.asarray(hamiltonian, float), np.asarray(psi0, complex), _finite(times, "times")
    if h.shape != (psi.size, psi.size) or not np.allclose(h, h.T, atol=1e-12) or hbar <= 0:
        raise ValueError("Hamiltonian must be real symmetric and dimensionally consistent")
    values, vectors = np.linalg.eigh(h)
    coeff = vectors.T.conj() @ psi
    return np.stack([vectors @ (np.exp(-1j * values * tau / hbar) * coeff) for tau in t])


def fractional_lattice_diffusion(initial, times, alpha=1.5, diffusivity=1.0):
    u0, t = _finite(initial, "initial"), _finite(times, "times")
    if u0.ndim != 1 or alpha <= 0 or not 0 < alpha <= 2 or diffusivity < 0 or np.any(t < 0):
        raise ValueError("invalid periodic fractional-diffusion parameters")
    theta = 2 * np.pi * np.fft.fftfreq(u0.size)
    symbol = (4 * np.sin(theta / 2) ** 2) ** (alpha / 2)
    uhat = np.fft.fft(u0)
    return np.stack([np.fft.ifft(uhat * np.exp(-diffusivity * tau * symbol)).real for tau in t])


def drude_response(omega, plasma_frequency, damping=0.0, high_frequency_limit=1.0):
    w = _finite(omega, "omega")
    if plasma_frequency <= 0 or damping < 0 or high_frequency_limit <= 0:
        raise ValueError("invalid Drude parameters")
    denominator = w**2 + 1j * damping * w
    if np.any(np.abs(denominator) < 1e-14):
        raise ValueError("Drude response is singular at zero frequency")
    return high_frequency_limit - plasma_frequency**2 / denominator


def von_neumann_amplification_matrix(xi, gamma, sigma):
    """Modal matrix for scheme (13): G=[[A,-1],[1,0]]."""
    x = _finite(xi, "xi")
    if gamma <= 0 or not np.isfinite(gamma + sigma):
        raise ValueError("gamma must be positive and parameters finite")
    s2 = np.sin(x / 2) ** 2
    den = 1 + 4 * sigma * gamma * s2
    if np.any(np.abs(den) < 1e-14):
        raise ValueError("singular amplification symbol")
    a = (2 - 4 * gamma * (1 - 2 * sigma) * s2) / den
    g = np.zeros((*x.shape, 2, 2), dtype=complex)
    g[..., 0, 0], g[..., 0, 1], g[..., 1, 0] = a, -1, 1
    return g


def von_neumann_spectral_radius(xi, gamma, sigma):
    return np.max(
        np.abs(np.linalg.eigvals(von_neumann_amplification_matrix(xi, gamma, sigma))), axis=-1
    )


def von_neumann_threshold(gamma):
    if gamma <= 0 or not np.isfinite(gamma):
        raise ValueError("gamma must be positive")
    return 0.25 - 1.0 / (4.0 * gamma)


def real_surface_wave_number(omega, depth, gravity=9.81):
    if min(omega, depth, gravity) <= 0:
        raise ValueError("positive omega, depth and gravity required")
    target = omega**2
    lo, hi = 0.0, max(target / gravity, 1 / depth)
    while gravity * hi * np.tanh(hi * depth) < target:
        hi *= 2
    for _ in range(100):
        mid = (lo + hi) / 2
        if gravity * mid * np.tanh(mid * depth) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def evanescent_wave_numbers(omega, depth, count, gravity=9.81):
    """Positive κ roots of ω²=-gκtan(κh), one in each stated interval."""
    if min(omega, depth, gravity, count) <= 0:
        raise ValueError("positive arguments required")
    roots = []
    for n in range(count):
        left = (n + 0.5) * np.pi / depth
        right = (n + 1.0) * np.pi / depth
        lo, hi = left + 1e-10 / depth, right - 1e-10 / depth

        def residual(kappa):
            return -gravity * kappa * np.tan(kappa * depth) - omega**2

        for _ in range(100):
            mid = (lo + hi) / 2
            if residual(mid) > 0:
                lo = mid
            else:
                hi = mid
        roots.append((lo + hi) / 2)
    return np.asarray(roots)


@dataclass(frozen=True)
class RosetteGraphResult:
    adjacency_before: NDArray
    adjacency_after: NDArray
    eigenvalues: NDArray
    eigenvectors: NDArray
    hilbert_operator: NDArray
    signal: NDArray
    hilbert_signal: NDArray
    analytic_signal: NDArray
    condition_number: float
    original_edge_count: int
    added_cycle_edges: int


def rosette_directed_graph_ght(n_fans=20, fan_len=20, add_cycle_edges=True):
    """Controlled S1 Jordan-chain/cycle-cover model; not the Midtown dataset."""
    if n_fans < 2 or fan_len < 3:
        raise ValueError("n_fans>=2 and fan_len>=3 required")
    central = n_fans
    n = central + n_fans * fan_len
    before = np.zeros((n, n))
    for i in range(central):
        before[(i + 1) % central, i] = 1
    starts = []
    for j in range(n_fans):
        start = central + j * fan_len
        starts.append(start)
        for k in range(fan_len - 1):
            before[start + k + 1, start + k] = 1
    after = before.copy()
    if not add_cycle_edges:
        return RosetteGraphResult(
            before,
            after,
            np.linalg.eigvals(after),
            np.empty((n, 0)),
            np.full((n, n), np.nan),
            np.zeros(n),
            np.full(n, np.nan),
            np.full(n, np.nan + 1j * np.nan),
            float("inf"),
            int(np.count_nonzero(before)),
            0,
        )
    for start in starts:
        after[start, start + fan_len - 1] = 1
    values, vectors = np.linalg.eig(after.astype(complex))
    inv = np.linalg.inv(vectors)
    signal = np.zeros(n)
    signal[:central] = np.cos(4 * np.pi * np.arange(central) / central + 0.17)
    for start in starts:
        signal[start : start + fan_len] = np.cos(6 * np.pi * np.arange(fan_len) / fan_len + 0.31)
    sign = np.where(np.abs(values.imag) > 1e-10, np.sign(values.imag), 0)
    hdiag = -1j * sign
    hcomplex = vectors @ np.diag(hdiag) @ inv
    qcomplex = vectors @ (hdiag * (inv @ signal))
    if max(np.max(np.abs(hcomplex.imag)), np.max(np.abs(qcomplex.imag))) > 1e-8:
        raise ArithmeticError("GHT operator is not real-valued")
    h = hcomplex.real
    q = qcomplex.real
    return RosetteGraphResult(
        before,
        after,
        values,
        vectors,
        h,
        signal,
        q,
        signal + 1j * q,
        float(np.linalg.cond(vectors)),
        int(np.count_nonzero(before)),
        n_fans,
    )


def gabor_uncertainty_product(time_scale):
    if time_scale <= 0 or not np.isfinite(time_scale):
        raise ValueError("time scale must be positive")
    return 0.5


def transparency_inventory():
    return {
        "pdfs": 57,
        "nautilus_images": 4,
        "code_repositories": 1,
        "documentary_and_visual_files": 61,
        "total_resources": 62,
        "corpus_gaps": (
            "heat-equation derivation (1807/1822)",
            "elementary Z-transform tables",
            "primary Gabor-Heisenberg derivation",
        ),
    }


def orbital_representations():
    return (
        "Fourier series",
        "Continuous FT + residues",
        "DFT / FFT",
        "Complex epicycles",
        "STFT / time-frequency",
        "Z-transform / graph spectra",
    )
