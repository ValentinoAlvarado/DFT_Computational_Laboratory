<#
Render a quality-controlled preview of the Outside In sphere-eversion scene.

Usage from the repository root:
    .\scripts\cinema\render_outside_in_preview.ps1
    .\scripts\cinema\render_outside_in_preview.ps1 -Device cpu

The script runs the sampled geometry preflight, then renders the shortened
Manim preview. It does not render the full feature or authorize a master.
#>
param(
    [ValidateSet("cuda", "cpu")]
    [string]$Device = "cuda"
)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $repoRoot

$python = Join-Path $repoRoot ".venv\Scripts\python.exe"
if (!(Test-Path $python)) {
    throw "Project virtual environment not found at $python. Create and activate .venv first."
}

Write-Host "Repository: $repoRoot"
Write-Host "Compute device: $Device"

$env:DFT_STUDIO_DEVICE = $Device
$env:DFT_STUDIO_OUTSIDE_IN_PREVIEW = "1"
$env:DFT_STUDIO_OUTSIDE_IN_TIME_LAW = "weierstrass"
$env:DFT_STUDIO_OUTSIDE_IN_KEYFRAMES = "25"

if ($Device -eq "cuda") {
    & $python -c "import torch; assert torch.cuda.is_available(), 'CUDA is unavailable'; print('CUDA:', torch.version.cuda); print('GPU:', torch.cuda.get_device_name(0))"
    if ($LASTEXITCODE -ne 0) {
        throw "CUDA preflight failed. Use -Device cpu only for an intentional reference render."
    }
}

# Do not render if either numerical geometry gate fails.
& $python scripts/cinema/export_eversion_sweep.py --device $Device
if ($LASTEXITCODE -ne 0) {
    throw "The sampled eversion geometry sweep failed. Rendering has been stopped."
}

& $python scripts/cinema/export_eversion_convergence.py --device $Device
if ($LASTEXITCODE -ne 0) {
    throw "The spatial/temporal acceptance-grid convergence gate failed. Rendering has been stopped."
}

# Preview: 1280x720 / 24 fps, reduced scene durations and 25 geometry keyframes.
# CUDA computes surface geometry; Cairo handles Manim vector rendering.
$mediaDirectory = Join-Path $repoRoot "outputs\cinema\eversion-preview"
New-Item -ItemType Directory -Force -Path $mediaDirectory | Out-Null

$manimArgs = @(
    "--renderer=cairo",
    "--disable_caching",
    "--resolution=1280,720",
    "--fps=24",
    "--format=mp4",
    "--media_dir",
    $mediaDirectory,
    "production/manim/scenes/outside_in_eversion.py",
    "OutsideInEversion",
    "--output_file",
    "outside_in_eversion_preview"
)

& $python -m manim @manimArgs
if ($LASTEXITCODE -ne 0) {
    throw "Manim preview render failed."
}

$video = Get-ChildItem -Path $mediaDirectory -Recurse -Filter "outside_in_eversion_preview.mp4" |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First 1

if ($null -eq $video) {
    throw "Manim returned success but the expected preview MP4 was not found under $mediaDirectory."
}

Write-Host ""
Write-Host "Preview rendered successfully:"
Write-Host $video.FullName
Write-Host "Run the render QA script after this preview is complete."
