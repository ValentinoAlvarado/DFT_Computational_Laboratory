[CmdletBinding()]
param(
    [string]$OutputRoot = "outputs\v4_4_full_production\interludes"
)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..\")).Path
Set-Location $repoRoot
. (Join-Path $PSScriptRoot "native_process_v4_4.ps1")

$sceneFile = "production\manim\scenes\v4_4_feature_interludes.py"
$renderRoot = Join-Path $OutputRoot "manim_media"
$inventoryPath = Join-Path $OutputRoot "interlude_inventory.csv"
$logRoot = Join-Path $OutputRoot "logs"

if (-not (Test-Path $sceneFile)) {
    throw "Interlude Manim module not found: $sceneFile"
}
foreach ($commandName in @("uv", "ffprobe")) {
    if (-not (Get-Command $commandName -ErrorAction SilentlyContinue)) {
        throw "Required command not found on PATH: $commandName"
    }
}

$uvPath = (Get-Command "uv" -CommandType Application).Source
$ffprobePath = (Get-Command "ffprobe" -CommandType Application).Source
New-Item -ItemType Directory -Force -Path $OutputRoot, $renderRoot, $logRoot | Out-Null

$specs = @(
    @{ Class="D01FourierPartialSums"; Kind="demonstration"; Id="DEMO-01"; Duration=48.0 },
    @{ Class="D02FftButterfly"; Kind="demonstration"; Id="DEMO-02"; Duration=48.0 },
    @{ Class="D03PoleCrossing"; Kind="demonstration"; Id="DEMO-03"; Duration=48.0 },
    @{ Class="D04DispersiveWavePacket"; Kind="demonstration"; Id="DEMO-04"; Duration=48.0 },
    @{ Class="D05ProgressiveReconstruction"; Kind="demonstration"; Id="DEMO-05"; Duration=48.0 },
    @{ Class="T01HeatToHilbert"; Kind="transition"; Id="TRANSITION-01"; Duration=10.0 },
    @{ Class="T02HilbertToContinuousFourier"; Kind="transition"; Id="TRANSITION-02"; Duration=10.0 },
    @{ Class="T03LtiToResidues"; Kind="transition"; Id="TRANSITION-03"; Duration=10.0 },
    @{ Class="T04ResiduesToSampling"; Kind="transition"; Id="TRANSITION-04"; Duration=10.0 },
    @{ Class="T05SamplingToFft"; Kind="transition"; Id="TRANSITION-05"; Duration=10.0 },
    @{ Class="T06FftToContour"; Kind="transition"; Id="TRANSITION-06"; Duration=10.0 },
    @{ Class="T07ContourToZPlane"; Kind="transition"; Id="TRANSITION-07"; Duration=10.0 },
    @{ Class="T08FiltersToPowerSystems"; Kind="transition"; Id="TRANSITION-08"; Duration=10.0 },
    @{ Class="T09PowerToBiosignals"; Kind="transition"; Id="TRANSITION-09"; Duration=10.0 },
    @{ Class="T10ImagingToDispersiveWaves"; Kind="transition"; Id="TRANSITION-10"; Duration=10.0 },
    @{ Class="T11DispersiveWavesToUncertainty"; Kind="transition"; Id="TRANSITION-11"; Duration=10.0 },
    @{ Class="T12UncertaintyToUnifiedOrbit"; Kind="transition"; Id="TRANSITION-12"; Duration=10.0 }
)

