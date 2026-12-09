[CmdletBinding()]
param(
    [switch]$InstallBlender,
    [switch]$SkipDirectionProof
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
. (Join-Path $RepoRoot 'scripts\cinema\Invoke-RenderPythonProbe.ps1')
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
        $Miktex = Get-Command miktex -ErrorAction SilentlyContinue
        if (-not $Miktex) {
            throw 'MiKTeX CLI (miktex.exe) was not found. Add the MiKTeX\miktex\bin\x64 directory to PATH and rerun.'
        }
        Write-Host 'Updating MiKTeX package database...' -ForegroundColor Cyan
        & $Miktex.Source packages update-package-database
        if ($LASTEXITCODE -ne 0) { throw 'MiKTeX could not update its package database.' }
        $DvisvgmPackage = 'miktex-dvisvgm-bin-x64-2.9'
        Write-Host "Checking MiKTeX package '$DvisvgmPackage'..." -ForegroundColor Cyan
        & $Miktex.Source packages info $DvisvgmPackage
        if ($LASTEXITCODE -ne 0) {
            throw "MiKTeX does not expose the expected package ID '$DvisvgmPackage'. Inspect 'miktex packages list' and the selected repository."
        }
        Write-Host "Installing MiKTeX package '$DvisvgmPackage'..." -ForegroundColor Cyan
        & $Miktex.Source packages install $DvisvgmPackage
        if ($LASTEXITCODE -ne 0) {
            throw "MiKTeX package installation failed for '$DvisvgmPackage'."
        }
        $MiktexBin = Join-Path $env:LOCALAPPDATA 'Programs\MiKTeX\miktex\bin\x64'
        if (Test-Path $MiktexBin) { $env:PATH = $MiktexBin + ';' + $env:PATH }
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

    # Reconcile uv.lock against pyproject.toml before a locked sync.
    # The V3 dev extra includes Matplotlib and Pillow; the previous lock did not.
    $Uv = Get-Command uv -ErrorAction SilentlyContinue
    if ($Uv) {
        Write-Host 'Checking uv.lock against pyproject.toml...' -ForegroundColor Cyan
        & $Uv.Source lock --check
        if ($LASTEXITCODE -ne 0) {
            Write-Warning 'uv.lock is stale. Regenerating it while preserving existing locked versions where possible.'
            & $Uv.Source lock
            if ($LASTEXITCODE -ne 0) { throw 'uv lock could not reconcile uv.lock with pyproject.toml.' }
            & $Uv.Source lock --check
            if ($LASTEXITCODE -ne 0) { throw 'uv.lock still does not match pyproject.toml after regeneration.' }
            Write-Warning 'uv.lock has been updated locally. Review and commit this lockfile change after the render environment passes.'
        }
        Write-Host 'Synchronizing existing .venv from the reconciled lockfile...' -ForegroundColor Cyan
        & $Uv.Source sync --locked --active --inexact --extra dev --extra cinema --extra scientific
        if ($LASTEXITCODE -ne 0) { throw 'uv sync --locked --active --inexact --extra dev --extra cinema failed.' }
        $LockChanges = & git status --short -- uv.lock
        if ($LockChanges) {
            Write-Host 'uv.lock was updated locally:' -ForegroundColor Yellow
            Write-Host $LockChanges
        }
    } else {
        & $Python -m pip install -e '.[dev,cinema,scientific]' --upgrade
        if ($LASTEXITCODE -ne 0) { throw 'pip could not install project extras [dev,cinema].' }
    }

    # Install/refresh the pinned CUDA-enabled PyTorch runtime in the existing .venv.
    # The requirements file selects the official cu128 wheel index; no new venv is created.
    $GpuRequirements = Join-Path $RepoRoot 'requirements\gpu-cu128.txt'
    if (-not (Test-Path $GpuRequirements)) {
        throw "CUDA runtime requirements are missing: $GpuRequirements"
    }
    Write-Host 'Installing the pinned CUDA 12.8 PyTorch runtime...' -ForegroundColor Cyan
    & $Python -m pip install -r $GpuRequirements
    if ($LASTEXITCODE -ne 0) {
        throw 'PyTorch CUDA runtime installation failed; inspect the pip output.'
    }

    $ProbeScript = Join-Path $RepoRoot 'scripts\cinema\probe_render_environment.py'
    $ProbeLog = Join-Path $LogDir 'render_environment_probe.log'
    $ProbeExitCode = Invoke-RenderPythonProbe -PythonPath $Python -ProbeScript $ProbeScript -LogPath $ProbeLog
    if ($ProbeExitCode -ne 0) {
        throw "Python rendering dependencies remain unavailable. Inspect '$ProbeLog' for the exact failing import."
    }
    & $Python -m manim --version
    if ($LASTEXITCODE -ne 0) { throw 'Manim import/CLI verification failed.' }

    # This installer validates the V3 render pipeline, not every legacy example
    # and unrelated production branch in the monorepo. Keep this scope aligned
    # with the CI lint gate and the tests executed by run_full_film_v3.ps1.
    $RuffTargets = @(
        'src/dft_studio/mathematics/complex_visualization.py',
        'src/dft_studio/mathematics/complex_projection.py',
        'src/dft_studio/mathematics/symbolic_complex.py',
        'src/dft_studio/mathematics/temporal_functions.py',
        'tests/unit/test_complex_visualization.py',
        'tests/unit/test_complex_projection.py',
        'tests/unit/test_symbolic_complex.py',
        'scripts/cinema/probe_render_environment.py',
        'production/manim/validate_full_film_v3.py',
        'src/dft_studio/mathematics/regular_homotopy.py',
        'tests/unit/test_regular_homotopy.py',
        'src/dft_studio/mathematics/thurston_eversion.py',
        'tests/unit/test_thurston_eversion.py',
        'src/dft_studio/accelerators/__init__.py',
        'src/dft_studio/accelerators/gpu.py',
        'src/dft_studio/signals/fourier/dft.py',
        'src/dft_studio/signals/fourier/spectral.py',
        'src/dft_studio/signals/z_transform/finite.py',
        'src/dft_studio/signals/z_transform/lti.py',
        'src/dft_studio/mathematics/bessel.py',
        'src/dft_studio/mathematics/complex_domain.py',
        'src/dft_studio/mathematics/dirichlet.py',
        'src/dft_studio/mathematics/fourier.py',
        'src/dft_studio/mathematics/fourier_contour.py',
        'src/dft_studio/mathematics/gibbs.py',
        'src/dft_studio/mathematics/gibbs_norms.py',
        'src/dft_studio/mathematics/parseval.py',
        'src/dft_studio/mathematics/phasors.py',
        'src/dft_studio/mathematics/z_transform.py',
        'src/dft_studio/visualization/fourier_curves.py',
        'src/dft_studio/visualization/fourier_drawing.py',
        'src/dft_studio/visualization/fourier_movie.py',
        'tests/unit/test_gpu_backend.py',
        'src/dft_studio/cinema/camera.py',
        'src/dft_studio/cinema/complex_color.py',
        'src/dft_studio/cinema/field_geometry.py',
        'src/dft_studio/cinema/transitions.py',
        'src/dft_studio/experiments/spectral_leakage.py',
        'tests/unit/test_gpu_cinema_models.py',
        'scripts/cinema/verify_cuda_acceleration.py'
    )
    Write-Host 'Checking the V3 scientific modules with Ruff...' -ForegroundColor Cyan
    & $Python -m ruff check @RuffTargets
    if ($LASTEXITCODE -ne 0) { throw 'V3 scientific-module Ruff lint failed.' }
    & $Python -m ruff format --check @RuffTargets
    if ($LASTEXITCODE -ne 0) { throw 'V3 scientific-module Ruff format check failed.' }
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