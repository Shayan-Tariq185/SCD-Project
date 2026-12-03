[CmdletBinding()]
param([ValidateSet('scd')][string]$Context='scd',[ValidateSet('idea-validator')][string]$Namespace='idea-validator')
$ErrorActionPreference='Stop'
kubectl --context $Context -n $Namespace rollout status statefulset/postgres --timeout=180s
if ($LASTEXITCODE -ne 0) { throw 'Postgres rollout failed' }
foreach ($scdService in @('redis','verdict','profile','gateway','ui')) {
    kubectl --context $Context -n $Namespace rollout status "deployment/$scdService" --timeout=180s
    if ($LASTEXITCODE -ne 0) { throw "Rollout failed: $scdService" }
}
Write-Output 'Thin deployments ready; not the full module inventory.'
