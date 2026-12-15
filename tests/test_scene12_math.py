from __future__ import annotations

import numpy as np
import pytest

from dft_studio.experiments.scene_12_pdes_metamaterials_graphs import (
    SCENE_DURATION_SECONDS,
    SCENE_FRAME_COUNT,
    SCENE_FRAME_RATE,
    SHOT_DURATIONS,
    drude_response,
    evanescent_wave_numbers,
    fractional_lattice_diffusion,
    gabor_uncertainty_product,
    nlse_bright_soliton,
    nlse_mass,
    real_surface_wave_number,
    rosette_directed_graph_ght,
    tdse_propagate,
    transparency_inventory,
    variable_mass_hamiltonian,
    von_neumann_spectral_radius,
    von_neumann_threshold,
)


def test_exact_timeline():
    assert sum(SHOT_DURATIONS) == SCENE_DURATION_SECONDS == 225
    assert SCENE_FRAME_COUNT == SCENE_DURATION_SECONDS * SCENE_FRAME_RATE == 13500


def test_von_neumann_threshold_and_boundary():
    xi = np.linspace(-np.pi, np.pi, 1001)
    assert von_neumann_threshold(25) == pytest.approx(0.24)
    assert np.max(von_neumann_spectral_radius(xi, 25, 0.24)) <= 1 + 1e-12
    assert np.max(von_neumann_spectral_radius(xi, 25, 0.239)) == pytest.approx(
        1.1350312313, rel=1e-9
    )


def test_graph_cycle_cover_and_real_phase_operator():
    bad = rosette_directed_graph_ght(add_cycle_edges=False)
    good = rosette_directed_graph_ght()
    assert np.linalg.matrix_rank(bad.adjacency_after) < bad.adjacency_after.shape[0]
    assert not np.isfinite(bad.condition_number)
    assert good.added_cycle_edges == 20
    assert np.linalg.matrix_rank(good.adjacency_after) == good.adjacency_after.shape[0]
    assert np.allclose(
        good.eigenvectors @ np.diag(good.eigenvalues) @ np.linalg.inv(good.eigenvectors),
        good.adjacency_after,
    )
    assert np.allclose(good.hilbert_signal, good.hilbert_operator @ good.signal)
    assert np.isrealobj(good.hilbert_operator)


def test_surface_and_evanescent_roots():
    w, h, g = 2.0, 18.0, 9.81
    k = real_surface_wave_number(w, h, g)
    kap = evanescent_wave_numbers(w, h, 6, g)
    assert g * k * np.tanh(k * h) == pytest.approx(w * w, rel=1e-11)
    assert np.allclose(-g * kap * np.tan(kap * h), w * w, rtol=1e-10)
    assert np.all((kap > (np.arange(6) + 0.5) * np.pi / h) & (kap < (np.arange(6) + 1) * np.pi / h))


def test_variable_mass_tdse_is_hermitian_and_unitary():
    x = np.linspace(-5, 5, 80)
    dx = x[1] - x[0]
    h = variable_mass_hamiltonian(1 + 0.25 * np.exp(-x * x), 0.1 * x * x, dx)
    psi = np.exp(-x * x / 2).astype(complex)
    states = tdse_propagate(h, psi, np.linspace(0, 2, 11))
    assert np.allclose(h, h.T)
    assert np.allclose(np.linalg.norm(states, axis=1), np.linalg.norm(psi), rtol=1e-11)


def test_fractional_diffusion_conserves_mass_and_smooths():
    u = np.zeros(128)
    u[64] = 1
    states = fractional_lattice_diffusion(u, [0, 0.2, 1], alpha=1.5)
    assert np.allclose(states.sum(axis=1), 1, atol=1e-12)
    assert states[-1, 64] < states[0, 64]


def test_nlse_and_drude_models():
    x = np.linspace(-18, 18, 8001)
    assert nlse_mass(x, nlse_bright_soliton(x, 1.7, 1.2)) == pytest.approx(
        nlse_mass(x, nlse_bright_soliton(x, 0, 1.2)), rel=1e-12
    )
    eps = drude_response(np.linspace(0.2, 3, 100), np.sqrt(2), 0.02)
    assert np.isfinite(eps).all() and np.min(eps.real) < -1


def test_gabor_and_inventory():
    assert gabor_uncertainty_product(0.25) == pytest.approx(0.5)
    inv = transparency_inventory()
    assert inv["pdfs"] + inv["nautilus_images"] == inv["documentary_and_visual_files"] == 61
    assert (
        inv["documentary_and_visual_files"] + inv["code_repositories"]
        == inv["total_resources"]
        == 62
    )
    assert len(inv["corpus_gaps"]) == 3
