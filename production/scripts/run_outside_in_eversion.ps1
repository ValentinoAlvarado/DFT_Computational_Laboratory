[CmdletBinding()]
param(
    [ValidateSet("cuda", "cpu")]
    [string]$ComputeDevice = "cuda",
    [ValidateSet("opengl", "cairo")]
    [string]$Renderer = "opengl",
    [ValidateSet("linear", "harmonic", "chirp", "exponential", "logistic", "gaussian", "quasiperiodic", "weierstrass")]
    [string]$TimeLaw = "weierstrass",
    [switch]$Preview
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $RepoRoot
$ExpectedBranch = "production/v4-act-i-math-render-gate"
$CurrentBranch = (& git branch --show-current).Trim()
if ($LASTEXITCODE -ne 0) { throw "Could not read the active Git branch." }
if ($CurrentBranch -ne $ExpectedBranch -and $CurrentBranch -notmatch '^production/v4-act-i-[a-z0-9-]+$') {
    throw "Run Outside In from '$ExpectedBranch' or a named production/v4-act-i-* branch. Current: '$CurrentBranch'."
}

$Python = Join-Path $RepoRoot ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $Python)) {
    throw "The existing project .venv was not found at $Python. This runner will not create another environment."
}

. (Join-Path $RepoRoot "scripts\cinema\Invoke-RenderPythonProbe.ps1")
$env:DFT_STUDIO_DEVICE = $ComputeDevice
$env:DFT_STUDIO_OUTSIDE_IN_TIME_LAW = $TimeLaw
if ($Preview) {
    $env:DFT_STUDIO_OUTSIDE_IN_PREVIEW = "1"
    $Quality = "-qm"
    $FrameRate = "30"
    $OutputName = "OUTSIDE_IN_EVERSION_PREVIEW"
} else {
    Remove-Item Env:\DFT_STUDIO_OUTSIDE_IN_PREVIEW -ErrorAction SilentlyContinue
    $Quality = "-qh"
    $FrameRate = "60"
    $OutputName = "OUTSIDE_IN_EVERSION_1080p60"
}

$OutputRoot = Join-Path $RepoRoot "outputs\OUTSIDE_IN_EVERSION"
$MediaDir = Join-Path $OutputRoot "manim_media"
$LogsDir = Join-Path $OutputRoot "logs"
New-Item -ItemType Directory -Force -Path $MediaDir, $LogsDir | Out-Null
$ProbeLog = Join-Path $LogsDir "environment_probe.log"
$ProbeScript = Join-Path $RepoRoot "scripts\cinema\probe_render_environment.py"

Write-Host "[1/4] Checking Python, CUDA and Manim/OpenGL dependencies..." -ForegroundColor Cyan
$ProbeExitCode = Invoke-RenderPythonProbe -PythonPath $Python -ProbeScript $ProbeScript -LogPath $ProbeLog
if ($ProbeExitCode -ne 0) {
    throw "Rendering environment preflight failed. Inspect '$ProbeLog'. Choose -ComputeDevice cpu only for an intentional CPU reference run."
}

Write-Host "[2/4] Running mathematical geometry and immersion sweep..." -ForegroundColor Cyan
$MathCode = @'
from dft_studio.mathematics.thurston_eversion import validate_eversion_sweep
report = validate_eversion_sweep()
print(report)
if report.status != "PASS":
    raise SystemExit(1)
print("[PASS] Thurston phases, endpoints, sampled rank-two condition and Gauss-map degree.")
'@
$PreviousErrorActionPreference = $ErrorActionPreference
$ErrorActionPreference = "Continue"
try {
    $MathOutput = @(& $Python -c $MathCode 2>&1)
    $MathExitCode = $LASTEXITCODE
    $MathLog = Join-Path $LogsDir "geometry_preflight.log"
    $MathLines = @($MathOutput | ForEach-Object { [string]$_ })
    $MathLines | Set-Content -LiteralPath $MathLog -Encoding UTF8
    foreach ($Line in $MathLines) { Write-Host $Line }
} finally {
    $ErrorActionPreference = $PreviousErrorActionPreference
}
if ($MathExitCode -ne 0) {
    throw "Outside In numerical preflight failed. Inspect '$MathLog'. No animation was rendered."
}

Write-Host "[3/4] Running focused differential-geometry regression tests..." -ForegroundColor Cyan
$TestLog = Join-Path $LogsDir "geometry_tests.log"
$TestArgs = @(
    "-m", "pytest",
    "tests\unit\test_regular_homotopy.py",
    "tests\unit\test_thurston_eversion.py",
    "-q"
)
$PreviousErrorActionPreference = $ErrorActionPreference
$ErrorActionPreference = "Continue"
try {
    $TestOutput = @(& $Python @TestArgs 2>&1)
    $TestExitCode = $LASTEXITCODE
    $TestLines = @($TestOutput | ForEach-Object { [string]$_ })
    $TestLines | Set-Content -LiteralPath $TestLog -Encoding UTF8
    foreach ($Line in $TestLines) { Write-Host $Line }
} finally {
    $ErrorActionPreference = $PreviousErrorActionPreference
}
if ($TestExitCode -ne 0) {
    throw "Differential-geometry tests failed. Inspect '$TestLog'. No animation was rendered."
}

Write-Host "[4/4] Rendering Outside In with compute=$ComputeDevice, renderer=$Renderer, time law=$TimeLaw..." -ForegroundColor Cyan
$SceneFile = Join-Path $RepoRoot "production\manim\scenes\outside_in_eversion.py"
$RenderLog = Join-Path $LogsDir "$OutputName.log"
$RenderArgs = @(
    "-m", "manim",
    "--renderer=$Renderer",
    $Quality,
    "--fps", $FrameRate,
    "--media_dir", $MediaDir,
    $SceneFile,
    "OutsideInEversion",
    "-o", $OutputName
)
$PreviousErrorActionPreference = $ErrorActionPreference
$ErrorActionPreference = "Continue"
try {
    $RenderOutput = @(& $Python @RenderArgs 2>&1)
    $RenderExitCode = $LASTEXITCODE
    $RenderLines = @($RenderOutput | ForEach-Object { [string]$_ })
    $RenderLines | Set-Content -LiteralPath $RenderLog -Encoding UTF8
    foreach ($Line in $RenderLines) { Write-Host $Line }
} finally {
    $ErrorActionPreference = $PreviousErrorActionPreference
}
if ($RenderExitCode -ne 0) {
    throw "Outside In render failed. Inspect '$RenderLog'."
}

$RenderedVideo = Get-ChildItem -LiteralPath $MediaDir -Filter "$OutputName.mp4" -Recurse -File | Select-Object -First 1
if ($null -eq $RenderedVideo) {
    throw "Manim exited successfully but the expected MP4 '$OutputName.mp4' was not found under '$MediaDir'."
}
Write-Host "[RENDER COMPLETE] $($RenderedVideo.FullName)" -ForegroundColor Green
Write-Host "Inspect the MP4 before increasing mesh resolution or starting a final master." -ForegroundColor Yellow
