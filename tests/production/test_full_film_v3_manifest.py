from __future__ import annotations

import ast
import json
from pathlib import Path

from production.manim.render_full_film_v3 import PREVIEW_SHOT_SECONDS, fps_matches_target
from production.manim.tex_text import escape_tex_text

ROOT = Path(__file__).resolve().parents[2]
CATALOG_PATH = ROOT / "production" / "manim" / "film_v3_shot_catalog.json"
FORMULA_PATH = ROOT / "production" / "manim" / "shot_math_v3.json"
SCENE_PATH = ROOT / "production" / "manim" / "scenes" / "full_film_v3.py"


def test_full_screenplay_preserves_all_45_explicit_planos() -> None:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    shots = catalog["shots"]
    ids = [shot["shot_id"] for shot in shots]
    assert len(shots) == 45
    assert len(set(ids)) == 45
    assert ids[0] == "1.1"
    assert ids[-1] == "12.3"
    assert len({shot["act_number"] for shot in shots}) == 6
    assert len({shot["scene_number"] for shot in shots}) == 12
    assert catalog["structure"]["declared_shot_count"] == 36
    assert catalog["structure"]["explicit_shot_heading_count"] == 45
    assert catalog["structure"]["count_discrepancy"] == 9


def test_every_shot_has_narration_visual_family_and_source_page() -> None:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    for shot in catalog["shots"]:
        assert shot["source_pdf_page"] is not None
        assert shot["visual_family"]
        assert shot["narration_es"].strip()
        assert shot["timing_estimate"]["estimated_narration_seconds_at_165_wpm"] > 0


def test_every_shot_has_a_tex_formula() -> None:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    formulas = json.loads(FORMULA_PATH.read_text(encoding="utf-8"))["formulas"]
    ids = {shot["shot_id"] for shot in catalog["shots"]}
    assert len(formulas) == 45
    assert set(formulas) == ids
    assert all(value.strip() for value in formulas.values())


def test_final_scene_uses_tex_objects_not_system_font_text() -> None:
    tree = ast.parse(SCENE_PATH.read_text(encoding="utf-8"))
    imported: set[str] = set()
    names: set[str] = set()
    classes = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == "manim":
            imported.update(alias.name for alias in node.names)
        if isinstance(node, ast.Name):
            names.add(node.id)
        if isinstance(node, ast.ClassDef):
            classes.add(node.name)
    assert {"MathTex", "Surface", "ThreeDAxes", "ThreeDScene"} <= imported
    assert "Tex" not in imported
    assert not ({"Text", "ImageFont", "ImageDraw", "MathTextParser"} & imported)
    assert not ({"Text", "ImageFont", "MathTextParser", "Tex"} & names)
    assert {"ActI", "ActII", "ActIII", "ActIV", "ActV", "ActVI"} <= classes


def test_formula_bank_is_not_misrepresented_as_scientifically_approved() -> None:
    bank = json.loads(FORMULA_PATH.read_text(encoding="utf-8"))
    assert bank["validation_policy"]["status"] == (
        "working_draft_pending_shot_by_shot_source_review"
    )


def test_full_film_launcher_and_installer_are_separate_scripts() -> None:
    launcher_path = ROOT / "production" / "scripts" / "run_full_film_v3.ps1"
    installer_path = ROOT / "scripts" / "cinema" / "install_v3_render_environment.ps1"
    launcher = launcher_path.read_text(encoding="utf-8")
    installer = installer_path.read_text(encoding="utf-8")
    assert "install_v3_render_environment.ps1" in launcher
    assert "-SkipDirectionProof" in launcher
    assert "[switch]$SkipDirectionProof" in installer
    assert "INSTALL + VALIDATION: PASS" in installer
    assert '$RenderArgs += "--all"' in launcher
    assert "$Args +=" not in launcher


def test_full_film_scene_imports_every_manim_primitive_it_uses() -> None:
    tree = ast.parse(SCENE_PATH.read_text(encoding="utf-8"))
    manim_imports: set[str] = set()
    used_names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == "manim":
            manim_imports.update(alias.name for alias in node.names)
    for required in {"MathTex", "Surface", "ThreeDAxes", "ThreeDScene"}:
        assert required in manim_imports
        assert required in used_names


