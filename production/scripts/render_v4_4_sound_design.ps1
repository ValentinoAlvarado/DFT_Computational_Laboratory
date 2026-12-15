[CmdletBinding()]
param(
    [string]$OutputRoot = "outputs\v4_4_full_production",
    [switch]$KeepLosslessStems
)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $repoRoot
. (Join-Path $PSScriptRoot "native_process_v4_4.ps1")

foreach ($commandName in @("uv", "ffmpeg", "ffprobe")) {
    if (-not (Get-Command $commandName -ErrorAction SilentlyContinue)) {
        throw "Required command not found on PATH: $commandName"
    }
}

$pictureRoot = Join-Path $OutputRoot "picture_master"
$pictureMaster = Join-Path $pictureRoot "DFT_STUDIO_V4_4_PICTURE_MASTER.mp4"
$pictureEdl = Join-Path $pictureRoot "provisional_picture_edl.json"
$sourceManifest = "outputs\v4_4_audio_assets\v4_4_narration_manifest.json"
$soundRoot = Join-Path $OutputRoot "sound_design"
$logRoot = Join-Path $OutputRoot "logs"
New-Item -ItemType Directory -Force -Path $soundRoot, $logRoot | Out-Null

$arguments = @(
    "run", "python", "-m", "dft_studio.production.sound_design_master_v4_4",
    "--picture-master", $pictureMaster,
    "--picture-edl", $pictureEdl,
    "--timeline", "production\manifests\timeline_v4_4_draft.json",
    "--source-shot-manifest", $sourceManifest,
    "--output-dir", $soundRoot
)
if ($KeepLosslessStems) {
    $arguments += "--keep-lossless-stems"
}
$params = @{
    FilePath = (Get-Command "uv" -CommandType Application).Source
    Arguments = $arguments
    WorkingDirectory = $repoRoot
    StdOutPath = Join-Path $logRoot "sound-design-master.stdout.log"
    StdErrPath = Join-Path $logRoot "sound-design-master.stderr.log"
}
$result = Invoke-CapturedNativeProcess @params
Show-CapturedNativeOutput -Result $result
if ($result.ExitCode -ne 0) {
    throw "The provisional 51:36 audiovisual master failed. Inspect sound-design-master logs."
}

$manifestPath = Join-Path $soundRoot "sound_design_master_manifest.json"
$manifest = Get-Content -Raw -Path $manifestPath | ConvertFrom-Json
if (
    $manifest.status -ne "SOUND_DESIGN_MASTER_COMPLETE__VOICEOVER_NOT_INCLUDED" -or
    [math]::Abs([double]$manifest.programme_duration_seconds - 3096.0) -gt 0.05
) {
    throw "Sound-design master did not pass the 51:36 acceptance gate."
}

Write-Host ""
Write-Host "PROVISIONAL AUDIOVISUAL MASTER COMPLETE: 51:36, 1080p60, AAC 48 kHz stereo." -ForegroundColor Green
Write-Host "Output: $($manifest.output_file)"
Write-Warning "This cut contains mathematical sonification, original music and ambience; no spoken narration."
