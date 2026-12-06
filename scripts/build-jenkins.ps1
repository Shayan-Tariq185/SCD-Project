[CmdletBinding()]
param([Parameter(Mandatory=$true)][ValidatePattern('^[a-f0-9]{12,40}$')][string]$Tag)
$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$scdDirty=git status --porcelain
if ($LASTEXITCODE -ne 0 -or $scdDirty) { throw 'Review and commit source before building Jenkins images' }
$scdHead=git rev-parse HEAD
if ($LASTEXITCODE -ne 0 -or -not $scdHead.StartsWith($Tag)) { throw 'Use the current source commit tag' }
foreach ($scdKind in @('controller','agent')) {
    docker build -f "infra/jenkins/$scdKind.Dockerfile" -t "scd/jenkins-${scdKind}:$Tag" .
    if ($LASTEXITCODE -ne 0) { throw "Jenkins $scdKind image build failed" }
}
Write-Output 'Jenkins images built; no controller or build has been started.'
