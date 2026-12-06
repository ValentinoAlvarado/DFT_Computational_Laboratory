[CmdletBinding()]
param(
    [ValidateRange(1, 8)]
    [int]$Workers = 2,
    [switch]$NoResume
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $RepoRoot

$ProjectPython = Join-Path $RepoRoot ".venv\Scripts\python.exe"
if (Test-Path $ProjectPython) {
    $Python = $ProjectPython
}
else {
    $PythonCommand = Get-Command python -ErrorAction SilentlyContinue
    if ($null -eq $PythonCommand) {
        throw "Python was not found. Activate or configure the existing project interpreter; this script does not create a virtual environment."
    }
    $Python = $PythonCommand.Source
}

foreach ($ToolName in @("ffmpeg", "ffprobe")) {
    if ($null -eq (Get-Command $ToolName -ErrorAction SilentlyContinue)) {
        throw "$ToolName was not found on PATH. Install FFmpeg and reopen PowerShell."
    }
}

Write-Host "[1/5] Checking Python dependencies..." -ForegroundColor Cyan
& $Python -c "import numpy, PIL, pytest, matplotlib; print('NumPy', numpy.__version__, '| Pillow', PIL.__version__, '| Matplotlib', matplotlib.__version__)"
if ($LASTEXITCODE -ne 0) {
    throw "The selected interpreter is missing a required package (NumPy, Pillow, pytest or Matplotlib). Install the missing package into this exact interpreter with: & `"$Python`" -m pip install `"matplotlib>=3.8`". No environment will be created or replaced."
}

$RendererPath = Join-Path $RepoRoot "production\shots\act_ii_shot_2_2.py"
$ArchivePath = Join-Path $RepoRoot "production\shots\act_ii_shot_2_2.py.gz.b64"
$RestoreScript = Join-Path $RepoRoot "production\scripts\restore_compressed_source.py"
$ExpectedSha256 = "ee512801d048a1f63decc6a370df93375809931d43ca75d44059d906f9becdd7"

Write-Host "[2/5] Restoring and verifying the renderer source..." -ForegroundColor Cyan
& $Python $RestoreScript $ArchivePath --output $RendererPath --sha256 $ExpectedSha256
if ($LASTEXITCODE -ne 0) {
    throw "Renderer source restoration or SHA-256 verification failed."
}

Write-Host "[3/5] Running isolated Parseval mathematical tests..." -ForegroundColor Cyan
& $Python -m pytest "tests\cinema\test_parseval.py" -q
if ($LASTEXITCODE -ne 0) {
    throw "Parseval mathematical tests failed. The MP4 render was not started."
}

Write-Host "[4/5] Testing cinema package imports and transition contracts..." -ForegroundColor Cyan
& $Python -m pytest "tests\cinema\test_camera_and_transition.py" -q
if ($LASTEXITCODE -ne 0) {
    throw "Cinema package import/transition tests failed. The MP4 render was not started."
}

Write-Host "[5/5] Rendering Act II / Shot 2.2..." -ForegroundColor Cyan
$RenderArgs = @("--workers", [string]$Workers)
if ($NoResume) {
    $RenderArgs += "--no-resume"
}
& $Python $RendererPath @RenderArgs
if ($LASTEXITCODE -ne 0) {
    throw "Shot renderer failed. Inspect outputs\chunks and the per-chunk FFmpeg output."
}

$VideoPath = Join-Path $RepoRoot "outputs\DFT_STUDIO_ACT_II_SHOT_2_2_PARSEVAL_1080p24.mp4"
$PackagePath = Join-Path $RepoRoot "outputs\DFT_STUDIO_ACT_II_SHOT_2_2_PARSEVAL_1080p24.zip"
if (!(Test-Path $VideoPath) -or !(Test-Path $PackagePath)) {
    throw "Renderer returned without both the MP4 and ZIP delivery package."
}

Write-Host "Shot II/2.2 rendered. Inspect the contact sheet and QA manifest before marking it approved." -ForegroundColor Green
Write-Host "MP4: $VideoPath"
Write-Host "ZIP: $PackagePath"
