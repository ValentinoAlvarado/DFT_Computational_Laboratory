[CmdletBinding()]
param(
    [string]$EdlPath = "production\manifests\approved_edl_v4_4.json",
    [string]$OutputRoot = "outputs\v4_4_full_production",
    [switch]$SkipRender,
    [switch]$SkipNarrationExtraction,
    [switch]$SkipSonification,
    [switch]$SkipProceduralAudio,
    [switch]$SkipInterludes,
    [switch]$SkipPictureAssembly,
    [switch]$SkipProvisionalSoundDesign,
    [switch]$ValidateOnly,
    [switch]$PrepareOnly
)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..\")).Path
Set-Location $repoRoot
. (Join-Path $PSScriptRoot "native_process_v4_4.ps1")

function Assert-Command {
    param([string]$Name)
    if (-not (Get-Command $Name -ErrorAction SilentlyContinue)) {
        throw "Required command not found on PATH: $Name"
    }
}

function Invoke-External {
    param(
        [string]$Description,
        [string]$Command,
        [string[]]$Arguments
    )
    Write-Host ""
    Write-Host "=== $Description ===" -ForegroundColor Cyan
    $commandInfo = Get-Command $Command -CommandType Application -ErrorAction Stop
    $logRoot = Join-Path $repoRoot "outputs\v4_4_full_production\logs"
    New-Item -ItemType Directory -Force -Path $logRoot | Out-Null
    $logKey = $Description -replace "[^A-Za-z0-9_-]", "_"
    $stdoutPath = Join-Path $logRoot "$logKey.stdout.log"
    $stderrPath = Join-Path $logRoot "$logKey.stderr.log"
    $processParameters = @{
        FilePath = $commandInfo.Source
        Arguments = $Arguments
        WorkingDirectory = $repoRoot
        StdOutPath = $stdoutPath
        StdErrPath = $stderrPath
    }
    $result = Invoke-CapturedNativeProcess @processParameters
    Show-CapturedNativeOutput -Result $result
    if ($result.ExitCode -ne 0) {
        throw (
            "{0} failed with exit code {1}. Logs: {2} ; {3}" -f
            $Description, $result.ExitCode, $stdoutPath, $stderrPath
        )
    }

}

Assert-Command "uv"
Assert-Command "ffmpeg"
Assert-Command "ffprobe"

$sourcePdf = "docs\source\DFT-STUDIO_Guion_Definitivo_v4_4.pdf"
if (-not (Test-Path $sourcePdf)) {
    throw "Authoritative source PDF is missing: $sourcePdf"
}
$inventoryPath = Join-Path $OutputRoot "render_inventory.csv"

if ($ValidateOnly) {
    if (-not (Test-Path $EdlPath)) {
        throw "Approved EDL not found: $EdlPath"
    }
    Invoke-External -Description "Validate all feature-film inputs" -Command "uv" -Arguments @(
        "run", "python", "-m", "dft_studio.production.feature_film_v4_4",
        "--edl", $EdlPath, "--inventory", $inventoryPath,
        "--output-dir", "outputs\v4_4_final", "--validate-only"
    )
    exit 0
}

if (-not $SkipRender) {
    $renderScript = Join-Path $PSScriptRoot "render_and_assemble_v4_4.ps1"
    Invoke-External -Description "Render and validate all 52 Manim shots at 1080p60" -Command "powershell" -Arguments @(
        "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", $renderScript,
        "-OutputRoot", $OutputRoot
    )
}

if (-not $SkipInterludes) {
    $interludeScript = Join-Path $PSScriptRoot "render_v4_4_interludes.ps1"
    $interludeOutput = Join-Path $OutputRoot "interludes"
    Invoke-External -Description "Render and validate 5 demonstrations and 12 scene transitions" -Command "powershell" -Arguments @(
        "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", $interludeScript,
        "-OutputRoot", $interludeOutput
    )
}

if (-not $SkipNarrationExtraction) {
    Invoke-External -Description "Extract source-faithful narration and shot mapping" -Command "uv" -Arguments @(
        "run", "python", "production/scripts/build_v4_4_audio_assets.py",
        "--source-pdf", $sourcePdf, "--output-dir", "outputs\v4_4_audio_assets"
    )
}

if (-not $SkipPictureAssembly) {
    $pictureAssemblyScript = Join-Path $PSScriptRoot "assemble_v4_4_picture_master.ps1"
    Invoke-External -Description "Assemble all 52 shots, 5 demonstrations and 12 transitions into a 51:36 picture master" -Command "powershell" -Arguments @(
        "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", $pictureAssemblyScript,
        "-OutputRoot", $OutputRoot
    )
}

if ($PrepareOnly -and -not $SkipProvisionalSoundDesign) {
    if ($SkipPictureAssembly) {
        throw "Provisional sound design requires the 51:36 picture master; remove -SkipPictureAssembly."
    }
    $soundDesignScript = Join-Path $PSScriptRoot "render_v4_4_sound_design.ps1"
    Invoke-External -Description "Render the complete 51:36 provisional sound-design master without narration" -Command "powershell" -Arguments @(
        "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", $soundDesignScript,
        "-OutputRoot", $OutputRoot
    )
}

if ($PrepareOnly) {
    Write-Host ""
    Write-Host "PROVISIONAL AV MASTER COMPLETE: 51:36 picture, mathematical sonification, original music and ambience." -ForegroundColor Green
    Write-Host "Picture: $OutputRoot\picture_master\DFT_STUDIO_V4_4_PICTURE_MASTER.mp4"
    Write-Host "Audiovisual cut: $OutputRoot\sound_design\DFT_STUDIO_V4_4_SOUND_DESIGN_MASTER.mp4"
    Write-Host "Narration is not included. Final narrated lock requires 52 recorded takes, measured timings and an approved audio EDL."
    exit 0
}

if (-not (Test-Path $EdlPath)) {
    throw "Approved EDL not found: $EdlPath. Complete production/manifests/approved_edl_v4_4.example.json and save it as approved_edl_v4_4.json."
}

if (-not $SkipSonification) {
    Invoke-External -Description "Generate continuous S01-S12 sonification from the approved EDL" -Command "uv" -Arguments @(
        "run", "python", "-m", "dft_studio.production.sonification_v4_4",
        "--mode", "full", "--edl", $EdlPath,
        "--out-dir", "outputs\v4_4_sonification_full"
    )
}

if (-not $SkipProceduralAudio) {
    Invoke-External -Description "Generate continuous original music and ambience stems" -Command "uv" -Arguments @(
        "run", "python", "-m", "dft_studio.production.procedural_audio_v4_4",
        "--edl", $EdlPath,
        "--output-dir", "outputs\v4_4_full_production\audio"
    )
}

Invoke-External -Description "Validate, mix and assemble the final feature film" -Command "uv" -Arguments @(
    "run", "python", "-m", "dft_studio.production.feature_film_v4_4",
    "--edl", $EdlPath, "--inventory", $inventoryPath,
    "--output-dir", "outputs\v4_4_final"
)

Write-Host ""
Write-Host "DFT-STUDIO V4.4 MASTER RENDER COMPLETED." -ForegroundColor Green
Write-Host "Output: outputs\v4_4_final\DFT_STUDIO_V4_4_MASTER.mp4"
