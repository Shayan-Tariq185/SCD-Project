[CmdletBinding()]
param([string]$BaseUrl='http://localhost:8080',[ValidateSet('replay','live')][string]$Mode='replay')
$ErrorActionPreference='Stop'
$scdRoot=Split-Path $PSScriptRoot -Parent
Set-Location $scdRoot
$scdPython=Join-Path $scdRoot '.venv/Scripts/python.exe'
& $scdPython -m scripts.smoke_http --base-url ($BaseUrl.TrimEnd('/')+'/api') --expect-mode $Mode
if ($LASTEXITCODE -ne 0) { throw 'Authenticated smoke failed; do not promote this release' }
