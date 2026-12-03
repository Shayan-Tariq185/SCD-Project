# Human-only Phase 0 provisioning probe; runtime inference must later go via M5.
[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$scdModel = Read-Host 'Verified free-tier HOSTED_MODEL_ID (billing must be disabled)'
if ($scdModel -notmatch '^[a-zA-Z0-9._-]+$') { throw 'Invalid model identifier' }
$scdConfirmation = Read-Host 'Have you verified free quota for this model and billing disabled? Type FREE'
if ($scdConfirmation -cne 'FREE') { throw 'Free-tier verification required' }
$scdSecret = Read-Host 'API key (hidden; never paste into chat)' -AsSecureString
$scdPtr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($scdSecret)
$scdHeaders = @{}
$scdClock = [Diagnostics.Stopwatch]::StartNew()
try {
    $scdHeaders['x-goog-api-key'] = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($scdPtr)
    $scdBody = @{
        contents = @(@{ parts = @(@{ text = 'Reply with OK.' }) })
        generationConfig = @{ maxOutputTokens = 32; temperature = 0 }
    } | ConvertTo-Json -Depth 6 -Compress
    $scdReply = Invoke-RestMethod -Method Post -Uri "https://generativelanguage.googleapis.com/v1beta/models/${scdModel}:generateContent" -Headers $scdHeaders -ContentType 'application/json' -Body $scdBody -TimeoutSec 30
    $scdClock.Stop()
    if (-not $scdReply.candidates -or -not $scdReply.candidates[0].content.parts) {
        throw 'No completion received'
    }
    [ordered]@{
        model = $scdModel
        status = 'success'
        tokens_in = $scdReply.usageMetadata.promptTokenCount
        tokens_out = $scdReply.usageMetadata.candidatesTokenCount
        tokens_total = $scdReply.usageMetadata.totalTokenCount
        elapsed_ms = $scdClock.ElapsedMilliseconds
        purpose = 'Phase 0 human provisioning preflight; not M5 runtime evidence'
    } | ConvertTo-Json -Compress
}
catch {
    # Do not print raw exception, request headers, key, response body or stack.
    $scdStatus = 'unknown'
    if ($_.Exception.Response) { $scdStatus = [string][int]$_.Exception.Response.StatusCode }
    Write-Output (@{model=$scdModel; status='failed'; http_status=$scdStatus} | ConvertTo-Json -Compress)
    throw 'Hosted preflight failed. Share only the sanitized summary; inspect account quota privately.'
}
finally {
    $scdHeaders.Clear()
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($scdPtr)
    $scdSecret.Dispose()
    Remove-Variable scdReply -ErrorAction SilentlyContinue
}

