"""Preflight validation for the canonical DFT-STUDIO V3 full-film build."""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "production" / "manim" / "film_v3_shot_catalog.json"
FORMULAS = ROOT / "production" / "manim" / "shot_math_v3.json"
SCENE = ROOT / "production" / "manim" / "scenes" / "full_film_v3.py"
ASSET_SVG = ROOT / "assets" / "digital-twin" / "nautilus" / "nautilus_outer_silhouette_v3.svg"
ASSET_PHOTO = ROOT / "assets" / "digital-twin" / "nautilus" / "nautilus_source_primary.webp.b64"
EXPECTED_IDS = [
    "1.1",
    "1.2",
    "1.3",
    "1.4",
    "2.1",
    "2.2",
    "2.3",
    "3.1",
    "3.2",
    "4.1",
    "4.2",
    "4.3",
    "5.1",
    "5.2",
    "6.1",
    "6.2",
    "6.3",
    "6.4",
    "6.5",
    "7.1",
    "7.2",
    "7.3",
    "7.4",
    "7.5",
    "7.6",
    "8.1",
    "8.2",
    "8.3",
    "8.4",
    "9.1",
    "9.2",
    "9.3",
    "9.4",
    "9.5",
    "10.1",
    "10.2",
    "10.3",
    "10.4",
    "10.5",
    "11.1",
    "11.2",
    "11.3",
    "12.1",
    "12.2",
    "12.3",
]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def main() -> dict:
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    formula_data = json.loads(FORMULAS.read_text(encoding="utf-8"))
    shots = data["shots"]
    ids = [shot["shot_id"] for shot in shots]
    formulas = formula_data["formulas"]
    formula_policy = formula_data.get("validation_policy", {})

    require(
        formula_policy.get("status") == "working_draft_pending_shot_by_shot_source_review",
        "The formula bank must remain explicitly marked as draft until scientific source review.",
    )
    require(ids == EXPECTED_IDS, "Shot IDs/order do not match the 45 explicit screenplay headings.")
    require(len({shot["act_number"] for shot in shots}) == 6, "Expected exactly six acts.")
    require(len({shot["scene_number"] for shot in shots}) == 12, "Expected exactly twelve scenes.")
    require(len(formulas) == 45, "Expected one TeX expression for every shot.")
    require(set(formulas) == set(ids), "Formula IDs do not match screenplay shot IDs.")
    require(all(formulas[key].strip() for key in ids), "A shot has an empty TeX expression.")
    require(
        all(r"\text{" not in formulas[key] and r"\mbox{" not in formulas[key] for key in ids),
        "Equation overlays must contain mathematical notation, not prose.",
    )
    require(
        all(shot.get("narration_es", "").strip() for shot in shots),
        "A shot has no narration block.",
    )
    require(all(shot.get("visual_family") for shot in shots), "A shot has no visual family.")
    require(
        data["structure"]["declared_shot_count"] == 36,
        "The source declaration must preserve its 36-shot claim.",
    )
    require(
        data["structure"]["explicit_shot_heading_count"] == 45,
        "The source contains 45 explicit shot headings.",
    )
    require(
        data["structure"]["count_discrepancy"] == 9,
        "The 36/45 discrepancy must remain visible.",
    )

    source = SCENE.read_text(encoding="utf-8")
    tree = ast.parse(source)
    imported_names: set[str] = set()
    called_names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == "manim":
            imported_names.update(alias.name for alias in node.names)
        if isinstance(node, ast.Name):
            called_names.add(node.id)
    forbidden = {"Text", "ImageFont", "ImageDraw", "MathTextParser", "pyplot"}
    require(
        not (imported_names & forbidden),
        f"Forbidden raster/system text imports: {imported_names & forbidden}",
    )
    require(
        not (called_names & {"Text", "Tex", "ImageFont", "MathTextParser"}),
        "Only MathTex is allowed for visible typography.",
    )
    require("MathTex" in imported_names and "Tex" not in imported_names, "Use MathTex only.")
    require(
        {"Surface", "ThreeDAxes", "ThreeDScene"} <= imported_names,
        "The universal renderer must use Manim's 3D surface graphing primitives.",
    )
    require(
        "def _build_visual(" not in source,
        "Legacy 2D figure dispatcher must remain retired.",
    )
    require(
        "scalar_contour_lines(" in source,
        "The rendered surfaces must include scientific isolines.",
    )
    class_names = {node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef)}
    require(
        {f"Act{name}" for name in ("I", "II", "III", "IV", "V", "VI")} <= class_names,
        "The scene file must expose six independent act classes.",
    )

    require(
        ASSET_SVG.is_file() and ASSET_PHOTO.is_file(),
        "Original Nautilus source assets are missing.",
    )
    encoded = ASSET_PHOTO.read_text(encoding="ascii").strip()
    import base64

    payload = base64.b64decode(encoded, validate=True)
    photo_sha = hashlib.sha256(payload).hexdigest()
    require(
        photo_sha == data["source_of_truth"]["nautilus_photo_sha256"],
        "Nautilus photo checksum mismatch.",
    )

    duration_seconds = sum(
        float(shot["timing_estimate"]["estimated_narration_seconds_at_165_wpm"])
        + float(shot["timing_estimate"]["contemplative_pause_seconds"])
        + float(shot["timing_estimate"]["allocated_transition_seconds"])
        for shot in shots
    )
    report = {
        "status": "PASS",
        "catalog": str(CATALOG.relative_to(ROOT)),
        "shots": len(shots),
        "acts": len({shot["act_number"] for shot in shots}),
        "scenes": len({shot["scene_number"] for shot in shots}),
        "formulas_tex": len(formulas),
        "formula_validation_status": formula_policy.get("status"),
        "narration_blocks": sum(bool(shot["narration_es"].strip()) for shot in shots),
        "declared_vs_explicit_shots": "36 declared / 45 explicit; all 45 preserved",
        "estimated_duration_seconds": duration_seconds,
        "renderer_typography": "MathTex only; no prose, Pillow or Matplotlib text path",
        "renderer_geometry": (
            "time-dependent 3D parametric surfaces, orthogonal 2D graphs and ContourPy isolines"
        ),
        "nautilus_photo_sha256": photo_sha,
        "rendered": False,
        "visual_approval": "PENDING",
        "voiceover_recorded": False,
    }
    output = ROOT / "outputs" / "DFT_STUDIO_V3_FULL_FILM" / "qa"
    output.mkdir(parents=True, exist_ok=True)
    (output / "FULL_FILM_V3_PREFLIGHT.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return report


if __name__ == "__main__":
    main()