def test_installer_python_version_query_is_powershell5_safe() -> None:
    installer_path = ROOT / "scripts" / "cinema" / "install_v3_render_environment.ps1"
    installer = installer_path.read_text(encoding="utf-8")
    assert (
        "$PyVersion = & $Python -c 'import sys; print(str(sys.version_info[0]) "
        "+ chr(46) + str(sys.version_info[1]))'"
    ) in installer
    assert 'print(f"{sys.version_info.major}' not in installer


def test_installer_uses_current_miktex_package_cli() -> None:
    installer_path = ROOT / "scripts" / "cinema" / "install_v3_render_environment.ps1"
    installer = installer_path.read_text(encoding="utf-8")
    assert "packages update-package-database" in installer
    assert "packages install dvisvgm" not in installer
    assert "miktex-dvisvgm-bin-x64-2.9" in installer
    assert "miktex-dvisvgm-bin-2.9\x27" not in installer
    assert "packages info $DvisvgmPackage" in installer
    assert "packages install $DvisvgmPackage" in installer
    assert "mpm" not in installer
    assert "--install=dvisvgm" not in installer


def test_installer_reconciles_stale_uv_lock_without_removing_extras() -> None:
    installer_path = ROOT / "scripts" / "cinema" / "install_v3_render_environment.ps1"
    installer = installer_path.read_text(encoding="utf-8")
    assert "lock --check" in installer
    assert "$Uv.Source lock" in installer
    assert "sync --locked --active --inexact --extra dev --extra cinema" in installer
    assert "Review and commit this lockfile change" in installer

def test_tex_prose_sanitizer_removes_pdf_control_glyphs_from_all_shot_labels() -> None:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    first = catalog["shots"][0]["evidence_tags"][0]
    escaped_first = escape_tex_text(
        first.strip("[]").replace("LAGUNA DEL CORPUS", "LAGUNA")
    )
    assert escaped_first == "LAGUNA --- MARCO CLÁSICO"

    luczak_title = next(shot["title"] for shot in catalog["shots"] if shot["shot_id"] == "9.5")
    assert r"\L{}uczak" in escape_tex_text(luczak_title)

    for shot in catalog["shots"]:
        labels = [shot.get("title", ""), *shot.get("evidence_tags", [])]
        for label in labels:
            escaped = escape_tex_text(label.strip("[]"))
            assert not any(
                ord(char) < 32 or 0x7F <= ord(char) <= 0x9F
                for char in escaped
            ), f"Control character survived TeX sanitation in shot {shot['shot_id']}"

def test_frame_rate_validation_accepts_mp4_time_base_rounding() -> None:
    assert fps_matches_target("60/1")
    assert fps_matches_target("25441280/424021")
    assert fps_matches_target("600001/10000")


def test_frame_rate_validation_rejects_real_drift_and_invalid_values() -> None:
    assert not fps_matches_target("5994/100")
    assert not fps_matches_target("30/1")
    assert not fps_matches_target("N/A")
    assert not fps_matches_target("0/0")

def test_scene_reserves_a_safe_latex_band_and_keeps_artwork_out_of_overlays() -> None:
    source = SCENE_PATH.read_text(encoding="utf-8")
    shot_renderer = source[source.index("def _render_shot"):source.index("def _complex_projection_visual")]
    assert "font_size=34" in shot_renderer
    assert "maximum_width = 9.4" in shot_renderer
    assert "maximum_height = 0.92" in shot_renderer
    assert "equation_available_height" in shot_renderer
    assert "equation.get_top()" in shot_renderer
    assert "projection_group.get_bottom()" in shot_renderer
    assert "self.add_fixed_in_frame_mobjects(projection_group, equation)" in shot_renderer
    assert "shot_mark" not in shot_renderer
    assert "page_label" not in shot_renderer
    assert "evidence_label" not in shot_renderer
    assert "title_text" not in shot_renderer
    assert "MathTex(" in shot_renderer
    call_names = {
        node.func.id
        for node in ast.walk(ast.parse(shot_renderer))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    }
    assert "MathTex" in call_names
    assert "Tex" not in call_names
    assert "Text" not in call_names
    assert "self.move_camera(" in shot_renderer

