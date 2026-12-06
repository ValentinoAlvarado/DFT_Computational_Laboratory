[CmdletBinding()]
param(
    [switch]$InstallBlender,
    [switch]$SkipDirectionProof
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$LogDir = Join-Path $RepoRoot 'outputs\installation'
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
$LogFile = Join-Path $LogDir 'install_v3_render_environment.log'
Start-Transcript -Path $LogFile -Append | Out-Null

function Require-Command([string]$Name, [string]$Purpose) {
    $cmd = Get-Command $Name -ErrorAction SilentlyContinue
    if (-not $cmd) {
        throw "Missing required command '$Name' ($Purpose). Install it and rerun this script."
    }
    return $cmd.Source
}

try {
    Push-Location $RepoRoot
    Write-Host "DFT-STUDIO V3 render environment" -ForegroundColor Cyan
    Write-Host "Repository: $RepoRoot"

    # Reuse the repository's existing .venv. Never create a replacement environment.
    $VenvPython = Join-Path $RepoRoot '.venv\Scripts\python.exe'
    if (Test-Path $VenvPython) {
        $env:VIRTUAL_ENV = Join-Path $RepoRoot '.venv'
        $env:PATH = (Join-Path $RepoRoot '.venv\Scripts') + ';' + $env:PATH
        $Python = $VenvPython
        Write-Host 'Using existing repository .venv.'
    } else {
        $PythonCmd = Get-Command python -ErrorAction SilentlyContinue
        if (-not $PythonCmd) { throw 'Python was not found. Activate the existing DFT-STUDIO environment first.' }
        $Python = $PythonCmd.Source
        $IsVenv = & $Python -c 'import sys; print(int(sys.prefix != sys.base_prefix))'
        if ($LASTEXITCODE -ne 0 -or $IsVenv.Trim() -ne '1') {
            throw 'No repository .venv was found and the active Python is not a virtual environment. Activate the existing DFT-STUDIO .venv; this installer will not create a new one.'
        }
        Write-Host "Using active virtual environment: $Python"
    }

    $PyVersion = & $Python -c 'import sys; print(str(sys.version_info[0]) + chr(46) + str(sys.version_info[1]))'
    if ($LASTEXITCODE -ne 0) { throw 'Could not query Python version.' }
    $VersionParts = $PyVersion.Trim().Split('.') | ForEach-Object { [int]$_ }
    if (($VersionParts[0] -lt 3) -or (($VersionParts[0] -eq 3) -and ($VersionParts[1] -lt 11))) {
        throw "Python 3.11+ is required; found $PyVersion. Use the existing supported environment."
    }

    # Install native prerequisites only when absent.
    if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
        $Winget = Get-Command winget -ErrorAction SilentlyContinue
        if (-not $Winget) { throw 'FFmpeg is missing and winget is unavailable. Install FFmpeg and add ffmpeg.exe to PATH.' }
        & $Winget.Source install --id Gyan.FFmpeg --exact --silent --accept-source-agreements --accept-package-agreements
        if ($LASTEXITCODE -ne 0) { throw 'winget failed to install FFmpeg.' }
        $Links = Join-Path $env:LOCALAPPDATA 'Microsoft\WinGet\Links'
        if (Test-Path $Links) { $env:PATH = $Links + ';' + $env:PATH }
    }

    if (-not (Get-Command latex -ErrorAction SilentlyContinue) -or -not (Get-Command dvisvgm -ErrorAction SilentlyContinue)) {
        $Winget = Get-Command winget -ErrorAction SilentlyContinue
        if (-not $Winget) { throw 'LaTeX/dvisvgm is missing and winget is unavailable. Install MiKTeX with the dvisvgm package.' }
        & $Winget.Source install --id MiKTeX.MiKTeX --exact --silent --accept-source-agreements --accept-package-agreements
        if ($LASTEXITCODE -ne 0) { throw 'winget failed to install MiKTeX.' }
        $MiktexBin = Join-Path $env:LOCALAPPDATA 'Programs\MiKTeX\miktex\bin\x64'
        if (Test-Path $MiktexBin) { $env:PATH = $MiktexBin + ';' + $env:PATH }
        $MiktexSystemBin = Join-Path $env:ProgramFiles 'MiKTeX\miktex\bin\x64'
        if (Test-Path $MiktexSystemBin) { $env:PATH = $MiktexSystemBin + ';' + $env:PATH }
        $Mpm = Get-Command mpm -ErrorAction SilentlyContinue
        if ($Mpm) {
            & $Mpm.Source --install=dvisvgm
            if ($LASTEXITCODE -ne 0) { throw 'MiKTeX package manager could not install dvisvgm.' }
        }
    }

    if ($InstallBlender -and -not (Get-Command blender -ErrorAction SilentlyContinue)) {
        $Winget = Get-Command winget -ErrorAction SilentlyContinue
        if (-not $Winget) { throw 'Blender was requested but winget is unavailable.' }
        & $Winget.Source install --id BlenderFoundation.Blender --exact --silent --accept-source-agreements --accept-package-agreements
        if ($LASTEXITCODE -ne 0) { throw 'winget failed to install Blender.' }
    }

    Require-Command 'ffmpeg' 'video encoding and decoding' | Out-Null
    Require-Command 'ffprobe' 'video metadata validation' | Out-Null
    Require-Command 'latex' 'LaTeX equations' | Out-Null
    Require-Command 'dvisvgm' 'vector LaTeX output for Manim' | Out-Null

    # Use the repository's exact uv.lock when uv is available; otherwise resolve the project extras into the active interpreter.
    $Uv = Get-Command uv -ErrorAction SilentlyContinue
    if ($Uv) {
        & $Uv.Source sync --locked --active --extra dev --extra cinema
        if ($LASTEXITCODE -ne 0) { throw 'uv sync --locked --active --extra dev --extra cinema failed.' }
    } else {
        & $Python -m pip install -e '.[dev,cinema]' --upgrade
        if ($LASTEXITCODE -ne 0) { throw 'pip could not install project extras [dev,cinema].' }
    }

    & $Python -m manim --version
    if ($LASTEXITCODE -ne 0) { throw 'Manim import/CLI verification failed.' }
    & $Python -m manim checkhealth
    if ($LASTEXITCODE -ne 0) { throw 'Manim checkhealth failed.' }

    & $Python -m ruff check .
    if ($LASTEXITCODE -ne 0) { throw 'Ruff lint failed.' }
    & $Python -m ruff format --check .
    if ($LASTEXITCODE -ne 0) { throw 'Ruff format check failed.' }
    & $Python -m pytest
    if ($LASTEXITCODE -ne 0) { throw 'Pytest failed.' }
    & $Python production\manim\validate_cinematic_language_v3.py
    if ($LASTEXITCODE -ne 0) { throw 'V3 mathematical/source validator failed.' }
    if (-not $SkipDirectionProof) {
        & $Python production\manim\render_cinematic_language_v3.py --quality h --fps 60
        if ($LASTEXITCODE -ne 0) { throw 'Native 1080p60 Manim direction-proof render failed.' }
    } else {
        Write-Host 'Skipping the legacy direction-proof render; the full-film V3 renderer will run separately.' -ForegroundColor Yellow
    }

    Write-Host 'INSTALL + VALIDATION: PASS' -ForegroundColor Green
} catch {
    Write-Error $_
    exit 1
} finally {
    Pop-Location
    Stop-Transcript | Out-Null
}