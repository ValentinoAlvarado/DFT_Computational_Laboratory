from __future__ import annotations

import pytest
import torch

from dft_studio.accelerators.gpu import cuda_report, get_device


def test_cuda_is_the_production_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DFT_STUDIO_DEVICE", raising=False)
    if torch.cuda.is_available():
        assert get_device().type == "cuda"
    else:
        with pytest.raises(RuntimeError, match="does not silently fall back"):
            get_device()


def test_cpu_requires_explicit_opt_in(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DFT_STUDIO_DEVICE", "cpu")
    assert get_device().type == "cpu"


def test_invalid_device_configuration_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DFT_STUDIO_DEVICE", "automatic")
    with pytest.raises(ValueError, match="must be 'cuda' or 'cpu'"):
        get_device()


def test_cuda_report_contains_runtime_fields(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DFT_STUDIO_DEVICE", "cpu")
    report = cuda_report()
    assert report["selected_device"] == "cpu"
    assert "torch_version" in report
    assert "cuda_available" in report