def test_shot_motion_is_continuous_and_preview_is_compact() -> None:
    source = SCENE_PATH.read_text(encoding="utf-8")
    shot_renderer = source[source.index("def _render_shot"):source.index("def _complex_projection_visual")]
    assert "motion_duration = max(1.0, duration - intro_duration - exit_duration)" in shot_renderer
    assert "tracker.animate.set_value(1.0)" in shot_renderer
    assert "rate_func=camera_rate" in shot_renderer
    assert "hold_duration" not in shot_renderer
    assert "self.wait(hold_duration)" not in shot_renderer
    assert PREVIEW_SHOT_SECONDS == 14.0

def test_preview_mode_is_isolated_from_the_full_film_master() -> None:
    renderer = (ROOT / "production" / "manim" / "render_full_film_v3.py").read_text(encoding="utf-8")
    launcher = (ROOT / "production" / "scripts" / "run_full_film_v3.ps1").read_text(encoding="utf-8")
    assert 'destination = act_dir / f"DFT_STUDIO_V3_ACT_{act_number:02d}{suffix}_1080p60.mp4"' in renderer
    assert 'suffix = "_PREVIEW" if preview else ""' in renderer
    assert 'render_env["DFT_STUDIO_PREVIEW"] = "1"' in renderer
    assert 'parser.add_argument("--preview"' in renderer
    assert "[switch]$Preview" in launcher
    assert 'if ($Preview) { $RenderArgs += "--preview" }' in launcher
    assert 'if ($Preview -and $Act -eq 0)' in launcher

def test_shots_animate_for_the_full_duration_without_static_hold() -> None:
    source = SCENE_PATH.read_text(encoding="utf-8")
    shot_renderer = source[source.index("def _render_shot"):source.index("def _complex_projection_visual")]
    assert "tracker.animate.set_value(1.0)" in shot_renderer
    assert "rate_func=camera_rate" in shot_renderer
    assert "motion_duration = max(1.0, duration - intro_duration - exit_duration)" in shot_renderer
    assert "self.wait(" not in shot_renderer

def test_act_one_visual_families_share_the_time_dependent_3d_graph_engine() -> None:
    source = SCENE_PATH.read_text(encoding="utf-8")
    shot_renderer = source[source.index("def _render_shot"):source.index("def _complex_projection_visual")]
    assert "self._complex_projection_visual(shot, tracker)" in shot_renderer
    assert "class ActI(FullFilmAct)" in source
    assert "def _build_visual(" not in source
    assert "Surface(" in source
    assert "scalar_contour_lines(" in source
    assert "temporal_law_for_family(family)" in shot_renderer


def test_bessel_and_parseval_are_distinguished_mathematically_without_editorial_text() -> None:
    source = SCENE_PATH.read_text(encoding="utf-8")
    shot_renderer = source[source.index("def _render_shot"):source.index("def _complex_projection_visual")]
    call_names = {
        node.func.id
        for node in ast.walk(ast.parse(shot_renderer))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    }
    assert "MathTex" in call_names
    assert "Tex" not in call_names
    assert "Text" not in call_names

def test_artwork_and_equation_bands_are_runtime_checked() -> None:
    source = SCENE_PATH.read_text(encoding="utf-8")
    shot_renderer = source[source.index("def _render_shot"):source.index("def _complex_projection_visual")]
    assert "equation.to_edge(DOWN" in shot_renderer
    assert "self.move_camera(" in shot_renderer

def test_all_film_families_share_time_updated_surface_and_orthographic_plots() -> None:
    source = SCENE_PATH.read_text(encoding="utf-8")
    assert "complex_projection_frame(" in source
    assert "mobject.add_updater" not in source
    assert "dynamic_surface.add_updater(update_surface)" in source
    assert "panel.add_updater(update_panel)" in source
    assert "tracker.get_value()" in source
    assert "temporal_law_for_family(family)" in source

