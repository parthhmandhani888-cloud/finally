# Start FinAlly in Docker. Usage: scripts\start_windows.ps1 [-Build]
param([switch]$Build)
$ErrorActionPreference = "Stop"

Set-Location (Join-Path $PSScriptRoot "..")
$Image = "finally"
$Container = "finally"
$Url = "http://localhost:8000"

if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
    Write-Host "Created .env from .env.example"
}

docker image inspect $Image *> $null
if ($Build -or $LASTEXITCODE -ne 0) {
    docker build -t $Image .
    if ($LASTEXITCODE -ne 0) { exit 1 }
}

docker rm -f $Container *> $null
docker run -d --name $Container -v finally-data:/app/db -p 8000:8000 --env-file .env $Image | Out-Null
if ($LASTEXITCODE -ne 0) { exit 1 }

Write-Host "FinAlly is running at $Url"
Start-Process $Url
