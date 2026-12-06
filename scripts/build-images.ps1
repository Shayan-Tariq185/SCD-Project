[CmdletBinding()]
param([Parameter(Mandatory=$true)][ValidatePattern('^[0-9a-f]{12,40}$')][string]$Tag)
$ErrorActionPreference='Stop'
$scdRoot=Split-Path $PSScriptRoot -Parent
Set-Location $scdRoot
if (-not (Test-Path -LiteralPath requirements-runtime.lock)) { throw 'Generate the installed Python lock first' }
if (-not (Test-Path -LiteralPath services/ui/package-lock.json)) { throw 'Generate the UI lock first' }
$scdDirty=git status --porcelain
if ($LASTEXITCODE -ne 0) { throw 'Cannot inspect source state' }
if ($scdDirty) { throw 'Commit/review current source changes before building a SHA-tagged image' }
$scdHead=git rev-parse HEAD
if ($LASTEXITCODE -ne 0) { throw 'Cannot read source SHA' }
if (-not $scdHead.StartsWith($Tag)) { throw 'Tag must identify the current committed source' }
$scdInventory=Get-Content -Raw -LiteralPath config/images.json | ConvertFrom-Json
foreach ($scdImage in $scdInventory.owned) {
    $scdName=$scdImage.name
    docker build -f $scdImage.dockerfile -t "scd/${scdName}:$Tag" .
    if ($LASTEXITCODE -ne 0) { throw "Image build failed: $scdName" }
}
Write-Output 'Six owned images built. Partner images are not implemented or built by this script.'