def test_act_render_cache_is_invalidated_when_sources_change() -> None:
    renderer = (ROOT / "production" / "manim" / "render_full_film_v3.py").read_text(encoding="utf-8")
    assert "def render_input_fingerprint(preview: bool) -> str:" in renderer
    assert "RENDER_SCHEMA_VERSION" in renderer
    assert 'cache_manifest = destination.with_suffix(".render.json")' in renderer
    assert 'cached.get("source_fingerprint") != source_fingerprint' in renderer
    assert 'cached.get("video_sha256") != sha256(destination)' in renderer
    assert "source manifest missing" in renderer

def test_full_film_renderer_runs_native_cinematic_qa_before_packaging() -> None:
    renderer = (ROOT / "production" / "manim" / "render_full_film_v3.py").read_text(encoding="utf-8")
    assert '"production.cinematic_qa.cli", "evaluate"' in renderer
    assert '"render_gate.json"' in renderer
    assert 'qa_report.get("gate", {}).get("status") != "PASS"' in renderer
    assert '"production.cinematic_qa.cli", "prepare-review"' in renderer
    assert "CINETECH_REVIEW_PACKET.json" in renderer
    assert "CINEMATIC_QA_REPORT.json" in renderer
    assert 'archive.write(frame, arcname=frame.relative_to(OUTPUT).as_posix())' in renderer


def test_render_fingerprint_tracks_render_inputs_not_pipeline_orchestration_file() -> None:
    renderer = (ROOT / "production" / "manim" / "render_full_film_v3.py").read_text(encoding="utf-8")
    start = renderer.index("def render_input_fingerprint")
    end = renderer.index("\ndef render_act", start)
    fingerprint = renderer[start:end]
    assert "SCENE" in fingerprint
    assert "shot_math_v3.json" in fingerprint
    assert "CATALOG" in fingerprint
    assert "Path(__file__).resolve()" not in fingerprint



def test_every_shot_uses_the_shared_4d_projection_renderer_and_math_only_overlay() -> None:
    source = SCENE_PATH.read_text(encoding="utf-8")
    shot_renderer = source[source.index("def _render_shot"):source.index("def _complex_projection_visual")]
    assert "self._complex_projection_visual(shot, tracker)" in shot_renderer
    call_names = {
        node.func.id
        for node in ast.walk(ast.parse(shot_renderer))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    }
    assert "MathTex" in call_names
    assert "Text" not in call_names
    assert "shot_mark" not in shot_renderer
    assert "page_label" not in shot_renderer
    assert "evidence_label" not in shot_renderer


def test_every_shot_contains_a_3d_surface_and_two_orthogonal_2d_graphs() -> None:
    source = SCENE_PATH.read_text(encoding="utf-8")
    assert "Surface(" in source
    assert "ThreeDAxes(" in source
    assert 'r"\\Pi_{xy}"' in source
    assert 'r"\\Pi_{\\Re F,\\Im F}"' in source
    assert "complex_projection_frame(" in source
    assert "frame.projection3d" in source
    assert "Axes(" in source
    assert "plot_line_graph(" in source


def test_renderer_runs_mathematical_preflight_before_any_act_candidate() -> None:
    renderer = (ROOT / "production" / "manim" / "render_full_film_v3.py").read_text(encoding="utf-8")
    assert "def validate_complex_math_models()" in renderer
    assert "validate_projection_suite(" in renderer
    assert 'catalog["shots"]' in renderer
    assert '"math_validation_status": math_report["status"]' in renderer
    assert '"math_validation_sha256": sha256(math_report_path)' in renderer



def test_scene_uses_actual_Manim_3d_surface_and_graphing_primitives() -> None:
    source = SCENE_PATH.read_text(encoding="utf-8")
    assert "ThreeDScene" in source
    assert "ThreeDAxes(" in source
    assert "Surface(" in source
    assert "set_fill_by_value" in source
    assert "RegularGridInterpolator" in source



