# ============================================================
#  ClipForge — Local Dev Runner (no Docker required)
#  Run from project root: .\run-dev.ps1
#  Add -Reinstall to force pip/npm reinstall.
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

# ---- Prereq checks -------------------------------------------------
Write-Host "Checking prerequisites..." -ForegroundColor Yellow

$PY = "python"
if (-not (Check-Command $PY)) {
    if (Check-Command "py") { $PY = "py" } else { Fail "Python not found. Install Python 3.11+ from https://python.org" }
}
if (-not (Check-Command "node")) { Fail "Node.js not found. Install Node 20+ from https://nodejs.org" }
if (-not (Check-Command "npm"))  { Fail "npm not found. Re-install Node.js" }

# Refresh PATH from User/Machine registry (picks up newly installed FFmpeg)
$userPath = [System.Environment]::GetEnvironmentVariable("Path", "User")
$machPath = [System.Environment]::GetEnvironmentVariable("Path", "Machine")
$env:PATH = "$userPath;$machPath;$env:PATH"
if (-not (Check-Command "ffmpeg")) {
    Write-Host "WARNING: ffmpeg not found on PATH — video processing will fail." -ForegroundColor Yellow
    Write-Host "         Install with: winget install -e --id Gyan.FFmpeg.Essentials" -ForegroundColor Yellow
}

Write-Host "OK — Python: $(& $PY --version)" -ForegroundColor Green
Write-Host "OK — Node:   $(node --version)" -ForegroundColor Green

# ---- Load .env cleanly (strip inline # comments and quotes) --------
if (-not (Test-Path ".env")) {
    Write-Host "No .env found — copying from .env.example" -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host "EDIT .env and add your GEMINI_API_KEY and REDIS_URL, then re-run this script." -ForegroundColor Red
    exit 1
}

Get-Content ".env" | ForEach-Object {
    $line = $_.Trim()
    if (-not $line -or $line.StartsWith("#")) { return }
    if ($line -match '^([A-Za-z_][A-Za-z0-9_]*)=(.*)$') {
        $key = $matches[1].Trim()
        $val = $matches[2].Trim()
        # Strip surrounding quotes or inline comments
        if ($val.StartsWith('"') -and $val -match '^"([^"]*)"') {
            $val = $matches[1]
        } elseif ($val.StartsWith("'") -and $val -match "^'([^']*)'") {
            $val = $matches[1]
        } else {
            $val = ($val -split '\s+#', 2)[0].Trim()
        }
        [System.Environment]::SetEnvironmentVariable($key, $val, "Process")
    }
}
Write-Host "OK — .env loaded" -ForegroundColor Green

# ---- Redis check ---------------------------------------------------
$REDIS_URL = [System.Environment]::GetEnvironmentVariable("REDIS_URL", "Process")
if (-not $REDIS_URL -or $REDIS_URL -eq "redis://redis:6379/0") {
    [System.Environment]::SetEnvironmentVariable("REDIS_URL", "redis://localhost:6379/0", "Process")
    $REDIS_URL = "redis://localhost:6379/0"
}
if ($REDIS_URL -match "your-endpoint\.upstash\.io|^REDIS_URL=") {
    Write-Host "WARNING: REDIS_URL in .env looks incomplete or duplicated. Check line REDIS_URL=..." -ForegroundColor Red
}

# ---- SQLite & storage path override for local Windows --------------
$DB_URL = [System.Environment]::GetEnvironmentVariable("DATABASE_URL", "Process")
if (-not $DB_URL -or $DB_URL -match "/workspace") {
    $localDb = "sqlite:///$(Resolve-Path '.')\data\clipforge.db".Replace('\', '/')
    [System.Environment]::SetEnvironmentVariable("DATABASE_URL", $localDb, "Process")
    Write-Host "OK — DATABASE_URL: $localDb" -ForegroundColor Green
}

$STORAGE_PATH = [System.Environment]::GetEnvironmentVariable("LOCAL_STORAGE_PATH", "Process")
if (-not $STORAGE_PATH -or $STORAGE_PATH -match "/workspace") {
    $localStorage = "$(Resolve-Path '.')\data\uploads"
    [System.Environment]::SetEnvironmentVariable("LOCAL_STORAGE_PATH", $localStorage, "Process")
    Write-Host "OK — LOCAL_STORAGE_PATH: $localStorage" -ForegroundColor Green
}

New-Item -ItemType Directory -Force "data\uploads" | Out-Null

# ---- Python venv ---------------------------------------------------
$ErrorActionPreference = "Continue"

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Host "Creating Python virtual environment..." -ForegroundColor Yellow
    & $PY -m venv .venv
    if ($LASTEXITCODE -ne 0) { Fail "Failed to create .venv" }
}

