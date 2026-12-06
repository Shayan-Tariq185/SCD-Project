param(
    [Parameter(Mandatory = $true)]
    [string]$ArtifactPath,
    [string]$ManifestPath = "artifacts/model-manifest.json",
    [string]$DestinationDir = "artifacts/models"
)

$ErrorActionPreference = "Stop"
if (-not (Test-Path $ArtifactPath)) {
    throw "Model artifact not found: $ArtifactPath"
}
if (-not (Test-Path $ManifestPath)) {
    throw "Model manifest not found: $ManifestPath"
}

$manifest = Get-Content $ManifestPath -Raw | ConvertFrom-Json
$actualHash = (Get-FileHash -Path $ArtifactPath -Algorithm SHA256).Hash.ToLower()
if ($actualHash -ne $manifest.gguf_sha256.ToLower()) {
    throw "SHA-256 mismatch! Expected $($manifest.gguf_sha256), got $actualHash"
}

New-Item -ItemType Directory -Force -Path $DestinationDir | Out-Null
$dest = Join-Path $DestinationDir "scorer.gguf"
Copy-Item -Path $ArtifactPath -Destination $dest -Force
Write-Host "Verified and imported model artifact to $dest (sha256=$actualHash)"
