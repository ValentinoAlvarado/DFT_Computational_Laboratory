"""Regression tests for cinematic sonification and the synchronized camera insert."""

from __future__ import annotations

import importlib.util
import json
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]


def load_script(name: str, relative_path: str):
    """Load a standalone production script without turning scripts into a package."""
    path = ROOT / relative_path
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load production script: {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def test_all_scene_sonifications_are_finite_stereo_signals() -> None:
    """Each mathematical chapter produces a finite, bounded stereo signal."""
    sonifier = load_script(
        "fourier_z_discovery_sonifier_test",
        "scripts/cinema/sonify_fourier_z_discovery.py",
    )
    times = np.linspace(0.0, 1.0, 2048, endpoint=False)
    for scene_index in range(1, 13):
        scene_id = f"S{scene_index:02d}"
        left, right = sonifier.scene_signal(scene_id, times, 1.0)
        assert left.shape == times.shape
        assert right.shape == times.shape
        assert np.isfinite(left).all()
        assert np.isfinite(right).all()
        assert np.max(np.abs(left)) < 1.0
        assert np.max(np.abs(right)) < 1.0


def test_preview_score_duration_and_pcm_format(tmp_path: Path) -> None:
    """The generated stereo score follows the same preview duration scale."""
    sonifier = load_script(
        "fourier_z_discovery_sonifier_duration_test",
        "scripts/cinema/sonify_fourier_z_discovery.py",
    )
    manifest = {
        "render_profiles": {
            "preview": {"duration_scale": 0.1},
            "production": {"duration_scale": 1.0},
        },
        "scenes": [
            {"id": f"S{index:02d}", "duration_seconds": 1}
            for index in range(1, 13)
        ],
    }
    manifest_path = tmp_path / "manifest.json"
    audio_path = tmp_path / "score.wav"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    report = sonifier.write_score(manifest_path, audio_path, preview=True)
    assert report["duration_seconds"] == 1.2
    with wave.open(str(audio_path), "rb") as audio_file:
        assert audio_file.getnchannels() == 2
        assert audio_file.getsampwidth() == 2
        assert audio_file.getframerate() == 48_000
        assert audio_file.getnframes() == round(1.2 * 48_000)


def test_assembler_accepts_repeated_scene_paths_and_camera_insert(
    monkeypatch,
) -> None:
    """PowerShell passes every scene as a separate --video argument."""
    assembler = load_script(
        "fourier_z_discovery_assembler_cli_test",
        "scripts/cinema/assemble_fourier_z_discovery.py",
    )
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "assemble_fourier_z_discovery.py",
            "--manifest",
            "manifest.json",
            "--output-dir",
            "output",
            "--expected-width",
            "1280",
            "--expected-height",
            "720",
            "--expected-fps",
            "24",
            "--camera-insert",
            "camera.mp4",
            "--video",
            "S01NautilusContour.mp4",
            "--video",
            "S06DFTButterflies.mp4",
        ],
    )
    args = assembler.parse_args()
    assert len(args.videos) == 2
    assert args.camera_insert == Path("camera.mp4")
    assert args.camera_insert_start == 159.45
    assert args.camera_insert_duration == 17.0


def test_dft_scene_declares_unitary_theorems_and_time_frequency_lift() -> None:
    """The DFT chapter keeps its mathematical claims and dimension changes explicit."""
    scene_source = (
        ROOT / "production/manim/scenes/fourier_z_discovery.py"
    ).read_text(encoding="utf-8")
    assert "class S06DFTButterflies(DiscoveryScene)" in scene_source
    assert r"\mathbf U_N^H\mathbf U_N=\mathbf I_N" in scene_source
    assert r"\mathbf U_NT_mx=\mathbf D_m\mathbf U_Nx" in scene_source
    assert r"\mathbf U_N(x\circledast_Ny)" in scene_source
    assert "from scipy.signal import stft" in scene_source
    assert "class S06AuxiliaryCamera(MovingCameraScene)" in scene_source
    assert "Transform(surface, log_surface)" in scene_source
    assert "(t,f,|X|)\\in\\mathbb R^3" in scene_source
