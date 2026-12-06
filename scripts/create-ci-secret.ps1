[CmdletBinding()]
param([Parameter(Mandatory=$true)][ValidateSet('Agent','RegistryPull')][string]$Kind)
$ErrorActionPreference='Stop'
$scdNamespace='cicd'; $scdName='jenkins-agent-secret'
if ($Kind -eq 'RegistryPull') { $scdNamespace='idea-validator'; $scdName='registry-auth' }
$scdExisting=kubectl --context scd -n $scdNamespace get secret $scdName --ignore-not-found -o name
if ($LASTEXITCODE -ne 0) { throw 'Cannot check existing Secret' }
if ($scdExisting) { throw 'Secret already exists; leave it unchanged and verify its intended use' }
$scdSecure=Read-Host 'Paste the private Jenkins agent secret or GHCR read token (hidden)' -AsSecureString
$scdPointer=[Runtime.InteropServices.Marshal]::SecureStringToBSTR($scdSecure)
try {
    $scdPlain=[Runtime.InteropServices.Marshal]::PtrToStringBSTR($scdPointer)
    if ($scdPlain.Length -lt 16 -or $scdPlain -match '[\r\n]') { throw 'Secret is empty/too short or contains a newline' }
    $scdObject=@{apiVersion='v1';kind='Secret';metadata=@{name=$scdName;namespace=$scdNamespace};type='Opaque';stringData=@{secret=$scdPlain}}
    if ($Kind -eq 'RegistryPull') {
        $scdUser=Read-Host 'GitHub username (not the token)'
        if ($scdUser -notmatch '^[a-zA-Z0-9-]{1,39}$') { throw 'Invalid GitHub username' }
        $scdAuth=[Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($scdUser+':'+$scdPlain))
        $scdConfig=@{auths=@{'ghcr.io'=@{username=$scdUser;password=$scdPlain;auth=$scdAuth}}} | ConvertTo-Json -Depth 8 -Compress
        $scdObject.type='kubernetes.io/dockerconfigjson';$scdObject.stringData=@{'.dockerconfigjson'=$scdConfig}
    }
    $scdObject | ConvertTo-Json -Depth 12 -Compress | kubectl --context scd create -f -
    if ($LASTEXITCODE -ne 0) { throw 'Secret creation failed; existing credentials were not overwritten' }
} finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($scdPointer)
    $scdPlain=$null;$scdSecure=$null;$scdObject=$null;$scdConfig=$null;$scdAuth=$null
}