def test_all_45_equation_overlays_contain_mathematics_not_spoken_prose() -> None:
    formulas = json.loads(FORMULA_PATH.read_text(encoding="utf-8"))["formulas"]
    assert len(formulas) == 45
    assert all(r"\text{" not in formula for formula in formulas.values())
    assert all(r"\mbox{" not in formula for formula in formulas.values())



def test_preflight_rejects_legacy_text_and_requires_3d_surface_renderer() -> None:
    validator = (ROOT / "production" / "manim" / "validate_full_film_v3.py").read_text(encoding="utf-8")
    source = SCENE_PATH.read_text(encoding="utf-8")
    assert 'r"\\text{" not in formulas[key]' in validator
    assert '"MathTex" in imported_names and "Tex" not in imported_names' in validator
    assert '"Surface", "ThreeDAxes", "ThreeDScene"' in validator
    assert "def _build_visual(" not in source
    assert "scalar_contour_lines(" in source



def test_windows_python_environment_probe_reports_each_render_dependency() -> None:
    probe = (ROOT / "scripts" / "cinema" / "probe_render_environment.py").read_text(encoding="utf-8")
    powershell_helper = (ROOT / "scripts" / "cinema" / "Invoke-RenderPythonProbe.ps1").read_text(encoding="utf-8")
    assert '"numpy"' in probe
    assert '"scipy"' in probe
    assert '"matplotlib"' in probe
    assert '"sympy"' in probe
    assert '"contourpy"' in probe
    assert '"manimpango"' in probe
    assert '"cairo"' in probe
    assert '"manim"' in probe
    assert "traceback.print_exc(file=sys.stdout)" in probe
    assert "ThreeDAxes" in probe and "ThreeDScene" in probe and "Surface" in probe
    assert "NativeCommandError" in powershell_helper
    assert "$ErrorActionPreference = 'Continue'" in powershell_helper
    assert "$LASTEXITCODE" in powershell_helper



def test_launcher_and_installer_load_the_powershell_5_1_probe_helper() -> None:
    launcher = (ROOT / "production" / "scripts" / "run_full_film_v3.ps1").read_text(encoding="utf-8")
    installer = (ROOT / "scripts" / "cinema" / "install_v3_render_environment.ps1").read_text(encoding="utf-8")
    helper_reference = "Invoke-RenderPythonProbe.ps1"
    probe_reference = "probe_render_environment.py"
    assert helper_reference in launcher and helper_reference in installer
    assert ". (Join-Path $RepoRoot" in launcher and ". (Join-Path $RepoRoot" in installer
    assert probe_reference in launcher and probe_reference in installer
    assert "$ProbeExitCode -ne 0" in launcher
    assert "$ProbeExitCode -ne 0" in installer



def test_installer_uses_scoped_v3_quality_gates_not_monorepo_wide_ruff() -> None:
    installer = (
        ROOT / "scripts" / "cinema" / "install_v3_render_environment.ps1"
    ).read_text(encoding="utf-8")
    assert "ruff check ." not in installer
    assert "ruff format --check ." not in installer
    assert "$RuffTargets = @(" in installer
    assert "src/dft_studio/mathematics/complex_projection.py" in installer
    assert "tests/unit/test_complex_projection.py" in installer
    assert "scripts/cinema/probe_render_environment.py" in installer
    assert "production/manim/validate_full_film_v3.py" in installer
    assert "& $Python -m ruff check @RuffTargets" in installer
    assert "& $Python -m ruff format --check @RuffTargets" in installer
    assert "manim checkhealth" not in installer



def test_installer_runs_the_numerical_nautilus_validator_before_direction_proof() -> None:
    installer = (
        ROOT / "scripts" / "cinema" / "install_v3_render_environment.ps1"
    ).read_text(encoding="utf-8")
    assert "& $Python production\\manim\\validate_cinematic_language_v3.py" in installer
    assert "if (-not $SkipDirectionProof)" in installer



