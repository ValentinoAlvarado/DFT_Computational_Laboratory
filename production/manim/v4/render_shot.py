"""Render one implemented V4.3 shot; never mark the complete film as ready."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MANIFEST_PATH = ROOT / "production" / "manifests" / "dft_studio_v4_52shot.json"
SCENE_FILES = {
    "scene1": Path(__file__).with_name("scenes_act_i_scene1.py"),
    "scene2": Path(__file__).with_name("scenes_act_i_scene2.py"),
    "scene2_parseval": Path(__file__).with_name("scenes_act_i_scene2_parseval.py"),
    "scene5": Path(__file__).with_name("scenes_act_iii_scene5.py"),
    "scene6": Path(__file__).with_name("scenes_act_iii_scene6.py"),
    "scene8": Path(__file__).with_name("scenes_act_iv_scene8.py"),
    "scene9": Path(__file__).with_name("scenes_act_v_scene9.py"),
    "scene10": Path(__file__).with_name("scenes_act_v_scene10.py"),
    "scene11": Path(__file__).with_name("scenes_act_v_scene11.py"),
    "scene12": Path(__file__).with_name("scenes_act_vi_scene12.py"),
}
IMPLEMENTED_SHOTS = {
    "M1.1": ("scene1", "V4_M1_1_HeatEquation"),
    "M1.2": ("scene1", "V4_M1_2_ConjugateHarmonics"),
    "M1.3": ("scene1", "V4_M1_3_GibbsConvergence"),
    "M1.4": ("scene1", "V4_M1_4_FunctionalNorms"),
    "M2.1": ("scene2", "V4_M2_1_L1_L2Spaces"),
    "M2.2": ("scene2", "V4_M2_2_OrthogonalProjection"),
    "M2.3": ("scene2_parseval", "V4_M2_3_BesselParsevalPower"),
    "M2.4": ("scene2", "V4_M2_4_PhasorChain"),
    "M2.5": ("scene2_parseval", "V4_M2_5_ComplexEllipsePairs"),
    "M5.1": ("scene5", "V4_M5_1_DiracSamplingComb"),
    "M5.2": ("scene5", "V4_M5_2_AliasingAndReconstruction"),
    "M5.3": ("scene5", "V4_M5_3_QuantizationSQNRAndDTFTL2"),
    "M6.1": ("scene6", "V4_M6_1_DFTRootsAndHermitianSymmetry"),
    "M6.2": ("scene6", "V4_M6_2_UnitaryFourierMatrix"),
    "M6.3": ("scene6", "V4_M6_3_CooleyTukeyButterfly"),
    "M6.4": ("scene6", "V4_M6_4_LeakageWindowsRayleigh"),
    "M6.5": ("scene6", "V4_M6_5_OLAOLSAndSTFT"),
    "M6.6": ("scene6", "V4_M6_6_DpssMultitaper"),
    "M8.3": ("scene8", "V4_M8_3_BodeFIRAndStateSpace"),
    "M8.4": ("scene8", "V4_M8_4_MAFCascadeWithoutPLL"),
    "M9.1": ("scene9", "V4_M9_1_AdaptiveSTFFTForNavalMicrogrids"),
    "M9.2": ("scene9", "V4_M9_2_MSEFivePeakSincCorrection"),
    "M9.3": ("scene9", "V4_M9_3_ConcordiaStokesBearingDiagnosis"),
    "M9.4": ("scene9", "V4_M9_4_FBGGeneratorMonitoring"),
    "M9.5": ("scene9", "V4_M9_5_PMSMChirpFrequencyIdentification"),
    "M9.6": ("scene9", "V4_M9_6_WindSpectrumAndRFCavityPoles"),
    "M10.1": ("scene10", "V4_M10_1_SSVEPZeroPaddingAndEEG"),
    "M10.2": ("scene10", "V4_M10_2_OneBitDitherZeroCrossingPeriodogram"),
    "M10.3": ("scene10", "V4_M10_3_RoadSpatialToTemporalPSD"),
    "M10.4": ("scene10", "V4_M10_4_KSpaceBGRAPPAAndPhotoacoustic"),
    "M10.5": ("scene10", "V4_M10_5_BistaticMIMOSARAndTHzDeconvolution"),
    "M10.6": ("scene10", "V4_M10_6_CDI_OAM_EDOFAndNanolithography"),
    "M11.1": ("scene11", "V4_M11_1_NLSETDSEAndFractionalLattice"),
    "M11.2": ("scene11", "V4_M11_2_DrudeInterfaceAndVonNeumannStability"),
    "M11.3": ("scene11", "V4_M11_3_ResiduesAcrossFourPhysicalCapsules"),
    "M11.4": ("scene11", "V4_M11_4_DirectedGraphHilbertAndCycleCover"),
    "M12.1": ("scene12", "V4_M12_1_GaborHeisenbergAndNonconvexConcentration"),
    "M12.2": ("scene12", "V4_M12_2_ScientificTransparencyInventory"),
    "M12.3": ("scene12", "V4_M12_3_ConditionalRepresentationMap"),
}
EXPECTED_SOURCE = "DFT-STUDIO_Guion_Definitivo_v4_3.pdf"
EXPECTED_SHA256 = "5c5309756ed7163ab9dddb68f54a6fbfe872df9b660226ad00c9e992dc7e3f93"


def load_manifest() -> dict:
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def validate_coverage() -> dict:
    manifest = load_manifest()
    plans = manifest.get("plans", [])
    plan_ids = [plan.get("shot_id") for plan in plans]
    if (
        manifest.get("source_pdf") != EXPECTED_SOURCE
        or manifest.get("source_pdf_sha256") != EXPECTED_SHA256
    ):
        raise ValueError("The Manim shot registry must target the verified V4.3 source PDF.")
    if len(plans) != 52 or len(set(plan_ids)) != 52:
        raise ValueError("The V4.3 source manifest must contain 52 unique shot IDs.")
    missing = sorted(set(IMPLEMENTED_SHOTS) - set(plan_ids))
    if missing:
        raise ValueError(f"Implemented shot IDs absent from the V4.3 manifest: {missing}")
    return {
        "status": "PASS",
        "source_pdf": EXPECTED_SOURCE,
        "manifest_plans": len(plans),
        "implemented_shots": list(IMPLEMENTED_SHOTS),
        "implemented_count": len(IMPLEMENTED_SHOTS),
        "not_implemented_count": len(plans) - len(IMPLEMENTED_SHOTS),
        "rendered_shots": [],
        "full_film_rendered": False,
        "scientific_approval": "PENDING",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shot", choices=sorted(IMPLEMENTED_SHOTS))
    parser.add_argument("--quality", choices=["l", "m", "h", "p", "k"], default="l")
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--list", action="store_true", dest="list_shots")
    args = parser.parse_args()
    report = validate_coverage()
    if args.validate_only or args.list_shots:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        if args.list_shots:
            for shot_id, (scene_id, scene_name) in IMPLEMENTED_SHOTS.items():
                print(f"{shot_id}: {scene_id}/{scene_name}")
        return 0
    if not args.shot:
        parser.error("Specify one implemented shot with --shot; use --list to see the registry.")
    scene_id, scene_name = IMPLEMENTED_SHOTS[args.shot]
    command = [
        sys.executable,
        "-m",
        "manim",
        f"-q{args.quality}",
        "--disable_caching",
        "-o",
        f"DFT_STUDIO_{args.shot.replace('.', '_')}_preview",
        str(SCENE_FILES[scene_id]),
        scene_name,
    ]
    print("Executing:", " ".join(command), flush=True)
    return int(subprocess.run(command, cwd=ROOT, check=False).returncode)


if __name__ == "__main__":
    raise SystemExit(main())
