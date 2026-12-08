[CmdletBinding()]
param(
    [ValidateRange(0, 6)]
    [int]$Act = 0,
    [switch]$Force,
    [switch]$Preview,
    [switch]$SkipScore,
    [switch]$SkipContactSheet
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $RepoRoot

if ($Preview -and $Act -eq 0) {
    throw "Preview mode requires -Act 1..6; it never replaces the narration-timed full-film master."
}

$ExpectedBranch = "production/v4-act-i-shot-1-2"
$AllowedBranchPattern = '^production/v4-act-i-[a-z0-9-]+
$ProjectPython = Join-Path $RepoRoot ".venv\Scripts\python.exe"
if (Test-Path $ProjectPython) {
    $Python = (Resolve-Path $ProjectPython).Path
} else {
    $PythonCommand = Get-Command python -ErrorAction SilentlyContinue
    if ($null -eq $PythonCommand) {
        throw "Python not found. Activate the existing project .venv; this script will not create one."
    }
    $Python = $PythonCommand.Source
    $IsVenv = & $Python -c "import sys; print(int(sys.prefix != sys.base_prefix))"
    if ($LASTEXITCODE -ne 0 -or $IsVenv.Trim() -ne "1") {
        throw "No repository .venv found and active Python is not a virtual environment."
    }
}

$MissingNative = @(
    @("ffmpeg", "ffprobe", "latex", "dvisvgm") |
        Where-Object { $null -eq (Get-Command $_ -ErrorAction SilentlyContinue) }
)
$ManimReady = $false
& $Python -c "import manim; print('Manim', manim.__version__)" 2>$null
if ($LASTEXITCODE -eq 0) { $ManimReady = $true }

if (($MissingNative.Count -gt 0) -or (-not $ManimReady)) {
    Write-Host "Preparing the existing .venv and native LaTeX/FFmpeg toolchain..." -ForegroundColor Yellow
    & (Join-Path $RepoRoot "scripts\cinema\install_v3_render_environment.ps1") -SkipDirectionProof
    if ($LASTEXITCODE -ne 0) {
        throw "The Manim/LaTeX environment preflight failed. See outputs\installation\install_v3_render_environment.log."
    }
    $WinGetLinks = Join-Path $env:LOCALAPPDATA "Microsoft\WinGet\Links"
    $MiktexBin = Join-Path $env:LOCALAPPDATA "Programs\MiKTeX\miktex\bin\x64"
    if (Test-Path $WinGetLinks) { $env:PATH = $WinGetLinks + ";" + $env:PATH }
    if (Test-Path $MiktexBin) { $env:PATH = $MiktexBin + ";" + $env:PATH }
}

foreach ($Tool in @("ffmpeg", "ffprobe", "latex", "dvisvgm")) {
    if ($null -eq (Get-Command $Tool -ErrorAction SilentlyContinue)) {
        throw "Required command '$Tool' is still missing. Reopen PyCharm after the system installer and rerun."
    }
}
& $Python -m manim --version
if ($LASTEXITCODE -ne 0) { throw "Manim CLI is unavailable in $Python." }

Write-Host "[1/4] Compiling the full V3 Manim source..." -ForegroundColor Cyan
& $Python -m compileall -q "production\manim"
if ($LASTEXITCODE -ne 0) { throw "V3 Manim source compilation failed." }

Write-Host "[2/4] Validating the 45-shot screenplay manifest and LaTeX policy..." -ForegroundColor Cyan
& $Python "production\manim\validate_full_film_v3.py"
if ($LASTEXITCODE -ne 0) { throw "V3 full-film preflight failed." }

Write-Host "[3/4] Running manifest and typography regression tests..." -ForegroundColor Cyan
& $Python -m pytest "tests\production\test_full_film_v3_manifest.py" -q
if ($LASTEXITCODE -ne 0) { throw "V3 full-film manifest tests failed." }

Write-Host "[4/4] Rendering the complete screenplay..." -ForegroundColor Cyan
$RenderScript = Join-Path $RepoRoot "production\manim\render_full_film_v3.py"
$RenderArgs = @()
if ($Act -gt 0) { $RenderArgs += @("--act", [string]$Act) } else { $RenderArgs += "--all" }
if ($Force) { $RenderArgs += "--force" }
if ($Preview) { $RenderArgs += "--preview" }
if ($SkipScore) { $RenderArgs += "--skip-score" }
if ($SkipContactSheet) { $RenderArgs += "--skip-contact-sheet" }
& $Python $RenderScript @RenderArgs
if ($LASTEXITCODE -ne 0) {
    throw "Full-film V3 render failed. Inspect outputs\DFT_STUDIO_V3_FULL_FILM\logs and per-act renders."
}

Write-Host "DFT-STUDIO V3 production run finished. Inspect all contact sheets and report before visual approval." -ForegroundColor Green

$CurrentBranch = (& git branch --show-current).Trim()
if ($LASTEXITCODE -ne 0) { throw "Could not read the current Git branch." }
if ($CurrentBranch -ne $ExpectedBranch -and $CurrentBranch -notmatch $AllowedBranchPattern) {
    throw "Render only from '$ExpectedBranch' or a named production/v4-act-i-* branch. Current branch: '$CurrentBranch'."
}

$ProjectPython = Join-Path $RepoRoot ".venv\Scripts\python.exe"
if (Test-Path $ProjectPython) {
    $Python = (Resolve-Path $ProjectPython).Path
} else {
    $PythonCommand = Get-Command python -ErrorAction SilentlyContinue
    if ($null -eq $PythonCommand) {
        throw "Python not found. Activate the existing project .venv; this script will not create one."
    }
    $Python = $PythonCommand.Source
    $IsVenv = & $Python -c "import sys; print(int(sys.prefix != sys.base_prefix))"
    if ($LASTEXITCODE -ne 0 -or $IsVenv.Trim() -ne "1") {
        throw "No repository .venv found and active Python is not a virtual environment."
    }
}

$MissingNative = @(
    @("ffmpeg", "ffprobe", "latex", "dvisvgm") |
        Where-Object { $null -eq (Get-Command $_ -ErrorAction SilentlyContinue) }
)
$ManimReady = $false
& $Python -c "import manim; print('Manim', manim.__version__)" 2>$null
if ($LASTEXITCODE -eq 0) { $ManimReady = $true }

if (($MissingNative.Count -gt 0) -or (-not $ManimReady)) {
    Write-Host "Preparing the existing .venv and native LaTeX/FFmpeg toolchain..." -ForegroundColor Yellow
    & (Join-Path $RepoRoot "scripts\cinema\install_v3_render_environment.ps1") -SkipDirectionProof
    if ($LASTEXITCODE -ne 0) {
        throw "The Manim/LaTeX environment preflight failed. See outputs\installation\install_v3_render_environment.log."
    }
    $WinGetLinks = Join-Path $env:LOCALAPPDATA "Microsoft\WinGet\Links"
    $MiktexBin = Join-Path $env:LOCALAPPDATA "Programs\MiKTeX\miktex\bin\x64"
    if (Test-Path $WinGetLinks) { $env:PATH = $WinGetLinks + ";" + $env:PATH }
    if (Test-Path $MiktexBin) { $env:PATH = $MiktexBin + ";" + $env:PATH }
}

foreach ($Tool in @("ffmpeg", "ffprobe", "latex", "dvisvgm")) {
    if ($null -eq (Get-Command $Tool -ErrorAction SilentlyContinue)) {
        throw "Required command '$Tool' is still missing. Reopen PyCharm after the system installer and rerun."
    }
}
& $Python -m manim --version
if ($LASTEXITCODE -ne 0) { throw "Manim CLI is unavailable in $Python." }

Write-Host "[1/4] Compiling the full V3 Manim source..." -ForegroundColor Cyan
& $Python -m compileall -q "production\manim"
if ($LASTEXITCODE -ne 0) { throw "V3 Manim source compilation failed." }

Write-Host "[2/4] Validating the 45-shot screenplay manifest and LaTeX policy..." -ForegroundColor Cyan
& $Python "production\manim\validate_full_film_v3.py"
if ($LASTEXITCODE -ne 0) { throw "V3 full-film preflight failed." }

Write-Host "[3/4] Running manifest and typography regression tests..." -ForegroundColor Cyan
& $Python -m pytest "tests\production\test_full_film_v3_manifest.py" -q
if ($LASTEXITCODE -ne 0) { throw "V3 full-film manifest tests failed." }

Write-Host "[4/4] Rendering the complete screenplay..." -ForegroundColor Cyan
$RenderScript = Join-Path $RepoRoot "production\manim\render_full_film_v3.py"
$RenderArgs = @()
if ($Act -gt 0) { $RenderArgs += @("--act", [string]$Act) } else { $RenderArgs += "--all" }
if ($Force) { $RenderArgs += "--force" }
if ($Preview) { $RenderArgs += "--preview" }
if ($SkipScore) { $RenderArgs += "--skip-score" }
if ($SkipContactSheet) { $RenderArgs += "--skip-contact-sheet" }
& $Python $RenderScript @RenderArgs
if ($LASTEXITCODE -ne 0) {
    throw "Full-film V3 render failed. Inspect outputs\DFT_STUDIO_V3_FULL_FILM\logs and per-act renders."
}

Write-Host "DFT-STUDIO V3 production run finished. Inspect all contact sheets and report before visual approval." -ForegroundColor Green
