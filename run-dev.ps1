# ============================================================
#  ClipForge — Local Dev Runner (no Docker required)
#  Run from project root: .\run-dev.ps1
# ============================================================

$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  ClipForge Local Dev" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# ---- Helpers -------------------------------------------------------
function Check-Command($cmd) {
    return $null -ne (Get-Command $cmd -ErrorAction SilentlyContinue)
}

function Fail($msg) {
    Write-Host "ERROR: $msg" -ForegroundColor Red
    exit 1
}

# ---- Prereq checks -------------------------------------------------
Write-Host "Checking prerequisites..." -ForegroundColor Yellow

if (-not (Check-Command "python")) { Fail "Python not found. Install Python 3.11+ from https://python.org" }
if (-not (Check-Command "node"))   { Fail "Node.js not found. Install Node 20+ from https://nodejs.org" }
if (-not (Check-Command "npm"))    { Fail "npm not found. Re-install Node.js" }
if (-not (Check-Command "ffmpeg")) { Write-Host "WARNING: ffmpeg not on PATH — video processing will fail." -ForegroundColor Yellow }

$PY = "python"
Write-Host "OK — using Python: $(& $PY --version)" -ForegroundColor Green
Write-Host "OK — using Node:   $(node --version)" -ForegroundColor Green

# ---- Load .env -----------------------------------------------------
if (-not (Test-Path ".env")) {
    Write-Host "No .env found — copying from .env.example" -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host "EDIT .env and add your GEMINI_API_KEY, then re-run this script." -ForegroundColor Red
    exit 1
}

# Parse .env into environment for child processes
Get-Content ".env" | Where-Object { $_ -notmatch "^\s*#" -and $_ -match "=" } | ForEach-Object {
    $parts = $_ -split "=", 2
    [System.Environment]::SetEnvironmentVariable($parts[0].Trim(), $parts[1].Trim(), "Process")
}
Write-Host "OK — .env loaded" -ForegroundColor Green

# ---- Redis check ---------------------------------------------------
$REDIS_URL = [System.Environment]::GetEnvironmentVariable("REDIS_URL", "Process")
if (-not $REDIS_URL -or $REDIS_URL -eq "redis://redis:6379/0") {
    # Default docker URL — switch to localhost for local dev
    [System.Environment]::SetEnvironmentVariable("REDIS_URL", "redis://localhost:6379/0", "Process")
    $REDIS_URL = "redis://localhost:6379/0"
}

Write-Host ""
Write-Host "NOTE: Redis must be running at $REDIS_URL" -ForegroundColor Yellow
Write-Host "      Options:" -ForegroundColor Yellow
Write-Host "        1. WSL: open Ubuntu terminal, run: redis-server" -ForegroundColor Yellow
Write-Host "        2. Use Upstash free Redis at https://upstash.com and set REDIS_URL in .env" -ForegroundColor Yellow
Write-Host "        3. Install Redis for Windows: https://github.com/microsoftarchive/redis/releases" -ForegroundColor Yellow
Write-Host ""

# ---- SQLite path override -----------------------------------------
# In Docker the DB is at /workspace/data — locally use ./data
$DB_URL = [System.Environment]::GetEnvironmentVariable("DATABASE_URL", "Process")
if ($DB_URL -match "/workspace") {
    $localDb = "sqlite:///$(Resolve-Path '.')\data\clipforge.db".Replace('\', '/')
    [System.Environment]::SetEnvironmentVariable("DATABASE_URL", $localDb, "Process")
    Write-Host "OK — DATABASE_URL set to local SQLite: $localDb" -ForegroundColor Green
}

$STORAGE_PATH = [System.Environment]::GetEnvironmentVariable("LOCAL_STORAGE_PATH", "Process")
if ($STORAGE_PATH -match "/workspace") {
    $localStorage = "$(Resolve-Path '.')\data\uploads"
    [System.Environment]::SetEnvironmentVariable("LOCAL_STORAGE_PATH", $localStorage, "Process")
    Write-Host "OK — LOCAL_STORAGE_PATH set to: $localStorage" -ForegroundColor Green
}

New-Item -ItemType Directory -Force "data\uploads" | Out-Null

# ---- Python venv ---------------------------------------------------
Write-Host ""
Write-Host "Setting up Python virtual environment..." -ForegroundColor Yellow

if (-not (Test-Path ".venv")) {
    & $PY -m venv .venv
    Write-Host "Created .venv" -ForegroundColor Green
}

$pip = ".\.venv\Scripts\pip.exe"
$python = ".\.venv\Scripts\python.exe"

Write-Host "Installing API dependencies..."
& $pip install -q -r api\requirements.txt
Write-Host "Installing Worker dependencies..."
& $pip install -q -r worker\requirements.txt
Write-Host "OK — Python deps installed" -ForegroundColor Green

# ---- Run DB migration ----------------------------------------------
Write-Host ""
Write-Host "Running Alembic migrations..." -ForegroundColor Yellow
$env:PYTHONPATH = "."
& $python -m alembic -c api\alembic.ini upgrade head
Write-Host "OK — DB migrated" -ForegroundColor Green

# ---- Seed assets ---------------------------------------------------
if (-not (Test-Path "assets\music\music_energetic_01.wav")) {
    Write-Host "Seeding placeholder music/SFX..." -ForegroundColor Yellow
    & $python assets\seed_assets.py
}

# ---- Install npm deps ----------------------------------------------
Write-Host ""
Write-Host "Installing npm dependencies..." -ForegroundColor Yellow
Push-Location web
npm install --legacy-peer-deps --silent
Pop-Location
Write-Host "OK — npm deps installed" -ForegroundColor Green

# ---- Start all services in parallel --------------------------------
Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host "  Starting ClipForge services..." -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""
Write-Host "  API     -> http://localhost:8000" -ForegroundColor Cyan
Write-Host "  API Docs-> http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "  Web     -> http://localhost:3000" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press Ctrl+C to stop all services." -ForegroundColor Yellow
Write-Host ""

# Start API
$apiJob = Start-Process -FilePath ".\.venv\Scripts\uvicorn.exe" `
    -ArgumentList "api.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload" `
    -WorkingDirectory (Get-Location) `
    -PassThru -WindowStyle Minimized

# Start Worker  
$workerJob = Start-Process -FilePath ".\.venv\Scripts\python.exe" `
    -ArgumentList "-m", "worker.main" `
    -WorkingDirectory (Get-Location) `
    -PassThru -WindowStyle Minimized

# Start Next.js
$webJob = Start-Process -FilePath "npm.cmd" `
    -ArgumentList "run", "dev" `
    -WorkingDirectory "$(Get-Location)\web" `
    -PassThru

Write-Host "Services started (API PID=$($apiJob.Id), Worker PID=$($workerJob.Id), Web PID=$($webJob.Id))" -ForegroundColor Green
Write-Host ""
Write-Host "Opening browser in 4 seconds..." -ForegroundColor Yellow
Start-Sleep -Seconds 4
Start-Process "http://localhost:3000"

# Wait for user to exit
Write-Host "Press Enter to stop all services..."
Read-Host | Out-Null

# Cleanup
Write-Host "Stopping all services..." -ForegroundColor Yellow
Stop-Process -Id $apiJob.Id    -Force -ErrorAction SilentlyContinue
Stop-Process -Id $workerJob.Id -Force -ErrorAction SilentlyContinue
Stop-Process -Id $webJob.Id    -Force -ErrorAction SilentlyContinue
Write-Host "Done." -ForegroundColor Green
