[CmdletBinding()]
param([Parameter(Mandatory=$true)][ValidatePattern('^[0-9a-f]{12,40}$')][string]$Tag)
$ErrorActionPreference='Stop'
$scdRoot=Split-Path $PSScriptRoot -Parent
$scdInventory=Get-Content -Raw -LiteralPath (Join-Path $scdRoot config/images.json) | ConvertFrom-Json
foreach ($scdItem in ($scdInventory.owned | Where-Object thin)) {
    $scdService=$scdItem.name
    minikube -p scd image load "scd/${scdService}:$Tag"
    if ($LASTEXITCODE -ne 0) { throw "Image load failed: $scdService" }
}
# Infrastructure images must also be present because the runtime namespace denies external egress.
foreach ($scdImage in $scdInventory.infrastructure) {
    minikube -p scd image load $scdImage
    if ($LASTEXITCODE -ne 0) { throw "Infrastructure image load failed: $scdImage" }
}
