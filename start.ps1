<#
    Minimal start script (ASCII only) to avoid encoding / quote parse issues.
    Usage:
        powershell -ExecutionPolicy Bypass -File .\start.ps1
    Env vars (optional): API_HOST, API_PORT, PLATFORM_MODE
#>

$ErrorActionPreference = 'Stop'

function Info($m){ Write-Host $m -ForegroundColor Cyan }
function Warn($m){ Write-Host $m -ForegroundColor Yellow }
function Err ($m){ Write-Host $m -ForegroundColor Red }
function Ok  ($m){ Write-Host $m -ForegroundColor Green }

Info '=== HKPC Real-Time Intelligence Platform Starter ==='

if (-not (Get-Command python -ErrorAction SilentlyContinue)) { Err 'python not found in PATH'; exit 1 }

# Create venv if missing
$venvAct = '.\.venv\Scripts\Activate.ps1'
if (-not (Test-Path $venvAct)) {
    Warn 'Creating virtual env (.venv)...'
    python -m venv .venv
    if (-not $?) { Err 'Failed to create virtual env'; exit 1 }
}
Warn 'Activating virtual env'
& $venvAct

# Ensure pip recent (ignore failures)
try { python -m pip install --upgrade pip 1>$null 2>$null } catch {}

# Pick requirements
$reqFile = $null
if (Test-Path '.\requirements.txt') { $reqFile = 'requirements.txt' }
elseif (Test-Path '.\hkpc_platform\requirements.txt') { $reqFile = 'hkpc_platform/requirements.txt' }

if ($reqFile) {
    $needInstall = $true
    try {
        python -c "import uvicorn" 1>$null 2>$null
        if ($LASTEXITCODE -eq 0) { $needInstall = $false }
    } catch {}
    if ($needInstall) {
        Warn "Installing dependencies ($reqFile)"
        pip install -r $reqFile
        if (-not $?) { Err 'Dependency installation failed'; exit 1 }
    } else {
        Ok 'Dependencies present (skip install)'
    }
} else {
    Warn 'No requirements file found (skip install)'
}

# Defaults
if (-not $env:API_HOST) { $env:API_HOST = '127.0.0.1' }
if (-not $env:API_PORT) { $env:API_PORT = '8091' }
if (-not $env:PLATFORM_MODE) { $env:PLATFORM_MODE = 'finance' }

Ok    "Host:      $env:API_HOST"
Ok    "Port:      $env:API_PORT"
Ok    "Mode:      $env:PLATFORM_MODE"
Info  "Dashboard: http://$env:API_HOST:$env:API_PORT/dashboard"
Info  "Docs:      http://$env:API_HOST:$env:API_PORT/docs"
Info  "Metrics:   http://$env:API_HOST:$env:API_PORT/metrics"

Warn 'Starting uvicorn (Ctrl+C to stop)'
python -m uvicorn hkpc_platform.api.api_gateway:app --host $env:API_HOST --port $env:API_PORT --reload
