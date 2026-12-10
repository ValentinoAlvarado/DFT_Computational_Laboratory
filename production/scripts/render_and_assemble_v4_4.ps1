[CmdletBinding()]
param(
    [string]$OutputRoot = "outputs\v4_4_full_production",
    [switch]$SkipRender
)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..\")).Path
Set-Location $repoRoot
. (Join-Path $PSScriptRoot "native_process_v4_4.ps1")

$sceneFile = Join-Path $repoRoot "production\manim\scenes\v4_4_critical_scenes.py"
$shotList = Join-Path $repoRoot "production\manifests\shot_list_v4_4_render_audit.csv"
$mediaDir = Join-Path $repoRoot $OutputRoot
$inventoryPath = Join-Path $mediaDir "render_inventory.csv"
$concatPath = Join-Path $mediaDir "concat_list.txt"
$masterPath = Join-Path $mediaDir "DFT_STUDIO_V4_4_picture_only.mp4"
$logDir = Join-Path $mediaDir "logs"

foreach ($commandName in @("uv", "ffmpeg", "ffprobe")) {
    if (-not (Get-Command $commandName -ErrorAction SilentlyContinue)) {
        throw "Required command not found on PATH: $commandName"
    }
}

$uvPath = (Get-Command "uv" -CommandType Application).Source
$ffmpegPath = (Get-Command "ffmpeg" -CommandType Application).Source
$ffprobePath = (Get-Command "ffprobe" -CommandType Application).Source
New-Item -ItemType Directory -Force -Path $mediaDir, $logDir | Out-Null
if (-not (Test-Path $sceneFile)) {
    throw "Manim scene module not found: $sceneFile"
}
if (-not (Test-Path $shotList)) {
    throw "Shot manifest not found: $shotList"
}

$shots = @(Import-Csv $shotList)
if ($shots.Count -ne 52) {
    throw "Expected 52 shots; found $($shots.Count)."
}

$shotIds = @($shots | ForEach-Object { $_.shot_id })
if (@($shotIds | Select-Object -Unique).Count -ne 52) {
    throw "Shot manifest contains duplicate shot IDs."
}

$inventory = [System.Collections.Generic.List[object]]::new()
$index = 0

foreach ($shot in $shots) {
    $index++
    $shotId = [string]$shot.shot_id
    $className = [string]$shot.manim_class

    if ([string]::IsNullOrWhiteSpace($shotId)) {
        throw "Shot manifest contains an empty shot ID at row $index."
    }
    if ([string]::IsNullOrWhiteSpace($className)) {
        throw "Missing Manim class for shot $shotId."
    }

    $searchParams = @{
        Path = $mediaDir
        Recurse = $true
        File = $true
        Filter = "$className.mp4"
        ErrorAction = "SilentlyContinue"
    }
    $existing = Get-ChildItem @searchParams |
        Where-Object { $_.FullName -notmatch "[\\/]logs[\\/]" } |
        Sort-Object LastWriteTime -Descending |
        Select-Object -First 1

    if (-not $SkipRender -or -not $existing) {
        Write-Host "[$index/52] Rendering $shotId - $className" -ForegroundColor Cyan
        $logPath = Join-Path $logDir "$shotId.log"
        $manimArguments = @(
            "run", "manim", "-qh", "--fps", "60",
            "--renderer=cairo", "--disable_caching",
            "--media_dir", $mediaDir, $sceneFile, $className
        )
        $stderrLogPath = Join-Path $logDir "$shotId.stderr.log"
        $manimProcessParameters = @{
            FilePath = $uvPath
            Arguments = $manimArguments
            WorkingDirectory = $repoRoot
            StdOutPath = $logPath
            StdErrPath = $stderrLogPath
        }
        $manimResult = Invoke-CapturedNativeProcess @manimProcessParameters
        Show-CapturedNativeOutput -Result $manimResult
        $manimExitCode = $manimResult.ExitCode

        if ($manimExitCode -ne 0) {
            $inventory.Add([pscustomobject]@{
                shot_id = $shotId
                manim_class = $className
                status = "FAILED"
                duration_s = $null
                width = $null
                height = $null
                fps = $null
                path = $null
            })
            $inventory | Export-Csv -NoTypeInformation -Encoding UTF8 $inventoryPath
            throw (
                "Manim failed for {0} ({1}), exit code {2}. Logs: {3} ; {4}" -f
                $shotId, $className, $manimExitCode, $logPath, $stderrLogPath
            )
        }

        $existing = Get-ChildItem @searchParams |
            Where-Object { $_.FullName -notmatch "[\\/]logs[\\/]" } |
            Sort-Object LastWriteTime -Descending |
            Select-Object -First 1
    }

    if (-not $existing) {
        throw "Rendered MP4 not found for $shotId ($className)."
    }

    $probeArguments = @(
        "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate,codec_name:format=duration",
        "-of", "json",
        $existing.FullName
    )
    $probeStdoutPath = Join-Path $logDir "$shotId.ffprobe.stdout.log"
    $probeStderrPath = Join-Path $logDir "$shotId.ffprobe.stderr.log"
    $probeProcessParameters = @{
        FilePath = $ffprobePath
        Arguments = $probeArguments
        WorkingDirectory = $repoRoot
        StdOutPath = $probeStdoutPath
        StdErrPath = $probeStderrPath
    }
    $probeResult = Invoke-CapturedNativeProcess @probeProcessParameters
    if ($probeResult.ExitCode -ne 0) {
        Show-CapturedNativeOutput -Result $probeResult
        throw "ffprobe failed for $($existing.FullName)."
    }

    $probeText = [System.IO.File]::ReadAllText($probeStdoutPath)
    $probe = ConvertFrom-Json -InputObject $probeText
    $stream = $probe.streams | Select-Object -First 1
    if (-not $stream) {
        throw "No video stream found in $($existing.FullName)"
    }

    $duration = [double]::Parse(
        [string]$probe.format.duration,
        [Globalization.CultureInfo]::InvariantCulture
    )
    $fps = [string]$stream.r_frame_rate

    if (
        $stream.width -ne 1920 -or
        $stream.height -ne 1080 -or
        $fps -ne "60/1"
    ) {
        $actualFormat = "{0}x{1} at {2}" -f $stream.width, $stream.height, $fps
        $expectedFormat = "1920x1080 at 60/1"
        throw (
            "Unexpected format for shot {0}. Got {1}; expected {2}." -f
            $shotId, $actualFormat, $expectedFormat
        )
    }

    if ([double]::IsNaN($duration) -or $duration -le 0) {
        throw "Invalid video duration for shot $shotId."
    }

    $inventory.Add([pscustomobject]@{
        shot_id = $shotId
        manim_class = $className
        status = "RENDERED"
        duration_s = $duration
        width = $stream.width
        height = $stream.height
        fps = $fps
        path = $existing.FullName
    })
    $inventory | Export-Csv -NoTypeInformation -Encoding UTF8 $inventoryPath
}

