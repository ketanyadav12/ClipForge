# ============================================================
#  ClipForge — Local Dev Runner (no Docker required)
#  Run from project root: .\run-dev.ps1
#  Force reinstall deps:  .\run-dev.ps1 -Reinstall
# ============================================================

param(
    [switch]$Reinstall
)

$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  ClipForge Local Dev" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

function Check-Command($cmd) {
    return $null -ne (Get-Command $cmd -ErrorAction SilentlyContinue)
}

function Fail($msg) {
    Write-Host "ERROR: $msg" -ForegroundColor Red
    exit 1
}

function Invoke-Native($label, [scriptblock]$cmd) {
    $prev = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    & $cmd
    $code = $LASTEXITCODE
    $ErrorActionPreference = $prev
    if ($code -ne 0) {
        Fail "$label failed with exit code $code"
    }
}

# ---- Prereq checks -------------------------------------------------
Write-Host "Checking prerequisites..." -ForegroundColor Yellow

if (-not (Check-Command "python")) { Fail "Python not found. Install Python 3.11+ from https://python.org" }
if (-not (Check-Command "node"))   { Fail "Node.js not found. Install Node 20+ from https://nodejs.org" }
if (-not (Check-Command "npm"))    { Fail "npm not found. Re-install Node.js" }
if (-not (Check-Command "ffmpeg")) {
    Write-Host "WARNING: ffmpeg not found on PATH — video processing will fail." -ForegroundColor Yellow
    Write-Host "         Install it in PowerShell with: winget install Gyan.FFmpeg" -ForegroundColor Yellow
}

$PY = "python"
Write-Host "OK — using Python: $(& $PY --version)" -ForegroundColor Green
Write-Host "OK — using Node:   $(node --version)" -ForegroundColor Green

# ---- Load .env -----------------------------------------------------
if (-not (Test-Path ".env")) {
    Write-Host "No .env found — copying from .env.example" -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Fail "Created .env from .env.example. Fill in GEMINI_API_KEY and REDIS_URL, then re-run .\run-dev.ps1."
}

Get-Content ".env" | Where-Object { $_ -notmatch "^\s*#" -and $_ -match "=" } | ForEach-Object {
    $parts = $_ -split "=", 2
    [System.Environment]::SetEnvironmentVariable($parts[0].Trim(), $parts[1].Trim(), "Process")
}
Write-Host "OK — .env loaded" -ForegroundColor Green

# ---- Validate Redis & Gemini config --------------------------------
$REDIS_URL = [System.Environment]::GetEnvironmentVariable("REDIS_URL", "Process")
if (-not $REDIS_URL -or $REDIS_URL -eq "redis://redis:6379/0") {
    [System.Environment]::SetEnvironmentVariable("REDIS_URL", "redis://localhost:6379/0", "Process")
    $REDIS_URL = "redis://localhost:6379/0"
}
if ($REDIS_URL -match "^REDIS_URL=") {
    Fail "Your .env has 'REDIS_URL=REDIS_URL=...'. Remove the duplicate 'REDIS_URL=' prefix."
}
if ($REDIS_URL -match "your-endpoint\.upstash\.io|YOUR_PASSWORD") {
    Fail "Your .env still has placeholder values in REDIS_URL. Paste your real Upstash rediss:// URL into .env."
}

# ---- SQLite & storage paths ----------------------------------------
$DB_URL = [System.Environment]::GetEnvironmentVariable("DATABASE_URL", "Process")
if (-not $DB_URL -or $DB_URL -match "/workspace") {
    $localDb = "sqlite:///$(Resolve-Path '.')\data\clipforge.db".Replace('\', '/')
    [System.Environment]::SetEnvironmentVariable("DATABASE_URL", $localDb, "Process")
    Write-Host "OK — DATABASE_URL set to local SQLite: $localDb" -ForegroundColor Green
}

$STORAGE_PATH = [System.Environment]::GetEnvironmentVariable("LOCAL_STORAGE_PATH", "Process")
if (-not $STORAGE_PATH -or $STORAGE_PATH -match "/workspace") {
    $localStorage = "$(Resolve-Path '.')\data\uploads"
    [System.Environment]::SetEnvironmentVariable("LOCAL_STORAGE_PATH", $localStorage, "Process")
    Write-Host "OK — LOCAL_STORAGE_PATH set to: $localStorage" -ForegroundColor Green
}

New-Item -ItemType Directory -Force "data\uploads" | Out-Null

# ---- Python venv ---------------------------------------------------
Write-Host ""
Write-Host "Setting up Python virtual environment..." -ForegroundColor Yellow

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    & $PY -m venv .venv
    Write-Host "Created .venv" -ForegroundColor Green
}

