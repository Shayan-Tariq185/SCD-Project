[CmdletBinding()]
param([Parameter(Mandatory=$true)][ValidatePattern('^[a-f0-9]{12,40}$')][string]$Tag)
$ErrorActionPreference='Stop'
$scdRoot=Split-Path $PSScriptRoot -Parent
Set-Location $scdRoot
$scdArtifacts=Join-Path $scdRoot artifacts
$scdWork=Join-Path $scdArtifacts ('jenkins-work/'+[Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $scdWork -Force | Out-Null
Copy-Item -LiteralPath infra/jenkins/k8s -Destination (Join-Path $scdWork base) -Recurse
$scdOverlay=Join-Path $scdWork overlay
New-Item -ItemType Directory -Path $scdOverlay | Out-Null
@{apiVersion='kustomize.config.k8s.io/v1beta1';kind='Kustomization';resources=@('../base');
    images=@(@{name='scd/jenkins-controller';newTag=$Tag},@{name='scd/jenkins-agent';newTag=$Tag})} |
    ConvertTo-Json -Depth 8 | Set-Content -Encoding UTF8 -LiteralPath (Join-Path $scdOverlay kustomization.yaml)
$scdRendered=kubectl kustomize $scdOverlay
if ($LASTEXITCODE -ne 0) { throw 'Jenkins render failed' }
$scdText=$scdRendered -join "`n"
if ($scdText -match 'NOT_RENDERED|:latest\b|kind:\s*Secret\b') { throw 'Unsafe unresolved image or Secret in output' }
[IO.File]::WriteAllText((Join-Path $scdArtifacts 'jenkins-rendered.yaml'),$scdText+"`n",(New-Object Text.UTF8Encoding($false)))
Write-Output 'Rendered artifacts/jenkins-rendered.yaml. Agent starts at zero replicas until its private credential exists.'
