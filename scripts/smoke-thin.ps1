[CmdletBinding()]
param([string]$BaseUrl='http://localhost:8080')
$ErrorActionPreference='Stop'
$scdRequest=@{schema_version='0.1.0-draft';idea='A small coursework deadline planner';profile=@{
    schema_version='0.1.0-draft';user_id='phase1-demo';skills=@('python','react');hours_per_week=10;
    hours_semantics='per_member_per_week';weeks_available=4;team_size=2;compute='laptop';
    goal='portfolio';interests=@('education');version=1}}
$scdBody=$scdRequest | ConvertTo-Json -Depth 5
$scdResult=Invoke-RestMethod -Method Post -Uri ($BaseUrl.TrimEnd('/')+'/api/dev/roundtrip') -ContentType application/json -Body $scdBody -TimeoutSec 20
if ($scdResult.fixture -ne $true -or $scdResult.verdict -ne 'INSUFFICIENT_EVIDENCE' -or $scdResult.available_hours -ne 80) { throw 'Thin fixture response differs from contract' }
$scdResult | ConvertTo-Json -Depth 4
Write-Output 'Thin persistence/transport smoke passed. This is not authenticated production acceptance.'