$pip = ".\.venv\Scripts\pip.exe"
$python = ".\.venv\Scripts\python.exe"
$pyStamp = ".venv\.deps_installed"

if ($Reinstall -or -not (Test-Path $pyStamp)) {
    Write-Host "Installing Python dependencies (first time downloads ~500MB of AI/video packages and takes 2-5 min)..." -ForegroundColor Yellow
    Invoke-Native "pip install api" { & $pip install -r api\requirements.txt }
    Invoke-Native "pip install worker" { & $pip install -r worker\requirements.txt }
    Set-Content -Path $pyStamp -Value (Get-Date -Format "o")
    Write-Host "OK — Python deps installed" -ForegroundColor Green
} else {
    Write-Host "OK — Python deps already installed (pass -Reinstall to update)" -ForegroundColor Green
}

# ---- Run DB migration ----------------------------------------------
Write-Host ""
Write-Host "Running Alembic migrations..." -ForegroundColor Yellow
$env:PYTHONPATH = "."
Invoke-Native "alembic upgrade" { & $python -m alembic -c api\alembic.ini upgrade head }
Write-Host "OK — DB migrated" -ForegroundColor Green

# ---- Seed assets ---------------------------------------------------
if (-not (Test-Path "assets\music\music_energetic_01.wav")) {
    if (Check-Command "ffmpeg") {
        Write-Host "Seeding placeholder music/SFX..." -ForegroundColor Yellow
        Invoke-Native "seed assets" { & $python assets\seed_assets.py }
    } else {
        Write-Host "Skipping asset seed (ffmpeg not on PATH yet)." -ForegroundColor Yellow
    }
}

# ---- Install npm deps ----------------------------------------------
Write-Host ""
if ($Reinstall -or -not (Test-Path "web\node_modules")) {
    Write-Host "Installing npm dependencies..." -ForegroundColor Yellow
    Push-Location web
    Invoke-Native "npm install" { npm install --legacy-peer-deps }
    Pop-Location
    Write-Host "OK — npm deps installed" -ForegroundColor Green
} else {
    Write-Host "OK — npm deps already installed (pass -Reinstall to update)" -ForegroundColor Green
}

# ---- Start all services --------------------------------------------
Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host "  Starting ClipForge services..." -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""
Write-Host "  API     -> http://localhost:8000" -ForegroundColor Cyan
Write-Host "  API Docs-> http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "  Web     -> http://localhost:3000" -ForegroundColor Cyan
Write-Host ""

$apiJob = Start-Process -FilePath ".\.venv\Scripts\uvicorn.exe" `
    -ArgumentList "api.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload" `
    -WorkingDirectory (Get-Location) `
    -PassThru -WindowStyle Minimized

$workerJob = Start-Process -FilePath ".\.venv\Scripts\python.exe" `
    -ArgumentList "-m", "worker.main" `
    -WorkingDirectory (Get-Location) `
    -PassThru -WindowStyle Minimized

$webJob = Start-Process -FilePath "npm.cmd" `
    -ArgumentList "run", "dev" `
    -WorkingDirectory "$(Get-Location)\web" `
    -PassThru

Write-Host "Services started (API PID=$($apiJob.Id), Worker PID=$($workerJob.Id), Web PID=$($webJob.Id))" -ForegroundColor Green
Write-Host "Opening browser in 4 seconds..." -ForegroundColor Yellow
Start-Sleep -Seconds 4
Start-Process "http://localhost:3000"

Write-Host "Press Enter to stop all services..."
Read-Host | Out-Null

Write-Host "Stopping all services..." -ForegroundColor Yellow
Stop-Process -Id $apiJob.Id    -Force -ErrorAction SilentlyContinue
Stop-Process -Id $workerJob.Id -Force -ErrorAction SilentlyContinue
Stop-Process -Id $webJob.Id    -Force -ErrorAction SilentlyContinue
Write-Host "Done." -ForegroundColor Green
