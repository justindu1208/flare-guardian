# ==============================================================================
#                  FLARE GUARDIAN - ONE-CLICK STARTUP SCRIPT
# ==============================================================================

Write-Host "🚀 Starting FlareGuardian Platform..." -ForegroundColor Cyan
Write-Host ""

# Get project root
$PROJECT_ROOT = $PSScriptRoot

# Check if .env exists
if (-Not (Test-Path "$PROJECT_ROOT\.env")) {
    Write-Host "❌ Error: .env file not found!" -ForegroundColor Red
    Write-Host "   Please ensure .env exists in project root" -ForegroundColor Yellow
    exit 1
}

Write-Host "✅ Environment configuration found" -ForegroundColor Green

# Start Backend (FastAPI)
Write-Host ""
Write-Host "📡 Starting Backend (FastAPI + WebSocket)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd '$PROJECT_ROOT'; `$env:PYTHONPATH='$PROJECT_ROOT\src'; Write-Host '🔥 FlareGuardian Backend Starting...' -ForegroundColor Green; python -m flare_guardian.api.app"
)

# Wait for backend to start
Write-Host "   Waiting for backend to initialize..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

# Test backend health
try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method GET -TimeoutSec 2
    Write-Host "✅ Backend is healthy: $($response.status)" -ForegroundColor Green
} catch {
    Write-Host "⚠️  Backend health check failed (might still be starting)" -ForegroundColor Yellow
}

# Check if frontend dependencies are installed
$FRONTEND_PATH = "$PROJECT_ROOT\frontend"
if (-Not (Test-Path "$FRONTEND_PATH\node_modules")) {
    Write-Host ""
    Write-Host "📦 Installing frontend dependencies (first time only)..." -ForegroundColor Cyan
    cd $FRONTEND_PATH
    npm install
    cd $PROJECT_ROOT
}

# Start Frontend (Next.js)
Write-Host ""
Write-Host "🎨 Starting Frontend (Next.js Dashboard)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd '$FRONTEND_PATH'; Write-Host '⚡ Next.js Dashboard Starting...' -ForegroundColor Green; npm run dev"
)

# Wait for frontend to build
Write-Host "   Waiting for Next.js to build..." -ForegroundColor Yellow
Start-Sleep -Seconds 8

# Open browser
Write-Host ""
Write-Host "🌐 Opening browser..." -ForegroundColor Cyan
Start-Sleep -Seconds 2
Start-Process "http://localhost:3000"

# Summary
Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host "✅ FlareGuardian Platform Started!" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""
Write-Host "📡 Backend API:  http://localhost:8000" -ForegroundColor Cyan
Write-Host "📡 API Docs:     http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "🎨 Frontend UI:  http://localhost:3000" -ForegroundColor Cyan
Write-Host "🔌 WebSocket:    ws://localhost:8000/ws/swarm" -ForegroundColor Cyan
Write-Host ""
Write-Host "💡 To stop: Close the PowerShell windows" -ForegroundColor Yellow
Write-Host "💡 To restart: Run .\start.ps1 again" -ForegroundColor Yellow
Write-Host ""
