[CmdletBinding()]
param([ValidateSet('scd')][string]$Context='scd', [ValidateSet('idea-validator')][string]$Namespace='idea-validator')
$ErrorActionPreference='Stop'
$scdExisting=kubectl --context $Context -n $Namespace get secret app-secrets --ignore-not-found -o name
if ($LASTEXITCODE -ne 0) { throw 'Cannot inspect namespace secrets' }
if ($scdExisting) { throw 'app-secrets already exists; inspect privately rather than overwrite passwords' }
$scdAdmin=Read-Host 'New local Postgres administrator password (hidden)' -AsSecureString
$scdApp=Read-Host 'New separate local application DB password (hidden)' -AsSecureString
$scdAdminPtr=[Runtime.InteropServices.Marshal]::SecureStringToBSTR($scdAdmin)
$scdAppPtr=[Runtime.InteropServices.Marshal]::SecureStringToBSTR($scdApp)
try {
    $scdAdminPlain=[Runtime.InteropServices.Marshal]::PtrToStringBSTR($scdAdminPtr)
    $scdAppPlain=[Runtime.InteropServices.Marshal]::PtrToStringBSTR($scdAppPtr)
    if ($scdAdminPlain.Length -lt 12 -or $scdAppPlain.Length -lt 12 -or $scdAdminPlain -eq $scdAppPlain) { throw 'Use different passwords, at least12 characters each' }
    $scdSecret=@{apiVersion='v1';kind='Secret';metadata=@{name='app-secrets';namespace=$Namespace};type='Opaque';data=@{
        POSTGRES_PASSWORD=[Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($scdAdminPlain));
        APP_DB_PASSWORD=[Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($scdAppPlain))}}
    $scdSecret | ConvertTo-Json -Depth 6 -Compress | kubectl --context $Context apply -f -
    if ($LASTEXITCODE -ne 0) { throw 'Secret creation failed' }
}
finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($scdAdminPtr)
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($scdAppPtr)
    $scdAdmin.Dispose(); $scdApp.Dispose()
    Remove-Variable scdAdminPlain,scdAppPlain,scdSecret -ErrorAction SilentlyContinue
}
