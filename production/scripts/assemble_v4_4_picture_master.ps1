[CmdletBinding()]
param(
    [string]$OutputRoot = "outputs\v4_4_full_production"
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
$logRoot = Join-Path $OutputRoot "logs"
New-Item -ItemType Directory -Force -Path $pictureRoot, $logRoot | Out-Null

$arguments = @(
    "run", "python", "-m", "dft_studio.production.picture_master_v4_4",
    "--timing-manifest", (Join-Path $OutputRoot "shot_timing_manifest.json"),
    "--timeline", "production\manifests\timeline_v4_4_draft.json",
    "--interlude-manifest", "production\manifests\interlude_manifest_v4_4.json",
    "--shot-inventory", (Join-Path $OutputRoot "render_inventory.csv"),
    "--interlude-inventory", (Join-Path $OutputRoot "interludes\interlude_inventory.csv"),
    "--output-dir", $pictureRoot
)
$params = @{
    FilePath = (Get-Command "uv" -CommandType Application).Source
    Arguments = $arguments
    WorkingDirectory = $repoRoot
    StdOutPath = Join-Path $logRoot "picture-master.stdout.log"
    StdErrPath = Join-Path $logRoot "picture-master.stderr.log"
}
$result = Invoke-CapturedNativeProcess @params
Show-CapturedNativeOutput -Result $result
if ($result.ExitCode -ne 0) {
    throw "The 51:36 picture master could not be assembled. Inspect the picture-master logs."
}

$manifestPath = Join-Path $pictureRoot "picture_master_manifest.json"
$manifest = Get-Content -Raw -Path $manifestPath | ConvertFrom-Json
if (
    $manifest.status -ne "PICTURE_MASTER_COMPLETE_AUDIO_NOT_INCLUDED" -or
    [math]::Abs([double]$manifest.programme_duration_seconds - 3096.0) -gt 0.02
) {
    throw "Picture master did not pass its final 51:36 acceptance gate."
}

Write-Host ""
Write-Host "PICTURE MASTER COMPLETE: 51:36, 69/69 segments, 1080p60." -ForegroundColor Green
Write-Host "Output: $($manifest.output_file)"
Write-Warning "This is a picture master. Human narration and final audio mix are not included."
