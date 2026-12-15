[CmdletBinding()]
param(
    [Parameter(Mandatory = $false)]
    [string]$SourcePdf = ".\DFT-STUDIO_Guion_Definitivo_v4_4.pdf",
    [string]$ExpectedSha256 = "3c2b9e041f731d75b263da60e393e6f7f85ed6134dc1b0e3093093097c1b490d"
)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $repoRoot

$source = (Resolve-Path $SourcePdf).Path
$destination = Join-Path $repoRoot "docs\source\DFT-STUDIO_Guion_Definitivo_v4_4.pdf"
$destinationDir = Split-Path $destination -Parent
New-Item -ItemType Directory -Force -Path $destinationDir | Out-Null

$item = Get-Item $source
if ($item.Length -ne 320307) { throw "Unexpected PDF size: $($item.Length) bytes; expected 320307." }
$actualHash = (Get-FileHash -Algorithm SHA256 -Path $source).Hash.ToLowerInvariant()
if ($actualHash -ne $ExpectedSha256.ToLowerInvariant()) {
    throw "PDF SHA-256 mismatch. Expected $ExpectedSha256; got $actualHash. No file copied."
}
$header = [System.IO.File]::ReadAllBytes($source)[0..7]
$headerText = [System.Text.Encoding]::ASCII.GetString($header)
if (-not $headerText.StartsWith("%PDF-")) { throw "The supplied file is not a PDF." }

if (Test-Path $destination) {
    $existingHash = (Get-FileHash -Algorithm SHA256 -Path $destination).Hash.ToLowerInvariant()
    if ($existingHash -ne $actualHash) { throw "A different source PDF already exists at $destination. Resolve manually; it will not be overwritten." }
    Write-Host "Identical source PDF already exists in the repository." -ForegroundColor Yellow
} else {
    Copy-Item -LiteralPath $source -Destination $destination
}

$copiedHash = (Get-FileHash -Algorithm SHA256 -Path $destination).Hash.ToLowerInvariant()
if ($copiedHash -ne $ExpectedSha256.ToLowerInvariant()) { throw "Post-copy checksum verification failed." }

$branchName = (git branch --show-current).Trim()
if ($branchName -ne "production/dft-studio-v4-4-render-audit") {
    throw "Wrong branch '$branchName'. Switch to production/dft-studio-v4-4-render-audit first."
}

git add -- "docs/source/DFT-STUDIO_Guion_Definitivo_v4_4.pdf"
if ($LASTEXITCODE -ne 0) { throw "git add failed." }
$staged = git diff --cached --name-only
if ($staged -notcontains "docs/source/DFT-STUDIO_Guion_Definitivo_v4_4.pdf") {
    Write-Host "PDF is already committed; no new commit is necessary." -ForegroundColor Green
    exit 0
}

git commit --only -m "docs(source): add authoritative DFT-STUDIO V4.4 master script" -- "docs/source/DFT-STUDIO_Guion_Definitivo_v4_4.pdf"
if ($LASTEXITCODE -ne 0) { throw "git commit failed." }
git push origin production/dft-studio-v4-4-render-audit
if ($LASTEXITCODE -ne 0) { throw "git push failed. The local commit remains; retry the push after resolving the Git error." }

Write-Host "SOURCE PDF ADDED AND PUSHED" -ForegroundColor Green
Write-Host "Path: docs/source/DFT-STUDIO_Guion_Definitivo_v4_4.pdf"
Write-Host "Bytes: $($item.Length)"
Write-Host "SHA-256: $actualHash"
