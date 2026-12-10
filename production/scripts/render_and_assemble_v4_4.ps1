[CmdletBinding()]
param(
    [string]$OutputRoot = "outputs\v4_4_full_production",
    [switch]$SkipRender
)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..\")).Path
$sceneFile = Join-Path $repoRoot "production\manim\scenes\v4_4_critical_scenes.py"
$shotList = Join-Path $repoRoot "production\manifests\shot_list_v4_4_render_audit.csv"
$mediaDir = Join-Path $repoRoot $OutputRoot
$inventoryPath = Join-Path $mediaDir "render_inventory.csv"
$concatPath = Join-Path $mediaDir "concat_list.txt"
$masterPath = Join-Path $mediaDir "DFT_STUDIO_V4_4_picture_only.mp4"
$logDir = Join-Path $mediaDir "logs"

New-Item -ItemType Directory -Force -Path $mediaDir, $logDir | Out-Null
if (-not (Test-Path $sceneFile)) { throw "Manim scene module not found: $sceneFile" }
if (-not (Test-Path $shotList)) { throw "Shot manifest not found: $shotList" }

$shots = Import-Csv $shotList
if ($shots.Count -ne 52) { throw "Expected 52 shots; found $($shots.Count)." }

$inventory = [System.Collections.Generic.List[object]]::new()
$index = 0

foreach ($shot in $shots) {
    $index++
    $shotId = $shot.shot_id
    $className = $shot.manim_class
    if ([string]::IsNullOrWhiteSpace($className)) {
        throw "Missing Manim class for shot $shotId."
    }

    $existing = Get-ChildItem $mediaDir -Recurse -File -Filter "$className.mp4" -ErrorAction SilentlyContinue |
        Where-Object { $_.FullName -notmatch "\\logs\\" } |
        Sort-Object LastWriteTime -Descending |
        Select-Object -First 1

    if (-not $SkipRender -or -not $existing) {
        Write-Host "[$index/52] Rendering $shotId — $className" -ForegroundColor Cyan
        $log = Join-Path $logDir "$shotId.log"
        & uv run manim -qh --fps 60 --renderer=cairo --disable_caching --media_dir $mediaDir $sceneFile $className 2>&1 |
            Tee-Object -FilePath $log
        if ($LASTEXITCODE -ne 0) {
            $inventory.Add([pscustomobject]@{
                shot_id=$shotId; manim_class=$className; status="FAILED"; duration_s=$null; width=$null; height=$null; fps=$null; path=$null
            })
            $inventory | Export-Csv -NoTypeInformation -Encoding UTF8 $inventoryPath
            throw "Manim failed for $shotId ($className). See $log"
        }
        $existing = Get-ChildItem $mediaDir -Recurse -File -Filter "$className.mp4" |
            Where-Object { $_.FullName -notmatch "\\logs\\" } |
            Sort-Object LastWriteTime -Descending |
            Select-Object -First 1
    }

    if (-not $existing) { throw "Rendered MP4 not found for $shotId ($className)." }

    $probeJson = & ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,codec_name -show_entries format=duration -of json $existing.FullName
    if ($LASTEXITCODE -ne 0) { throw "ffprobe failed for $($existing.FullName)" }
    $probe = $probeJson | ConvertFrom-Json
    $stream = $probe.streams | Select-Object -First 1
    $duration = [double]::Parse($probe.format.duration, [Globalization.CultureInfo]::InvariantCulture)
    $fps = $stream.r_frame_rate

    if ($stream.width -ne 1920 -or $stream.height -ne 1080 -or $fps -ne "60/1") {
        throw "Unexpected format for shot $shotId. Got $($stream.width)x$($stream.height) @ $fps; expected 1920x1080 @ 60/1."
    }

    $inventory.Add([pscustomobject]@{
        shot_id=$shotId; manim_class=$className; status="RENDERED"; duration_s=$duration
        width=$stream.width; height=$stream.height; fps=$fps; path=$existing.FullName
    })
    $inventory | Export-Csv -NoTypeInformation -Encoding UTF8 $inventoryPath
}

if ($inventory.Count -ne 52 -or @($inventory | Where-Object status -ne "RENDERED").Count -gt 0) {
    throw "Render inventory is incomplete. Inspect $inventoryPath."
}

$concatLines = foreach ($item in $inventory) {
    $escaped = $item.path.Replace("\", "/").Replace("'", "'\''")
    "file '$escaped'"
}
[System.IO.File]::WriteAllLines($concatPath, $concatLines, [System.Text.UTF8Encoding]::new($false))

Write-Host "Assembling picture-only sequence from 52 clips..." -ForegroundColor Cyan
& ffmpeg -y -f concat -safe 0 -i $concatPath -an -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r 60 -movflags +faststart $masterPath
if ($LASTEXITCODE -ne 0) { throw "FFmpeg assembly failed." }

$masterProbe = & ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 $masterPath
if ($LASTEXITCODE -ne 0) { throw "Could not verify assembled picture-only file." }

$totalClipSeconds = ($inventory | Measure-Object -Property duration_s -Sum).Sum
Write-Host ""
Write-Host "PICTURE-ONLY ASSEMBLY COMPLETE" -ForegroundColor Green
Write-Host "Clips: 52/52"
Write-Host ("Sum of clip durations: {0:N2} s" -f $totalClipSeconds)
Write-Host ("Master duration: {0} s" -f $masterProbe.Trim())
Write-Host "Output: $masterPath"
Write-Host "Inventory: $inventoryPath"
Write-Warning "This is a picture-only assembly with hard cuts. It is NOT the 51:36 final film: narration, 240 s of demonstrations, 120 s of designed transitions, music, subtitles, and final mix are not inserted by this script."
