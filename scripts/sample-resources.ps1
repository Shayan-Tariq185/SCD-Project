[CmdletBinding()]
param([ValidateRange(3,60)][int]$Samples=12,[ValidateRange(1,30)][int]$IntervalSeconds=5,
      [Parameter(Mandatory=$true)][string]$WorkloadNotes,
      [ValidateSet('idea-validator','cicd')][string]$Namespace='idea-validator')
$ErrorActionPreference='Stop'
$scdRoot=Split-Path $PSScriptRoot -Parent
Set-Location $scdRoot
$scdSnapshots=@()
for ($scdIndex=0;$scdIndex -lt $Samples;$scdIndex++) {
    $scdRaw=kubectl --context scd get --raw "/apis/metrics.k8s.io/v1beta1/namespaces/$Namespace/pods"
    if ($LASTEXITCODE -ne 0) { throw 'Metrics unavailable; stop and check metrics-server' }
    $scdData=$scdRaw | ConvertFrom-Json
    if (-not $scdData.items) { throw 'Empty metrics cannot establish resource requirements' }
    $scdSnapshots+=@($scdData)
    Write-Output "Sample $($scdIndex+1)/$Samples collected"
    if ($scdIndex -lt $Samples-1) { Start-Sleep -Seconds $IntervalSeconds }
}
$scdReport=@{kind='HUMAN_RUNTIME_RESOURCE_SAMPLES';namespace=$Namespace;workload_notes=$WorkloadNotes;
    timestamp=(Get-Date).ToUniversalTime().ToString('o');interval_seconds=$IntervalSeconds;samples=$scdSnapshots}
$scdPath=Join-Path $scdRoot "docs/evidence/phase-05-resources-$Namespace.json"
[IO.File]::WriteAllText($scdPath,($scdReport | ConvertTo-Json -Depth 30)+"`n",(New-Object Text.UTF8Encoding($false)))
Write-Output "Saved actual samples to $scdPath. No resource values changed."
