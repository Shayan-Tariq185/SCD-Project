[CmdletBinding()]
param([ValidateSet('scd')][string]$Context='scd',[ValidateSet('idea-validator')][string]$Namespace='idea-validator')
$ErrorActionPreference='Stop'
kubectl --context $Context -n $Namespace rollout status statefulset/postgres --timeout=180s
if ($LASTEXITCODE -ne 0) { throw 'Postgres rollout failed' }
foreach ($scdService in @('redis','verdict','profile','ideation','orchestrator','gateway','ui')) {
    kubectl --context $Context -n $Namespace rollout status "deployment/$scdService" --timeout=180s
    if ($LASTEXITCODE -ne 0) { throw "Rollout failed: $scdService" }
}
Write-Output 'Owned deployments ready; live partner integration is a separate gate.'
