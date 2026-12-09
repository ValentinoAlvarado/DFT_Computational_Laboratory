<#
Render the twelve-scene Fourier / complex-analysis / Z-transform discovery film.

Examples:
    .\scripts\cinema\render_fourier_z_discovery.ps1 -Preview
    .\scripts\cinema\render_fourier_z_discovery.ps1 -Preview -Scene S05MobiusDPSS
    .\scripts\cinema\render_fourier_z_discovery.ps1 -Scene S01NautilusContour

CUDA performs the numerical models. Manim Cairo performs vector/video rendering.
A PASS from the metadata QA does not replace human scientific and visual approval.
#>
param(
    [ValidateSet(
        "All",
        "S01NautilusContour",
        "S02GibbsProjection",
        "S03CauchyLaurentResidues",
        "S04SEMDrudeSpectralZones",
        "S05MobiusDPSS",
        "S06DFTButterflies",
        "S07ZPlaneMAF",
        "S08QuaternionStokes",
        "S09GraphHilbert",
        "S10PDEVonNeumann",
        "S11InverseKSpace",
        "S12OrbitalSynthesis"
    )]
    [string]$Scene = "All",
    [switch]$Preview,
    [ValidateSet("cuda", "cpu")]
    [string]$Device = "cuda"
)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $repoRoot

$python = Join-Path $repoRoot ".venv\Scripts\python.exe"
if (!(Test-Path $python)) {
    throw "Project virtual environment not found at $python."
}

$allScenes = @(
    "S01NautilusContour",
    "S02GibbsProjection",
    "S03CauchyLaurentResidues",
    "S04SEMDrudeSpectralZones",
    "S05MobiusDPSS",
    "S06DFTButterflies",
    "S07ZPlaneMAF",
    "S08QuaternionStokes",
    "S09GraphHilbert",
    "S10PDEVonNeumann",
    "S11InverseKSpace",
    "S12OrbitalSynthesis"
)
$sceneNames = if ($Scene -eq "All") { $allScenes } else { @($Scene) }

Write-Host "Repository: $repoRoot"
Write-Host "Scenes: $($sceneNames -join ', ')"
Write-Host "Compute device: $Device"

$env:DFT_STUDIO_DEVICE = $Device
$env:DFT_STUDIO_DISCOVERY_PREVIEW = if ($Preview) { "1" } else { "0" }

& $python -c "import manim; from manim import ThreeDScene, Surface; print('Manim:', manim.__version__); print('3D API: PASS')"
if ($LASTEXITCODE -ne 0) {
    throw "Manim could not be imported from the project environment."
}

foreach ($tool in @("latex", "dvisvgm", "ffmpeg", "ffprobe")) {
    if (-not (Get-Command $tool -ErrorAction SilentlyContinue)) {
        throw "Required executable '$tool' is not available on PATH."
    }
}
Write-Host "LaTeX, dvisvgm, FFmpeg and ffprobe: available"

if ($Device -eq "cuda") {
    & $python -c "import torch; assert torch.cuda.is_available(), 'CUDA unavailable'; print('CUDA:', torch.version.cuda); print('GPU:', torch.cuda.get_device_name(0))"
    if ($LASTEXITCODE -ne 0) {
        throw "CUDA preflight failed. Use -Device cpu only for an intentional reference render."
    }
}

& $python -c "import json; from dft_studio.cinema.fourier_z_discovery import discovery_numerical_audit; report = discovery_numerical_audit(); print(json.dumps(report, indent=2)); assert report['status'] == 'PASS', report['checks']"
if ($LASTEXITCODE -ne 0) {
    throw "The Fourier/Z numerical audit failed. Rendering has been stopped."
}

if ($Preview) {
    $width = 1280
    $height = 720
    $fps = 24
    $mediaDirectory = Join-Path $repoRoot "outputs\cinema\fourier-z-discovery-preview"
} else {
    $width = 1920
    $height = 1080
    $fps = 60
    $mediaDirectory = Join-Path $repoRoot "outputs\cinema\fourier-z-discovery"
}

New-Item -ItemType Directory -Force -Path $mediaDirectory | Out-Null
$renderStarted = Get-Date
$sceneFile = "production/manim/scenes/fourier_z_discovery.py"
$manimArgs = @(
    "--renderer=cairo",
    "--disable_caching",
    "--resolution=$width,$height",
    "--fps=$fps",
    "--format=mp4",
    "--media_dir",
    $mediaDirectory,
    $sceneFile
) + $sceneNames

