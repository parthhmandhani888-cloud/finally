# Stop and remove the FinAlly container. The finally-data volume is kept.
docker stop finally *> $null
docker rm finally *> $null
Write-Host "FinAlly stopped (data kept in volume finally-data)"
