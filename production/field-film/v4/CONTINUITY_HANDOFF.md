# DFT-STUDIO — Continuity handoff V3.0

## Authority

- Governing source: `DFT-STUDIO_Guion_Definitivo.pdf` (30 pages).
- Source SHA-256: `b46a30fe3512b161980c5b2dba415db4efbd8fdc5f553a2e1561cd4d77bf0120`.
- Art direction: `docs/art_direction/DFT_STUDIO_CINEMATIC_BIBLE_V3.md`.
- Canonical production branch: `production/v4-act-i-shot-1-2`.
- Continuity PR: #3.

## Editorial count discrepancy

The PDF declares 6 acts, 12 scenes and 36 shots on its cover/audit, but its body contains 45 explicit `PLANO` headings. The V3 catalog preserves all 45. No nine shots are silently omitted. It also preserves all source page references and narration blocks.

The PDF's timing summary is inconsistent: approx. 6030 words imply 36:33 at 165 wpm; adding 30.5 s of pauses and ~120 s transitions gives ~39:03, while the PDF also cites 38:30 as midpoint. Treat duration as an estimate until the real voice recording is timed.

## Rejected prototype decision

The recent Parseval Pillow/SceneGraph workprint technically decoded, but the user explicitly rejected its visual quality: tiny raster text, ASCII-like formulas and dashboard layout. It is not an approved final shot. That content corresponds to source shot 2.3 (Bessel/Parseval), not 2.2. The earlier Bessel/orthogonal projection clip only partially covers source shot 2.2; source shot 2.1 (functional spaces) remains distinct.

Those files remain archived as technical prototypes, not V3 final-film approvals. The accepted renderer must follow the V3 Cinematic Bible: Manim vector geometry and TeX-backed `Tex`/`MathTex` for every visible text element.

## V3 build package

- `production/manim/film_v3_shot_catalog.json`: all 45 headings, visual direction, source page, narration and timing estimates.
- `production/manim/shot_math_v3.json`: 45 MathTex expressions.
- `production/manim/scenes/full_film_v3.py`: six Manim act scenes, sequential and full-frame.
- `production/manim/render_full_film_v3.py`: per-act render/resume, assembly, FFprobe, full decode, narration SRT, procedural score and ZIP.
- `production/manim/validate_full_film_v3.py`: manifest/source/TeX-only preflight.
- `tests/production/test_full_film_v3_manifest.py`: manifest, shot coverage and typography policy tests.
- `production/scripts/run_full_film_v3.ps1`: Windows launcher reusing the existing project .venv.
- `docs/production/DFT_STUDIO_V3_FULL_FILM_PRODUCTION_PLAN.md`: editorial and technical production plan.
- `prompt/MASTER_PROMPT_DFT_STUDIO_FULL_FILM.md`: master prompt V3.0.

## Local execution

From the repository root in PyCharm PowerShell:

```powershell
git pull --ff-only
.\production\scripts\run_full_film_v3.ps1
```

To render a single act for a diagnostic pass:

```powershell
.\production\scripts\run_full_film_v3.ps1 -Act 1
```

Full render:
- 6 resumable act clips.
- 1920×1080 at 60 fps.
- One screen-filling mathematical object at a time; no persistent dashboard or text/image split.
- Full picture master assembled after all six acts pass FFprobe.
- 45-shot contact sheet and per-shot visual review still required.

The renderer also writes the Spanish narration guide and estimated SRT. The user's voice is not synthesized or cloned; voice recording and final audio mix remain pending.

## Current truth

The source catalog, formula bank, scene code, full-film renderer, validator, tests, PowerShell launcher and production plan are prepared and versioned. The complete film has NOT yet been rendered in this session. The old 218-second reported runtime belongs to rejected prototype workprints and is not counted as V3 completed or approved runtime. The container does not have Manim installed, and prior GitHub-hosted runners failed before assignment. The full render must run on the user's Windows project environment or a working CI runner. Do not declare the film complete from a successful manifest validation or a decodable short prototype.


## PowerShell hotfix — 6 December 2026

The first V3 commit accidentally assigned the film launcher contents to the dependency-installer path. This caused PowerShell's `NamedParameterNotFound` error for `-SkipDirectionProof`. Corrected in commit `d654e34`: the installer path now points to the installer script (with the declared switch), the film launcher path points to the renderer launcher, and its argument collection uses `$RenderArgs` rather than PowerShell's automatic `$Args`. Added regression tests for the two distinct file roles and required Manim imports.

The issue is a repository file-path wiring defect, not a local environment problem. Pull the latest branch before rerunning.


## Installer blocker — MiKTeX CLI and stale uv.lock

Local Windows execution installed MiKTeX 25.12, then reported the deprecated MPM `--install` switch and an unknown package. The installer has been updated to use the documented MiKTeX CLI sequence:
`miktex packages update-package-database` then `miktex packages install dvisvgm`.

The same execution revealed that `pyproject.toml` declares `matplotlib>=3.8` and `Pillow>=10` under the `dev` extra, while the current `uv.lock` project record only lists `pytest` and `ruff`. A locked sync correctly rejected the drift. The installer now checks the lock, runs `uv lock` only when stale, verifies `uv lock --check`, then syncs with `--locked --active --inexact` so existing extra packages are not removed. This generates a local `uv.lock` change that must be reviewed and committed after successful setup. No virtual environment is created or replaced.


## MiKTeX package identifier correction

MiKTeX's package identifier is not the generic CTAN name `dvisvgm`. CTAN maps its MiKTeX distribution entry to the exact ID `miktex-dvisvgm-bin-2.9`. The installer now checks that ID with `miktex packages info`, installs that exact ID, adds the MiKTeX binary directory to the current PATH, and then requires `dvisvgm.exe` to resolve. Source: CTAN package page, section "Contained in → MiKTeX as miktex-dvisvgm-bin-2.9".


## MiKTeX Windows architecture package ID correction

The user confirmed that both `miktex packages info miktex-dvisvgm-bin-2.9` and install return "unknown package". This previous ID names the Windows x86 package (version 2.13.3). The official MiKTeX catalogue lists the x64 package under the exact ID `miktex-dvisvgm-bin-x64-2.9`, description "Dvisvgm, Windows x64", version 3.6, packaged 2026-05-14. The installer and regression test now use the x64 ID. Before the next full renderer invocation, verify with `miktex packages info miktex-dvisvgm-bin-x64-2.9`, then install this ID. Sources: official MiKTeX package page and MiKTeX package CLI manual.
