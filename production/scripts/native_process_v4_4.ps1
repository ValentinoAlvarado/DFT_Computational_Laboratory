function ConvertTo-WindowsProcessArgument {
    param(
        [Parameter(Mandatory = $true)]
        [AllowEmptyString()]
        [string]$Value
    )

    $escaped = [regex]::Replace($Value, '(\\*)"', '$1$1\"')
    $escaped = [regex]::Replace($escaped, '(\\+)$', '$1$1')
    return '"' + $escaped + '"'
}

function Invoke-CapturedNativeProcess {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [string]$FilePath,
        [Parameter(Mandatory = $true)]
        [string[]]$Arguments,
        [Parameter(Mandatory = $true)]
        [string]$WorkingDirectory,
        [Parameter(Mandatory = $true)]
        [string]$StdOutPath,
        [Parameter(Mandatory = $true)]
        [string]$StdErrPath
    )

    $stdoutDirectory = Split-Path -Parent $StdOutPath
    $stderrDirectory = Split-Path -Parent $StdErrPath
    New-Item -ItemType Directory -Force -Path $stdoutDirectory, $stderrDirectory |
        Out-Null

    $quotedArguments = foreach ($argument in $Arguments) {
        ConvertTo-WindowsProcessArgument -Value ([string]$argument)
    }
    $argumentLine = $quotedArguments -join " "

    $startParameters = @{
        FilePath = $FilePath
        ArgumentList = $argumentLine
        WorkingDirectory = $WorkingDirectory
        Wait = $true
        PassThru = $true
        NoNewWindow = $true
        RedirectStandardOutput = $StdOutPath
        RedirectStandardError = $StdErrPath
    }
    $process = Start-Process @startParameters

    return [pscustomobject]@{
        ExitCode = [int]$process.ExitCode
        StdOutPath = $StdOutPath
        StdErrPath = $StdErrPath
        ProcessId = [int]$process.Id
    }
}

function Show-CapturedNativeOutput {
    param(
        [Parameter(Mandatory = $true)]
        $Result
    )

    if (Test-Path -LiteralPath $Result.StdOutPath) {
        $stdout = [System.IO.File]::ReadAllText($Result.StdOutPath)
        if (-not [string]::IsNullOrWhiteSpace($stdout)) {
            Write-Host $stdout
        }
    }

    if (Test-Path -LiteralPath $Result.StdErrPath) {
        $stderr = [System.IO.File]::ReadAllText($Result.StdErrPath)
        if (-not [string]::IsNullOrWhiteSpace($stderr)) {
            Write-Host $stderr -ForegroundColor DarkYellow
        }
    }
}
