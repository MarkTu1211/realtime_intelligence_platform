<#
Finance demo script: ingest sample events, fetch features, show metrics.
Usage:
  powershell -ExecutionPolicy Bypass -File .\scripts\demo_finance.ps1 -Port 8091 -Entity DEMOCOIN
#>
param(
  [string]$ApiHost = "127.0.0.1",
  [int]$Port = 8091,
  [string]$Entity = "DEMOCOIN"
)
$base = "http://$ApiHost`:$Port"
Write-Host "[1/4] Health" -ForegroundColor Cyan
try { Invoke-RestMethod -Uri "$base/health" | Out-Host } catch { Write-Host "Health failed" -ForegroundColor Red }
Write-Host "[2/4] Ingest price events" -ForegroundColor Cyan
1..6 | ForEach-Object { $v = 100 + $_; Invoke-RestMethod -Uri "$base/api/ingest/simple?domain=finance&entity=$Entity&value=$v&field=price" -Method POST | Out-Null; Start-Sleep -Milliseconds 150 }
Write-Host "[3/4] Fetch features" -ForegroundColor Cyan
$feat = Invoke-RestMethod -Uri "$base/api/features/finance/$Entity"; $feat | Out-Host
Write-Host "[4/4] Metrics head" -ForegroundColor Cyan
(Invoke-WebRequest -Uri "$base/metrics").Content.Split("`n")[0..24]
Write-Host "Done." -ForegroundColor Green
