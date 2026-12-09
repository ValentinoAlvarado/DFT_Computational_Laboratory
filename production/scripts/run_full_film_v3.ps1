[CmdletBinding()]
param(
    [ValidateSet("cuda", "cpu")]
    [string]$ComputeDevice = "cuda",
    [ValidateSet("opengl", "cairo")]
    [string]$Renderer = "opengl",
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
$env:DFT_STUDIO_DEVICE = $ComputeDevice
. (Join-Path $RepoRoot "scripts\cinema\Invoke-RenderPythonProbe.ps1")

# Validate the branch before touching the environment or starting a render.
$ExpectedBranch = "production/v4-act-i-math-render-gate"
$AllowedBranchPattern = '^production/v4-act-i-[a-z0-9-]+$'
$CurrentBranch = (& git branch --show-current).Trim()
if ($LASTEXITCODE -ne 0) { throw "Could not read the current Git branch." }
if ($CurrentBranch -ne $ExpectedBranch -and $CurrentBranch -notmatch $AllowedBranchPattern) {
    throw "Render only from '$ExpectedBranch' or a named production/v4-act-i-* branch. Current branch: '$CurrentBranch'."
}
if ($Preview -and $Act -eq 0) {
    throw "Preview mode requires -Act 1..6; it never replaces the narration-timed full-film master."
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
$ProbeScript = Join-Path $RepoRoot "scripts\cinema\probe_render_environment.py"
$ProbeLog = Join-Path $RepoRoot "outputs\installation\render_environment_probe.log"
$EnvironmentReady = $false
$ProbeExitCode = Invoke-RenderPythonProbe -PythonPath $Python -ProbeScript $ProbeScript -LogPath $ProbeLog
if ($ProbeExitCode -eq 0) { $EnvironmentReady = $true }

if (($MissingNative.Count -gt 0) -or (-not $EnvironmentReady)) {
    Write-Host "Preparing the existing .venv and scientific/LaTeX/FFmpeg toolchain..." -ForegroundColor Yellow
    & (Join-Path $RepoRoot "scripts\cinema\install_v3_render_environment.ps1") -SkipDirectionProof
    if ($LASTEXITCODE -ne 0) {
        throw "The render environment preflight failed. See outputs\installation\install_v3_render_environment.log."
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
$ProbeExitCode = Invoke-RenderPythonProbe -PythonPath $Python -ProbeScript $ProbeScript -LogPath $ProbeLog
if ($ProbeExitCode -ne 0) {
    throw "Python rendering dependencies still fail after installation. Inspect $ProbeLog before attempting a render."
}

Write-Host "[1/5] Compiling the Manim and scientific-computing modules..." -ForegroundColor Cyan
& $Python -m compileall -q "production\manim" "src\dft_studio"
if ($LASTEXITCODE -ne 0) { throw "Python source compilation failed." }

Write-Host "[2/5] Validating the 45-shot screenplay manifest and LaTeX policy..." -ForegroundColor Cyan
& $Python "production\manim\validate_full_film_v3.py"
if ($LASTEXITCODE -ne 0) { throw "V3 full-film preflight failed." }

Write-Host "[3/5] Running mathematical, layout and screenplay regression tests..." -ForegroundColor Cyan
& $Python -m pytest `
    "tests\unit\test_complex_visualization.py" `
    "tests\unit\test_complex_projection.py" `
    "tests\unit\test_symbolic_complex.py" `
    "tests\unit\test_regular_homotopy.py" `
    "tests\unit\test_thurston_eversion.py" `
    "tests\cinema\test_fourier_contour.py" `
    "tests\cinema\test_phasors.py" `
    "tests\production\test_full_film_v3_manifest.py" `
    "tests\production\test_cinematic_qa.py" -q
if ($LASTEXITCODE -ne 0) { throw "Scientific mathematics, 4D geometry, rendering manifest or cinematic QA tests failed." }

Write-Host "[4/5] Checking Manim and native video tools..." -ForegroundColor Cyan
& $Python -m manim --version
if ($LASTEXITCODE -ne 0) { throw "Manim CLI is unavailable in $Python." }
& ffprobe -version
if ($LASTEXITCODE -ne 0) { throw "FFprobe is unavailable." }

Write-Host "[5/5] Rendering the requested screenplay with compute=$ComputeDevice and renderer=$Renderer..." -ForegroundColor Cyan
$RenderScript = Join-Path $RepoRoot "production\manim\render_full_film_v3.py"
$RenderArgs = @("--renderer", $Renderer)
if ($Act -gt 0) { $RenderArgs += @("--act", [string]$Act) } else { $RenderArgs += "--all" }
if ($Force) { $RenderArgs += "--force" }
if ($Preview) { $RenderArgs += "--preview" }
if ($SkipScore) { $RenderArgs += "--skip-score" }
if ($SkipContactSheet) { $RenderArgs += "--skip-contact-sheet" }
& $Python $RenderScript @RenderArgs
if ($LASTEXITCODE -ne 0) {
    throw "Full-film V3 render failed. Inspect outputs\DFT_STUDIO_V3_FULL_FILM\logs and per-act QA reports."
}

Write-Host "DFT-STUDIO V3 render finished. Inspect the per-act QA report and contact sheets before visual approval." -ForegroundColor Green
