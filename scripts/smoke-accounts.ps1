[CmdletBinding()]
param([string]$BaseUrl='http://localhost:8080', [switch]$PauseForRestart)
$ErrorActionPreference='Stop'
$scdRoot=Split-Path $PSScriptRoot -Parent
Set-Location $scdRoot
$scdUri=[Uri]$BaseUrl
if ($scdUri.Scheme -notin @('http','https') -or -not $scdUri.IsLoopback) { throw 'Use a loopback application URL for this local check' }
$scdA=New-Object Microsoft.PowerShell.Commands.WebRequestSession
$scdB=New-Object Microsoft.PowerShell.Commands.WebRequestSession
$scdCsrfA=''
$scdCsrfB=''
function Send-Scd($Session, [string]$Csrf, [string]$Method, [string]$Path, $Payload, [int]$Expected=200) {
    $scdParams=@{Uri=($BaseUrl.TrimEnd('/')+'/api'+$Path);Method=$Method;WebSession=$Session;
        UseBasicParsing=$true;TimeoutSec=20;MaximumRedirection=0;
        Headers=@{'X-SCD-Client'='web';'X-CSRF-Token'=$Csrf;'Origin'=$BaseUrl.TrimEnd('/')};
        ContentType='application/json'}
    if ($null -ne $Payload) { $scdParams.Body=($Payload | ConvertTo-Json -Depth 10 -Compress) }
    try { $scdResponse=Invoke-WebRequest @scdParams; $scdStatus=[int]$scdResponse.StatusCode }
    catch {
        $scdStatus=0
        if ($_.Exception.Response) { $scdStatus=[int]$_.Exception.Response.StatusCode }
        if ($scdStatus -eq $Expected) { return $null }
        throw "Account check failed: $Method $Path expected $Expected, got $scdStatus. Stop here."
    }
    if ($scdStatus -ne $Expected) { throw "Unexpected status for $Method $Path" }
    if ($scdResponse.Content) { return ($scdResponse.Content | ConvertFrom-Json) }
}
$scdSuffix=[Guid]::NewGuid().ToString('N').Substring(0,12)
$scdPassword=[Guid]::NewGuid().ToString('N')+[Guid]::NewGuid().ToString('N')
$scdCredentialsA=@{username=('check-a-'+$scdSuffix);password=$scdPassword}
$scdCredentialsB=@{username=('check-b-'+$scdSuffix);password=$scdPassword}
try {
    Send-Scd $scdA '' GET '/me/profile' $null 401 | Out-Null
    Send-Scd $scdA '' POST '/auth/register' $scdCredentialsA 201 | Out-Null
    Send-Scd $scdB '' POST '/auth/register' $scdCredentialsB 201 | Out-Null
    $scdLoginA=Send-Scd $scdA '' POST '/auth/login' $scdCredentialsA
    $scdLoginB=Send-Scd $scdB '' POST '/auth/login' $scdCredentialsB
    $scdCsrfA=$scdLoginA.csrf_token; $scdCsrfB=$scdLoginB.csrf_token
    $scdEdit=@{expected_version=0;skills=@('python');hours_per_week=10;weeks_available=4;
        team_size=2;compute='laptop';goal='portfolio';interests=@('education')}
    $scdFirst=Send-Scd $scdA $scdCsrfA PUT '/me/profile' $scdEdit
    if ($scdFirst.profile.version -ne 1) { throw 'Initial profile version is wrong' }
    Send-Scd $scdA 'wrong-csrf' PUT '/me/profile' $scdEdit 403 | Out-Null
    Send-Scd $scdA $scdCsrfA PUT '/me/profile' $scdEdit 409 | Out-Null
    $scdEdit.expected_version=1; $scdEdit.hours_per_week=12
    $scdSecond=Send-Scd $scdA $scdCsrfA PUT '/me/profile' $scdEdit
    if ($scdSecond.profile.version -ne 2) { throw 'Profile version did not increment' }
    $scdOther=Send-Scd $scdB $scdCsrfB GET '/me/profile' $null
    if ($null -ne $scdOther.profile) { throw 'Another account can see the profile' }
    $scdIdea=Send-Scd $scdA $scdCsrfA POST '/ideas' @{title='Local persistence check';description='A small coursework planning draft'} 201
    Send-Scd $scdB $scdCsrfB GET ('/ideas/'+$scdIdea.id) $null 404 | Out-Null
    Send-Scd $scdB $scdCsrfB PUT ('/ideas/'+$scdIdea.id) @{expected_version=1;title='Attempted edit';description='This must not be accepted'} 404 | Out-Null
    $scdRun=Send-Scd $scdA $scdCsrfA POST '/runs' @{idea_id=$scdIdea.id;mode='validate'} 201
    if ($scdRun.execution_available -ne $false) { throw 'Unexpected execution claim' }
    Send-Scd $scdB $scdCsrfB GET ('/runs/'+$scdRun.id) $null 404 | Out-Null
    Send-Scd $scdA $scdCsrfA POST ('/runs/'+$scdRun.id+'/conversation') @{expected_version=1;message='Keep the scope small'} | Out-Null
    $scdPersistence='NOT_RUN'
    if ($PauseForRestart) {
        Read-Host 'Use another terminal to restart ONLY profile and wait until healthy. Then press Enter here (do not save any profile in between)' | Out-Null
        $scdPersistence='PASS'
    }
    $scdAfter=Send-Scd $scdA $scdCsrfA GET '/me/profile' $null
    if ($scdAfter.profile.version -ne 2 -or $scdAfter.profile.hours_per_week -ne 12) { throw 'Saved profile changed unexpectedly' }
    $scdConversation=Send-Scd $scdA $scdCsrfA GET ('/runs/'+$scdRun.id+'/conversation') $null
    if ($scdConversation.version -ne 2 -or $scdConversation.messages[0].text -ne 'Keep the scope small') { throw 'Pending conversation was lost' }
    Send-Scd $scdA $scdCsrfA POST '/auth/logout' @{} | Out-Null
    Send-Scd $scdA '' GET '/me/profile' $null 401 | Out-Null
    $scdSummary=@{phase=2;status='PASS';timestamp=(Get-Date).ToUniversalTime().ToString('o');
        base_url=$BaseUrl;auth_and_ownership='PASS';csrf='PASS';profile_version=2;
        profile_and_conversation_after_restart=$scdPersistence;logout='PASS';
        actual_approval_producer='NOT_AVAILABLE_PHASE4';model_calls=0;
        note='Human-run local HTTP integration. No passwords, cookies or CSRF tokens saved.'}
    [IO.File]::WriteAllText((Join-Path $scdRoot 'docs/evidence/phase-02-http.json'),($scdSummary | ConvertTo-Json -Depth 5)+"`n",(New-Object Text.UTF8Encoding($false)))
    $scdSummary | ConvertTo-Json
} finally {
    $scdPassword=$null; $scdCredentialsA=$null; $scdCredentialsB=$null
    $scdLoginA=$null; $scdLoginB=$null; $scdCsrfA=$null; $scdCsrfB=$null
    $scdA=$null; $scdB=$null
}
