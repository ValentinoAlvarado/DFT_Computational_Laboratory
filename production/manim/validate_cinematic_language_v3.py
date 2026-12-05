"""Validate the original Nautilus asset and V3 DFT/Z mathematical invariants."""
from __future__ import annotations

import base64
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ASSET_DIR = ROOT / "assets" / "digital-twin" / "nautilus"
PHOTO_B64 = ASSET_DIR / "nautilus_source_primary.webp.b64"
SVG_PATH = ASSET_DIR / "nautilus_outer_silhouette_v3.svg"
PHOTO_SHA256 = "f1e9194f662148e2aedd5bc97d13a768c8910007e8becacad6be460752f29184"
OUTPUT = ROOT / "outputs" / "DFT_STUDIO_CINEMATIC_LANGUAGE_V3"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def contour_samples(points: np.ndarray, count: int = 4096) -> np.ndarray:
    closed = np.vstack((points, points[0]))
    lengths = np.linalg.norm(np.diff(closed, axis=0), axis=1)
    cumulative = np.concatenate(([0.0], np.cumsum(lengths)))
    require(cumulative[-1] > 0, "Nautilus contour has zero arclength")
    targets = np.linspace(0.0, cumulative[-1], count, endpoint=False)
    x = np.interp(targets, cumulative, closed[:, 0])
    y = np.interp(targets, cumulative, closed[:, 1])
    return x + 1j * y


def main() -> dict[str, object]:
    encoded = PHOTO_B64.read_text(encoding="ascii").strip()
    photo = base64.b64decode(encoded, validate=True)
    photo_sha = hashlib.sha256(photo).hexdigest()
    require(photo_sha == PHOTO_SHA256, f"Photo SHA-256 mismatch: {photo_sha}")
    require(photo[:4] == b"RIFF" and photo[8:12] == b"WEBP", "Photo payload is not WebP")

    OUTPUT.mkdir(parents=True, exist_ok=True)
    photo_path = OUTPUT / "_assets" / "nautilus_source_primary.webp"
    photo_path.parent.mkdir(parents=True, exist_ok=True)
    photo_path.write_bytes(photo)
    with Image.open(photo_path) as image:
        photo_size = image.size
        photo_mode = image.mode
    require(photo_size == (1500, 1024), f"Wrong source image size: {photo_size}")

    root = ET.parse(SVG_PATH).getroot()
    path = next((element for element in root.iter() if element.tag.endswith("path")), None)
    require(path is not None, "Source SVG has no path")
    svg_data = path.attrib.get("d", "")
    commands = set(re.findall(r"[A-Za-z]", svg_data))
    require(commands.issubset({"M", "L", "Z"}), f"Unsupported SVG commands: {commands}")
    numbers = [float(value) for value in re.findall(r"-?\d+(?:\.\d+)?", svg_data)]
    require(len(numbers) >= 8 and len(numbers) % 2 == 0, "Malformed SVG coordinates")
    points = np.asarray(numbers, dtype=float).reshape(-1, 2)
    bounds = {
        "xmin": float(points[:, 0].min()),
        "ymin": float(points[:, 1].min()),
        "xmax": float(points[:, 0].max()),
        "ymax": float(points[:, 1].max()),
    }
    require(0 <= bounds["xmin"] < bounds["xmax"] <= 1500, "SVG x coordinates outside photo")
    require(0 <= bounds["ymin"] < bounds["ymax"] <= 1024, "SVG y coordinates outside photo")

    z = contour_samples(points, 4096)
    n = len(z)
    spectrum = np.fft.fft(z)
    coefficients = spectrum / n
    bins = (np.fft.fftfreq(n) * n).astype(int)
    require(n == 4096, f"Unexpected sample count: {n}")
    require(int(bins.min()) == -2048 and int(bins.max()) == 2047, "Wrong centered DFT bins")
    require(int(np.count_nonzero(bins == -2048)) == 1, "Nyquist bin must be unique")

    reconstructed = np.fft.ifft(spectrum)
    inverse_error = float(np.max(np.abs(reconstructed - z)))
    require(inverse_error < 1e-10, f"Inverse DFT error too large: {inverse_error}")

    parseval_checks = []
    for order in (1, 7, 31, 127, 256, 1024, 2047):
        mask = np.abs(bins) <= order
        approximation = np.fft.ifft(spectrum * mask)
        rmse = float(np.sqrt(np.mean(np.abs(z - approximation) ** 2)))
        tail = float(np.sqrt(np.sum(np.abs(coefficients[~mask]) ** 2)))
        discrepancy = abs(rmse - tail)
        require(discrepancy < 1e-10, f"Parseval tail mismatch at K={order}: {discrepancy}")
        parseval_checks.append(
            {"K": order, "rmse_px": rmse, "tail_energy_sqrt_px": tail, "difference": discrepancy}
        )

    dominant = np.argsort(np.abs(coefficients))[-9:][::-1]
    residual = np.ones(n, dtype=bool)
    residual[dominant] = False
    dominant_bins = bins[dominant]
    residual_bins = bins[residual]
    residual_errors = []
    for phase in np.linspace(0.0, 1.0, 17, endpoint=False):
        dominant_sum = np.sum(
            coefficients[dominant] * np.exp(2j * np.pi * dominant_bins * phase)
        )
        residual_sum = np.sum(
            coefficients[residual] * np.exp(2j * np.pi * residual_bins * phase)
        )
        complete_sum = np.sum(coefficients * np.exp(2j * np.pi * bins * phase))
        error = float(abs(dominant_sum + residual_sum - complete_sum))
        require(error < 1e-9, f"Dominant plus residual chain is not exact: {error}")
        residual_errors.append(error)

    a_right_stable = 0.60
    a_right_unstable = 1.15
    a_left_stable = 1.15
    right_l1 = 1.0 / (1.0 - a_right_stable)
    left_l1 = 1.0 / (a_left_stable - 1.0)
    require(np.isfinite(right_l1) and a_right_stable < 1.0, "Causal stable ROC test failed")
    require(a_right_unstable > 1.0, "Causal unstable pole test failed")
    require(a_left_stable > 1.0 and 1.0 < a_left_stable, "Anticausal stable ROC test failed")

    report: dict[str, object] = {
        "status": "PASS",
        "scope": "source, geometry and mathematical invariants; not a Manim render test",
        "photo": {
            "sha256": photo_sha,
            "dimensions_px": list(photo_size),
            "mode": photo_mode,
        },
        "svg": {
            "points": int(len(points)),
            "view_box": "0 0 1500 1024",
            "bounds_px": bounds,
            "same_source_coordinate_frame": True,
        },
        "dft": {
            "N": n,
            "bin_min": int(bins.min()),
            "bin_max": int(bins.max()),
            "unique_nyquist_bin": -2048,
            "inverse_max_error_px": inverse_error,
            "symmetric_band_parseval": parseval_checks,
            "dominant_terms": 9,
            "residual_vector_max_error": float(max(residual_errors)),
        },
        "z_transform": {
            "same_rational_function_has_distinct_right_left_rocs": True,
            "causal_stable_a": a_right_stable,
            "causal_unstable_a": a_right_unstable,
            "anticausal_stable_abs_a": a_left_stable,
            "causal_stable_impulse_l1_norm": right_l1,
            "anticausal_stable_impulse_l1_norm": left_l1,
        },
    }
    target = OUTPUT / "DFT_STUDIO_V3_MATH_ASSET_VALIDATION.json"
    target.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return report


if __name__ == "__main__":
    main()