$inventory = [System.Collections.Generic.List[object]]::new()
$index = 0
foreach ($item in $specs) {
    $index++
    $className = [string]$item.Class
    $fileName = "$($item.Id).mp4"
    $targetPath = Join-Path $OutputRoot $fileName
    $logPath = Join-Path $logRoot "$className.log"

    Write-Host ("[{0}/17] Rendering {1} - {2}" -f $index, $item.Id, $className) -ForegroundColor Cyan
    $manimArguments = @(
        "run", "manim", "-qh", "--fps", "60",
        "--renderer=cairo", "--disable_caching",
        "--media_dir", $renderRoot, $sceneFile, $className
    )
    $stderrLogPath = Join-Path $logRoot "$className.stderr.log"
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
        throw (
            "Manim failed for {0}, exit code {1}. Logs: {2} ; {3}" -f
            $className, $manimExitCode, $logPath, $stderrLogPath
        )
    }

    $rendered = Get-ChildItem -Path $renderRoot -Recurse -File -Filter "$className.mp4" |
        Sort-Object LastWriteTime -Descending |
        Select-Object -First 1
    if (-not $rendered) {
        throw "Rendered MP4 not found for $className."
    }

    $probeArguments = @(
        "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate:format=duration",
        "-of", "json",
        $rendered.FullName
    )
    $probeStdout = Join-Path $logRoot "$className.ffprobe.stdout.log"
    $probeStderr = Join-Path $logRoot "$className.ffprobe.stderr.log"
    $probeProcessParameters = @{
        FilePath = $ffprobePath
        Arguments = $probeArguments
        WorkingDirectory = $repoRoot
        StdOutPath = $probeStdout
        StdErrPath = $probeStderr
    }
    $probeResult = Invoke-CapturedNativeProcess @probeProcessParameters
    if ($probeResult.ExitCode -ne 0) {
        Show-CapturedNativeOutput -Result $probeResult
        throw "ffprobe failed for $($rendered.FullName)."
    }
    $probeText = [System.IO.File]::ReadAllText($probeStdout)
    $probe = ConvertFrom-Json -InputObject $probeText
    $stream = $probe.streams | Select-Object -First 1
    if (-not $stream) {
        throw "No video stream found for $className."
    }

    $duration = [double]::Parse(
        [string]$probe.format.duration,
        [Globalization.CultureInfo]::InvariantCulture
    )
    $expectedDuration = [double]$item.Duration
    $frameRate = [string]$stream.r_frame_rate
    $actualFormat = "{0}x{1} at {2}" -f $stream.width, $stream.height, $frameRate

    if (
        [math]::Abs($duration - $expectedDuration) -gt (1.0 / 60.0) -or
        $stream.width -ne 1920 -or
        $stream.height -ne 1080 -or
        $frameRate -ne "60/1"
    ) {
        throw (
            "Invalid interlude {0}: duration {1:N3}s, format {2}; " +
            "expected {3:N3}s and 1920x1080 at 60/1." -f
            $className, $duration, $actualFormat, $expectedDuration
        )
    }

    Copy-Item -LiteralPath $rendered.FullName -Destination $targetPath -Force
    $inventory.Add([pscustomobject]@{
        segment_id = $item.Id
        kind = $item.Kind
        manim_class = $className
        duration_seconds = $duration
        width = $stream.width
        height = $stream.height
        fps = $frameRate
        path = (Resolve-Path $targetPath).Path
    })
    $inventory | Export-Csv -NoTypeInformation -Encoding UTF8 $inventoryPath
}

$demoSeconds = (
    $inventory |
    Where-Object { $_.kind -eq "demonstration" } |
    Measure-Object -Property duration_seconds -Sum
).Sum
$transitionSeconds = (
    $inventory |
    Where-Object { $_.kind -eq "transition" } |
    Measure-Object -Property duration_seconds -Sum
).Sum

if (
    $inventory.Count -ne 17 -or
    [math]::Abs($demoSeconds - 240.0) -gt 0.02 -or
    [math]::Abs($transitionSeconds - 120.0) -gt 0.02
) {
    throw "Interlude inventory or duration budget is incomplete."
}

Write-Host ""
Write-Host "INTERLUDES COMPLETE: 5 demonstrations + 12 transitions." -ForegroundColor Green
Write-Host ("Demonstrations: {0:N2} s; transitions: {1:N2} s." -f $demoSeconds, $transitionSeconds)
Write-Host "Assets: $OutputRoot"
Write-Host "Inventory: $inventoryPath"
