"""Diagnose the exact Python modules required by the DFT-STUDIO renderer.

All exceptions are printed to stdout so Windows PowerShell 5.1 does not turn
native stderr into a terminating NativeCommandError before the caller can
inspect the process exit code.
"""

from __future__ import annotations

import importlib
import importlib.metadata
import platform
import sys
import traceback

MODULES = (
    "numpy",
    "scipy",
    "matplotlib",
    "sympy",
    "contourpy",
    "cairo",
    "manimpango",
    "moderngl",
    "moderngl_window",
    "torch",
    "manim",
)


def main() -> int:
    print(f"Python executable: {sys.executable}")
    print(f"Python version: {sys.version.replace(chr(10), ' ')}")
    print(f"Platform: {platform.platform()}")
    failed = False

    for module_name in MODULES:
        try:
            module = importlib.import_module(module_name)
        except BaseException as exc:
            failed = True
            print(f"[FAIL] import {module_name}: {type(exc).__name__}: {exc}")
            traceback.print_exc(file=sys.stdout)
            continue

        distribution_version = "unknown"
        try:
            distribution_version = importlib.metadata.version(
                "Pillow" if module_name == "PIL" else module_name
            )
        except importlib.metadata.PackageNotFoundError:
            distribution_version = str(getattr(module, "__version__", "unknown"))
        print(f"[PASS] import {module_name}: {distribution_version}")

    if not failed:
        try:
            from dft_studio.accelerators.gpu import cuda_report

            report = cuda_report()
            print(f"[PASS] numerical compute device: {report}")
        except BaseException as exc:
            failed = True
            print(f"[FAIL] configured numerical compute device: {type(exc).__name__}: {exc}")
            traceback.print_exc(file=sys.stdout)

    if not failed:
        try:
            from manim import Surface, ThreeDAxes, ThreeDScene

            _ = (Surface, ThreeDAxes, ThreeDScene)
            print("[PASS] Manim 3D primitives: Surface, ThreeDAxes, ThreeDScene")
        except BaseException as exc:
            failed = True
            print(f"[FAIL] Manim 3D primitives: {type(exc).__name__}: {exc}")
            traceback.print_exc(file=sys.stdout)

    if failed:
        print("[RESULT] Python renderer environment: FAIL")
        return 1

    print("[RESULT] Python renderer environment: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