$pip = ".\.venv\Scripts\pip.exe"
$python = ".\.venv\Scripts\python.exe"
$pySentinel = ".venv\.deps_installed"

if ($Reinstall -or -not (Test-Path $pySentinel)) {
    Write-Host "Installing API & Worker Python dependencies (first run takes a few minutes)..." -ForegroundColor Yellow
    & $pip install -r api\requirements.txt
    if ($LASTEXITCODE -ne 0) { Fail "pip install api\requirements.txt failed" }
    & $pip install -r worker\requirements.txt
    if ($LASTEXITCODE -ne 0) { Fail "pip install worker\requirements.txt failed" }
    "ok" | Out-File -FilePath $pySentinel -Encoding utf8
    Write-Host "OK — Python deps installed" -ForegroundColor Green
} else {
    Write-Host "OK — Python deps already installed (pass -Reinstall to update)" -ForegroundColor Green
}

# ---- Run DB migration ----------------------------------------------
Write-Host "Running Alembic migrations..." -ForegroundColor Yellow
$env:PYTHONPATH = "."
& $python -m alembic -c api\alembic.ini upgrade head
if ($LASTEXITCODE -ne 0) { Fail "Alembic migration failed" }
Write-Host "OK — DB migrated" -ForegroundColor Green

# ---- Seed assets ---------------------------------------------------
if (-not (Test-Path "assets\music\energetic_placeholder_01.mp3")) {
    if (Check-Command "ffmpeg") {
        Write-Host "Seeding placeholder music/SFX..." -ForegroundColor Yellow
        & $python assets\seed_assets.py
    } else {
        Write-Host "Skipping asset seed (ffmpeg not found)" -ForegroundColor Yellow
    }
}

# ---- Install npm deps ----------------------------------------------
$npmSentinel = "web\node_modules\.package-lock.json"
if ($Reinstall -or -not (Test-Path "web\node_modules")) {
    Write-Host "Installing npm dependencies..." -ForegroundColor Yellow
    Push-Location web
    npm install --legacy-peer-deps
    $npmExit = $LASTEXITCODE
    Pop-Location
    if ($npmExit -ne 0) { Fail "npm install failed" }
    Write-Host "OK — npm deps installed" -ForegroundColor Green
} else {
    Write-Host "OK — npm deps already installed (pass -Reinstall to update)" -ForegroundColor Green
}

$ErrorActionPreference = "Stop"

# ---- Start all services --------------------------------------------
Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host "  Starting ClipForge services..." -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host "  API      -> http://localhost:8000" -ForegroundColor Cyan
Write-Host "  API Docs -> http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "  Web      -> http://localhost:3000" -ForegroundColor Cyan
Write-Host ""

$apiJob = Start-Process -FilePath ".\.venv\Scripts\uvicorn.exe" `
    -ArgumentList "api.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload" `
    -WorkingDirectory (Get-Location) `
    -PassThru

$workerJob = Start-Process -FilePath ".\.venv\Scripts\python.exe" `
    -ArgumentList "-m", "worker.main" `
    -WorkingDirectory (Get-Location) `
    -PassThru

$webJob = Start-Process -FilePath "npm.cmd" `
    -ArgumentList "run", "dev" `
    -WorkingDirectory "$(Get-Location)\web" `
    -PassThru

Write-Host "Services started (API PID=$($apiJob.Id), Worker PID=$($workerJob.Id), Web PID=$($webJob.Id))" -ForegroundColor Green
Write-Host "Opening http://localhost:3000 in 4 seconds..." -ForegroundColor Yellow
Start-Sleep -Seconds 4
Start-Process "http://localhost:3000"

Write-Host "Press Enter to stop all services..."
Read-Host | Out-Null

Write-Host "Stopping all services..." -ForegroundColor Yellow
Stop-Process -Id $apiJob.Id    -Force -ErrorAction SilentlyContinue
Stop-Process -Id $workerJob.Id -Force -ErrorAction SilentlyContinue
Stop-Process -Id $webJob.Id    -Force -ErrorAction SilentlyContinue
Write-Host "Done." -ForegroundColor Green
