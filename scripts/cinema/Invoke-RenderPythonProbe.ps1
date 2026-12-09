function Invoke-RenderPythonProbe {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)][string]$PythonPath,
        [Parameter(Mandatory = $true)][string]$ProbeScript,
        [Parameter(Mandatory = $true)][string]$LogPath
    )

    $PreviousErrorActionPreference = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $LogDirectory = Split-Path -Parent $LogPath
        if (-not (Test-Path -LiteralPath $LogDirectory)) {
            New-Item -ItemType Directory -Force -Path $LogDirectory | Out-Null
        }

        Write-Host "Diagnosing Python renderer modules with: $PythonPath" -ForegroundColor Cyan
        # In Windows PowerShell 5.1, native stderr becomes NativeCommandError.
        # Continue + 2>&1 ensures that it is collected instead of aborting the
        # parent script before LASTEXITCODE can be checked.
        $ProbeOutput = @(& $PythonPath $ProbeScript 2>&1)
        $ProbeExitCode = $LASTEXITCODE
        $ProbeLines = @($ProbeOutput | ForEach-Object { [string]$_ })
        $ProbeLines | Set-Content -LiteralPath $LogPath -Encoding UTF8
        foreach ($ProbeLine in $ProbeLines) {
            Write-Host $ProbeLine
        }
        Write-Host "Python diagnostic log: $LogPath" -ForegroundColor DarkGray
        return [int]$ProbeExitCode
    } finally {
        $ErrorActionPreference = $PreviousErrorActionPreference
    }
}
