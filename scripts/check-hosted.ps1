param(
    [string]$ToolsUrl = "http://localhost:8005"
)

$ErrorActionPreference = "Stop"
$body = @{
    task = "preflight_check"
    prompt = "Reply with OK"
    max_tokens = 16
} | ConvertTo-Json

$resp = Invoke-RestMethod -Method Post -Uri "$ToolsUrl/llm" -ContentType "application/json" -Body $body
[PSCustomObject]@{
    status = $resp.status
    model_id = $resp.model_id
    requests = $resp.usage.requests
    tokens = $resp.usage.tokens
    cost_usd = $resp.usage.cost_usd
} | ConvertTo-Json