& $python -m manim @manimArgs
if ($LASTEXITCODE -ne 0) {
    throw "Manim rendering failed. Inspect the first failing scene before retrying."
}

$videos = Get-ChildItem -Path $mediaDirectory -Recurse -Filter "*.mp4" |
    Where-Object {
        ($sceneNames -contains $_.BaseName) -and ($_.LastWriteTime -ge $renderStarted)
    }

if ($videos.Count -ne $sceneNames.Count) {
    throw "Expected $($sceneNames.Count) scene videos, found $($videos.Count) under $mediaDirectory."
}

$qaScript = Join-Path $repoRoot "scripts\cinema\qa_outside_in_eversion_render.py"
foreach ($video in $videos) {
    $qaDirectory = Join-Path $video.DirectoryName ($video.BaseName + "-qa")
    Write-Host ""
    Write-Host "Render QA: $($video.FullName)"
    & $python $qaScript --video $video.FullName --output-dir $qaDirectory --expected-width $width --expected-height $height --expected-fps $fps
    if ($LASTEXITCODE -ne 0) {
        throw "Metadata/frame-extraction QA failed for $($video.Name)."
    }
}


if ($Scene -eq "All") {
    $cameraSceneArgs = @(
        "--renderer=cairo",
        "--disable_caching",
        "--resolution=$width,$height",
        "--fps=$fps",
        "--format=mp4",
        "--media_dir",
        $mediaDirectory,
        $sceneFile,
        "S06AuxiliaryCamera"
    )
    & $python -m manim @cameraSceneArgs
    if ($LASTEXITCODE -ne 0) {
        throw "The auxiliary DFT phase camera failed to render."
    }
    $cameraMatches = @(
        Get-ChildItem -Path $mediaDirectory -Recurse -Filter "S06AuxiliaryCamera.mp4" |
            Where-Object { $_.LastWriteTime -ge $renderStarted }
    )
    if ($cameraMatches.Count -ne 1) {
        throw "Expected one S06 auxiliary-camera render, found $($cameraMatches.Count)."
    }
    $cameraInsertPath = $cameraMatches[0].FullName
}

if ($Scene -eq "All") {
    $assemblyScript = Join-Path $repoRoot "scripts\cinema\assemble_fourier_z_discovery.py"
    $videoByName = @{}
    foreach ($video in $videos) {
        $videoByName[$video.BaseName] = $video.FullName
    }
    $orderedVideoPaths = @(
        foreach ($sceneName in $sceneNames) {
            if (-not $videoByName.ContainsKey($sceneName)) {
                throw "Missing rendered video for scene '$sceneName'."
            }
            $videoByName[$sceneName]
        }
    )
    $assemblyArgs = @(
        "--manifest", (Join-Path $repoRoot "production\manifests\fourier_z_discovery.json"),
        "--output-dir", $mediaDirectory,
        "--expected-width", "$width",
        "--expected-height", "$height",
        "--expected-fps", "$fps"
    )
    if ($Preview) { $assemblyArgs += "--preview" }
    $assemblyArgs += @(
        "--camera-insert", $cameraInsertPath,
        "--camera-insert-start", "159.45",
        "--camera-insert-duration", "17.0"
    )
    foreach ($videoPath in $orderedVideoPaths) {
        $assemblyArgs += @("--video", $videoPath)
    }
    & $python $assemblyScript @assemblyArgs
    if ($LASTEXITCODE -ne 0) {
        throw "Full-film assembly or master QA failed. Inspect the assembler diagnostics."
    }
}

Write-Host ""
Write-Host "All selected scene renders completed and passed metadata/frame-extraction QA."
if ($Scene -eq "All") {
    $masterName = if ($Preview) { "DFT_STUDIO_FOURIER_Z_DISCOVERY_PREVIEW_720p24.mp4" } else { "DFT_STUDIO_FOURIER_Z_DISCOVERY_PICTURE_MASTER_1080p60.mp4" }
    $masterPath = Join-Path $mediaDirectory $masterName
    Write-Host "FULL FILM: $masterPath"
    Write-Host "CONTACT SHEET: $(Join-Path $mediaDirectory 'fourier_z_discovery_contact_sheet.jpg')"
    Write-Host "QA REPORT: $(Join-Path $mediaDirectory 'fourier_z_discovery_master_qa.json')"
}
Write-Host "Human review of every scene MP4 and the global contact sheet remains mandatory."