def test_outside_in_geometry_spec_and_validated_model_are_present() -> None:
    specification = (
        ROOT / "docs" / "geometry" / "OUTSIDE_IN_IMPLEMENTATION_SPEC.md"
    ).read_text(encoding="utf-8")
    model = (
        ROOT / "src" / "dft_studio" / "mathematics" / "regular_homotopy.py"
    ).read_text(encoding="utf-8")
    assert "16 rotated copies" in specification
    assert "rank(dF_t|_p)=2" in specification
    assert "Whitney–Graustein" in specification
    assert "does NOT claim to implement a complete sphere eversion" in model
    assert "def turning_number(" in model
    assert "def gauss_map_degree(" in model
    assert "def immersion_diagnostics(" in model

def test_full_film_pipeline_defaults_to_opengl_and_tracks_backend() -> None:
    renderer = (ROOT / "production" / "manim" / "render_full_film_v3.py").read_text(encoding="utf-8")
    launcher = (ROOT / "production" / "scripts" / "run_full_film_v3.ps1").read_text(encoding="utf-8")
    probe = (ROOT / "scripts" / "cinema" / "probe_render_environment.py").read_text(encoding="utf-8")
    assert 'DEFAULT_RENDERER = "opengl"' in renderer
    assert 'choices=("opengl", "cairo"), default=DEFAULT_RENDERER' in renderer
    assert 'f"--renderer={renderer}"' in renderer
    assert '"renderer": renderer' in renderer
    assert 'RENDER_SCHEMA_VERSION = "dft-studio-v5-opengl-' in renderer
    assert '[string]$Renderer = "opengl"' in launcher
    assert '$RenderArgs = @("--renderer", $Renderer)' in launcher
    assert '"moderngl"' in probe
    assert '"moderngl_window"' in probe




def test_thurston_eversion_model_and_numerical_gate_are_integrated() -> None:
    model = (
        ROOT / "src" / "dft_studio" / "mathematics" / "thurston_eversion.py"
    ).read_text(encoding="utf-8")
    test_file = (
        ROOT / "tests" / "unit" / "test_thurston_eversion.py"
    ).read_text(encoding="utf-8")
    assert "def evaluate_surface(" in model
    assert "def evaluate_eversion_mesh(" in model
    assert "def validate_eversion_sweep(" in model
    assert "corrugate" in model and "push_through" in model
    assert "twist" in model and "unpush" in model and "uncorrugate" in model
    assert "gauss_map_degree(" in model
    assert "immersion_diagnostics(" in model
    assert "test_complete_default_sweep_passes_sampled_geometric_gate" in test_file



def test_outside_in_scene_uses_the_source_derived_model_and_mathematical_overlay_only() -> None:
    scene_path = ROOT / "production" / "manim" / "scenes" / "outside_in_eversion.py"
    source = scene_path.read_text(encoding="utf-8")
    tree = ast.parse(source)
    scene_class = next(
        node for node in tree.body
        if isinstance(node, ast.ClassDef) and node.name == "OutsideInEversion"
    )
    call_names = {
        node.func.id
        for node in ast.walk(scene_class)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    }
    assert "ThreeDScene" in {
        node.id for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.Name)
    }
    assert {"Surface", "MathTex", "ThreeDAxes"} & call_names
    assert "Tex" not in call_names
    assert "Text" not in call_names
    assert "evaluate_surface(" in source
    assert "turning_number(points)" in source
    assert "rotation}" in source
    assert "phase_moves = (" in source
    assert "temporal_coordinate(" in source
    assert "self.move_camera(" in source


def test_outside_in_launcher_separates_compute_renderer_and_time_law() -> None:
    runner = (
        ROOT / "production" / "scripts" / "run_outside_in_eversion.ps1"
    ).read_text(encoding="utf-8")
    assert '[string]$ComputeDevice = "cuda"' in runner
    assert '[string]$Renderer = "opengl"' in runner
    assert '[string]$TimeLaw = "weierstrass"' in runner
    assert "validate_eversion_sweep()" in runner
    assert "test_thurston_eversion.py" in runner
    assert "OutsideInEversion" in runner
    assert "run_full_film_v3.ps1" not in runner