$failedCount = @($inventory | Where-Object { $_.status -ne "RENDERED" }).Count
if ($inventory.Count -ne 52 -or $failedCount -gt 0) {
    throw "Render inventory is incomplete. Inspect $inventoryPath."
}

$concatLines = foreach ($item in $inventory) {
    $escaped = ([string]$item.path).Replace("\", "/").Replace("'", "'\''")
    "file '$escaped'"
}
[System.IO.File]::WriteAllLines(
    $concatPath,
    [string[]]$concatLines,
    [System.Text.UTF8Encoding]::new($false)
)

Write-Host "Assembling picture-only sequence from 52 clips..." -ForegroundColor Cyan
$ffmpegArguments = @(
    "-y",
    "-f", "concat",
    "-safe", "0",
    "-i", $concatPath,
    "-an",
    "-c:v", "libx264",
    "-preset", "slow",
    "-crf", "18",
    "-pix_fmt", "yuv420p",
    "-r", "60",
    "-movflags", "+faststart",
    $masterPath
)
$ffmpegStdoutPath = Join-Path $logDir "picture-assembly.stdout.log"
$ffmpegStderrPath = Join-Path $logDir "picture-assembly.stderr.log"
$ffmpegProcessParameters = @{
    FilePath = $ffmpegPath
    Arguments = $ffmpegArguments
    WorkingDirectory = $repoRoot
    StdOutPath = $ffmpegStdoutPath
    StdErrPath = $ffmpegStderrPath
}
$ffmpegResult = Invoke-CapturedNativeProcess @ffmpegProcessParameters
Show-CapturedNativeOutput -Result $ffmpegResult
if ($ffmpegResult.ExitCode -ne 0) {
    throw "FFmpeg picture-only assembly failed with exit code $($ffmpegResult.ExitCode)."
}

$masterProbeArguments = @(
    "-v", "error",
    "-show_entries", "format=duration",
    "-of", "default=noprint_wrappers=1:nokey=1",
    $masterPath
)
$masterProbeStdoutPath = Join-Path $logDir "picture-master.ffprobe.stdout.log"
$masterProbeStderrPath = Join-Path $logDir "picture-master.ffprobe.stderr.log"
$masterProbeParameters = @{
    FilePath = $ffprobePath
    Arguments = $masterProbeArguments
    WorkingDirectory = $repoRoot
    StdOutPath = $masterProbeStdoutPath
    StdErrPath = $masterProbeStderrPath
}
$masterProbeResult = Invoke-CapturedNativeProcess @masterProbeParameters
if ($masterProbeResult.ExitCode -ne 0) {
    Show-CapturedNativeOutput -Result $masterProbeResult
    throw "Could not verify assembled picture-only file."
}
$masterProbe = [System.IO.File]::ReadAllText($masterProbeStdoutPath)

$totalClipSeconds = (
    $inventory | Measure-Object -Property duration_s -Sum
).Sum
$masterDuration = ([string]$masterProbe).Trim()

Write-Host ""
Write-Host "PICTURE-ONLY ASSEMBLY COMPLETE" -ForegroundColor Green
Write-Host "Clips: 52/52"
Write-Host ("Sum of clip durations: {0:N2} s" -f $totalClipSeconds)
Write-Host ("Master duration: {0} s" -f $masterDuration)
Write-Host "Output: $masterPath"
Write-Host "Inventory: $inventoryPath"
Write-Warning (
    "This is a picture-only assembly with hard cuts. It is not the final " +
    "51:36 film. Narration, demonstrations, transitions, music, subtitles " +
    "and the final mix are assembled in the subsequent feature-film stage."
)
