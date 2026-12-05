[CmdletBinding()]
param([Parameter(Mandatory=$true)][ValidatePattern('^[0-9a-f]{12,40}$')][string]$Tag,
      [ValidateSet('local')][string]$Registry='local')
$ErrorActionPreference='Stop'
$scdRoot=Split-Path $PSScriptRoot -Parent
Set-Location $scdRoot
$scdDirty=git status --porcelain
if ($LASTEXITCODE -ne 0) { throw 'Cannot inspect source state' }
if ($scdDirty) { throw 'Commit/review source changes before rendering a SHA release' }
$scdCommit=git rev-parse --verify "${Tag}^{commit}"
if ($LASTEXITCODE -ne 0 -or -not $scdCommit.StartsWith($Tag)) { throw 'Tag does not resolve to a real source commit' }
$scdArtifacts=Join-Path $scdRoot artifacts
$scdGenerated=Join-Path $scdArtifacts ("k8s-work/"+$Tag+'-'+[guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $scdGenerated -Force | Out-Null
Copy-Item -LiteralPath (Join-Path $scdRoot 'k8s/base') -Destination (Join-Path $scdGenerated 'base') -Recurse
$scdOverlay=Join-Path $scdGenerated overlay
New-Item -ItemType Directory -Path $scdOverlay | Out-Null
$scdImages=@('ui','gateway','profile','verdict','orchestrator','ideation') | ForEach-Object { @{name="scd/$_";newName="scd/$_";newTag=$Tag} }
@{apiVersion='kustomize.config.k8s.io/v1beta1';kind='Kustomization';namespace='idea-validator';resources=@('../base');images=@($scdImages)} |
    ConvertTo-Json -Depth 8 | Set-Content -Encoding UTF8 -LiteralPath (Join-Path $scdOverlay kustomization.yaml)
$scdRendered=kubectl kustomize $scdOverlay
if ($LASTEXITCODE -ne 0) { throw 'Kustomize render failed' }
$scdText=$scdRendered -join "`n"
if ($scdText -match 'NOT_RENDERED|REPLACE_ME|:latest\b|kind:\s*Secret\b') { throw 'Unsafe placeholder/image/Secret in rendered output' }
# App migration Jobs get unique names on every render; never reuse an immutable Job.
$scdJobName='migrate-app-'+$Tag.Substring(0,12)+'-'+(Get-Date -Format 'yyyyMMddHHmmss')
$scdText=$scdText -replace '(?m)^(\s*)name: migrate-app\s*$', ('$1name: '+$scdJobName)
[IO.File]::WriteAllText((Join-Path $scdArtifacts 'k8s-rendered.yaml'), $scdText+[Environment]::NewLine)
[IO.File]::WriteAllText((Join-Path $scdArtifacts 'migration-job.txt'), $scdJobName)
Write-Output "Rendered local SHA images to artifacts/k8s-rendered.yaml; migration Job $scdJobName"
Write-Output 'No manifests applied; Secret values never rendered.'
