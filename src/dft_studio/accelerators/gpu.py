"""Strict PyTorch device management.

Production defaults to CUDA and fails closed when CUDA is unavailable. CPU is an
explicit opt-in for CI, deterministic reference tests, and non-GPU machines:
set DFT_STUDIO_DEVICE=cpu before importing numerical modules.
"""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Any

_TORCH_IMPORT_ERROR: BaseException | None = None


@lru_cache(maxsize=1)
def get_torch():
    """Import and cache PyTorch lazily so non-numerical CLI paths stay lightweight."""
    global _TORCH_IMPORT_ERROR
    try:
        import torch
    except Exception as exc:  # pragma: no cover - depends on local installation
        _TORCH_IMPORT_ERROR = exc
        raise RuntimeError(
            "DFT-STUDIO numerical acceleration requires PyTorch. Install the "
            "project GPU runtime from requirements/gpu-cu128.txt."
        ) from exc
    return torch


def get_device():
    """Return the explicitly selected compute device; CUDA is the default."""
    torch = get_torch()
    requested = os.environ.get("DFT_STUDIO_DEVICE", "cuda").strip().lower()
    if requested == "cpu":
        return torch.device("cpu")
    if requested != "cuda":
        raise ValueError(
            "DFT_STUDIO_DEVICE must be 'cuda' or 'cpu'; "
            f"received {requested!r}."
        )
    if not torch.cuda.is_available():
        raise RuntimeError(
            "DFT-STUDIO is configured for CUDA, but torch.cuda.is_available() "
            "is False. Check the NVIDIA driver, CUDA-enabled PyTorch wheel and "
            "GPU visibility. Set DFT_STUDIO_DEVICE=cpu only for an intentional "
            "CPU reference/CI run; production does not silently fall back."
        )
    return torch.device("cuda")


def to_numpy(value: Any):
    """Synchronize a tensor and transfer it to host memory for NumPy/Manim APIs."""
    torch = get_torch()
    if isinstance(value, torch.Tensor):
        return value.detach().cpu().numpy()
    return value


def cuda_report() -> dict[str, object]:
    """Return auditable device and runtime information."""
    torch = get_torch()
    selected = get_device()
    report: dict[str, object] = {
        "requested_device": os.environ.get("DFT_STUDIO_DEVICE", "cuda"),
        "selected_device": str(selected),
        "torch_version": torch.__version__,
        "cuda_build": torch.version.cuda,
        "cuda_available": bool(torch.cuda.is_available()),
    }
    if selected.type == "cuda":
        index = torch.cuda.current_device()
        properties = torch.cuda.get_device_properties(index)
        report.update(
            {
                "cuda_device_index": index,
                "cuda_device_name": properties.name,
                "cuda_compute_capability": f"{properties.major}.{properties.minor}",
                "cuda_total_memory_bytes": properties.total_memory,
            }
        )
    return report


def synchronize() -> None:
    """Synchronize CUDA work before timing or reading memory-backed results."""
    torch = get_torch()
    device = get_device()
    if device.type == "cuda":
        torch.cuda.synchronize(device)


def clear_cuda_cache() -> None:
    """Release unused CUDA allocator blocks without touching live tensors."""
    torch = get_torch()
    device = get_device()
    if device.type == "cuda":
        torch.cuda.empty_cache()
