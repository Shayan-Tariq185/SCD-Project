[CmdletBinding()]
param([string]$BaseUrl='http://localhost:8080',
      [ValidateSet('compose','k8s')][string]$Target='compose', [switch]$PauseForRestart)
$ErrorActionPreference='Stop'
$scdRoot=Split-Path $PSScriptRoot -Parent
Set-Location $scdRoot
$scdUri=[Uri]$BaseUrl
if (-not $scdUri.IsLoopback -or $scdUri.Scheme -notin @('http','https')) { throw 'Use a loopback URL' }
$scdA=New-Object Microsoft.PowerShell.Commands.WebRequestSession
$scdB=New-Object Microsoft.PowerShell.Commands.WebRequestSession
function Send-Workflow($Session,[string]$Csrf,[string]$Method,[string]$Path,$Body,[int]$Expected=200,[string]$Key='') {
    if (-not $Key) { $Key=[Guid]::NewGuid().ToString('N') }
    $scdParams=@{Uri=($BaseUrl.TrimEnd('/')+'/api'+$Path);Method=$Method;WebSession=$Session;
        UseBasicParsing=$true;TimeoutSec=20;MaximumRedirection=0;ContentType='application/json';
        Headers=@{'X-SCD-Client'='web';'X-CSRF-Token'=$Csrf;'Idempotency-Key'=$Key;'Origin'=$BaseUrl.TrimEnd('/')}}
    if ($null -ne $Body) { $scdParams.Body=$Body | ConvertTo-Json -Depth 15 -Compress }
    try { $scdResponse=Invoke-WebRequest @scdParams; $scdStatus=[int]$scdResponse.StatusCode }
    catch {
        $scdStatus=0
        if ($_.Exception.Response) { $scdStatus=[int]$_.Exception.Response.StatusCode }
        if ($scdStatus -eq $Expected) { return $null }
        throw "Workflow check failed: $Method $Path expected $Expected, got $scdStatus. Stop here."
    }
    if ($scdStatus -ne $Expected) { throw "Unexpected status for $Path" }
    return ($scdResponse.Content | ConvertFrom-Json)
}
function Wait-Workflow([string]$Id,[string[]]$States) {
    for ($scdAttempt=0; $scdAttempt -lt 60; $scdAttempt++) {
        $scdResult=Send-Workflow $scdA $scdCsrfA GET ('/workflows/'+$Id) $null
        if ($scdResult.state -in $States) { return $scdResult }
        if ($scdResult.state -in @('FAILED','CANCELLED')) { throw "Run ended as $($scdResult.state)" }
        Start-Sleep -Seconds 1
    }
    throw 'Workflow did not reach the expected state within 60 polls'
}
$scdSuffix=[Guid]::NewGuid().ToString('N').Substring(0,12)
$scdPassword=[Guid]::NewGuid().ToString('N')+[Guid]::NewGuid().ToString('N')
$scdCredentialsA=@{username=('wf-a-'+$scdSuffix);password=$scdPassword}
$scdCredentialsB=@{username=('wf-b-'+$scdSuffix);password=$scdPassword}
try {
    Send-Workflow $scdA '' GET '/workflows' $null 401 | Out-Null
    Send-Workflow $scdA '' POST '/auth/register' $scdCredentialsA 201 | Out-Null
    Send-Workflow $scdB '' POST '/auth/register' $scdCredentialsB 201 | Out-Null
    $scdLoginA=Send-Workflow $scdA '' POST '/auth/login' $scdCredentialsA
    $scdLoginB=Send-Workflow $scdB '' POST '/auth/login' $scdCredentialsB
    $scdCsrfA=$scdLoginA.csrf_token; $scdCsrfB=$scdLoginB.csrf_token
    Send-Workflow $scdA $scdCsrfA PUT '/me/profile' @{expected_version=0;skills=@('python');interests=@('education');
        hours_per_week=10;weeks_available=4;team_size=2;compute='laptop';goal='portfolio'} | Out-Null
    $scdStart=@{profile_version=1;title='Workflow replay planner';description='Manual deadlines and completion tracking';
        caps=@{requests=0;tokens=20000;pages=20;steps=60;cost_usd=0}}
    $scdStartKey=[Guid]::NewGuid().ToString('N')
    $scdRun=Send-Workflow $scdA $scdCsrfA POST '/workflows' $scdStart 201 $scdStartKey
    $scdAgain=Send-Workflow $scdA $scdCsrfA POST '/workflows' $scdStart 201 $scdStartKey
    if ($scdRun.id -ne $scdAgain.id) { throw 'Duplicate start created another run' }
    $scdRun=Wait-Workflow $scdRun.id @('CLARIFYING')
    if ($scdRun.mode -ne 'replay' -or $scdRun.spent.requests -ne 0) { throw 'Expected labelled replay with no dispatch yet' }
    $scdRestart='NOT_RUN'
    if ($PauseForRestart) {
        Read-Host 'In another terminal restart ONLY orchestrator and wait for readiness. Then press Enter here' | Out-Null
        $scdRun=Wait-Workflow $scdRun.id @('CLARIFYING')
        $scdRestart='PASS'
    }
    Send-Workflow $scdB $scdCsrfB GET ('/workflows/'+$scdRun.id) $null 404 | Out-Null
    Send-Workflow $scdA 'invalid' POST ('/workflows/'+$scdRun.id+'/answer') @{
        expected_version=$scdRun.version;question_id='customer';answer='Students'} 403 | Out-Null
    Send-Workflow $scdA $scdCsrfA POST ('/workflows/'+$scdRun.id+'/answer') @{
        expected_version=$scdRun.version;question_id='customer';answer='University students'} | Out-Null
    for ($scdApproval=0; $scdApproval -lt 5; $scdApproval++) {
        $scdRun=Wait-Workflow $scdRun.id @('WAITING_APPROVAL','COMPLETED')
        if ($scdRun.state -eq 'COMPLETED') { break }
        $scdDecision=@{expected_version=$scdRun.version;approval_id=$scdRun.approval.id;decision='approved'}
        Send-Workflow $scdB $scdCsrfB POST ('/workflows/'+$scdRun.id+'/approval') $scdDecision 404 | Out-Null
        $scdDecisionKey=[Guid]::NewGuid().ToString('N')
        Send-Workflow $scdA $scdCsrfA POST ('/workflows/'+$scdRun.id+'/approval') $scdDecision 200 $scdDecisionKey | Out-Null
        Send-Workflow $scdA $scdCsrfA POST ('/workflows/'+$scdRun.id+'/approval') $scdDecision 200 $scdDecisionKey | Out-Null
    }
    $scdRun=Wait-Workflow $scdRun.id @('COMPLETED')
    if ($scdRun.spent.requests -ne 6 -or $scdRun.artifacts.results[0].decision.score -ne 70.5) { throw 'Unexpected replay usage/decision' }
    $scdStart.customer='Students'
    $scdDeclined=Send-Workflow $scdA $scdCsrfA POST '/workflows' $scdStart 201
    $scdDeclined=Wait-Workflow $scdDeclined.id @('WAITING_APPROVAL')
    $scdDeclined=Send-Workflow $scdA $scdCsrfA POST ('/workflows/'+$scdDeclined.id+'/approval') @{
        expected_version=$scdDeclined.version;approval_id=$scdDeclined.approval.id;decision='declined'}
    if ($scdDeclined.state -ne 'CANCELLED' -or $scdDeclined.spent.requests -ne 0) { throw 'Decline dispatched work' }
    $scdRevision=Send-Workflow $scdA $scdCsrfA POST ('/workflows/'+$scdRun.id+'/whatif') @{
        expected_version=$scdRun.version;source_run_id=$scdRun.id;text='Only manual deadlines; no notifications or calendar integration'} 201
    $scdRevision=Wait-Workflow $scdRevision.id @('COMPLETED')
    if ($scdRevision.idea.version -ne 2 -or $scdRevision.spent.requests -ne 6) { throw 'Revision was not rescored as version 2' }
    $scdSummary=@{phase=4;status='PASS';target=$Target;mode='replay';model_calls=0;
        kind='SYNTHETIC_WORKFLOW_HTTP_NOT_LIVE_ACCEPTANCE';run_id=$scdRun.id;revision_run_id=$scdRevision.id;
        auth_ownership_csrf='PASS';idempotency='PASS';approval_resume='PASS';approval_decline='PASS';
        pending_state_after_restart=$scdRestart;whatif_rescored_version=2;baseline_score=70.5;
        timestamp=(Get-Date).ToUniversalTime().ToString('o')}
    [IO.File]::WriteAllText((Join-Path $scdRoot ('docs/evidence/phase-04-workflow-'+$Target+'.json')),
        ($scdSummary | ConvertTo-Json -Depth 8)+"`n",(New-Object Text.UTF8Encoding($false)))
    $scdSummary | ConvertTo-Json
} finally {
    $scdPassword=$null; $scdCredentialsA=$null; $scdCredentialsB=$null
    $scdLoginA=$null; $scdLoginB=$null; $scdCsrfA=$null; $scdCsrfB=$null; $scdA=$null; $scdB=$null
}
