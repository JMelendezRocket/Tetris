# Tetris Game Launcher - GUI Version
# This script starts the backend Python server and GUI client

Write-Host "Starting Tetris Game (GUI Version)..." -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# Get the script directory
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path

# Backend setup
$backendPath = Join-Path $scriptPath "backend"
$venvPath = Join-Path $backendPath "venv"
$activateScript = Join-Path $venvPath "Scripts\Activate.ps1"

# Check if Python virtual environment exists
if (-Not (Test-Path $venvPath)) {
    Write-Host "Creating Python virtual environment..." -ForegroundColor Yellow
    Set-Location $backendPath
    python -m venv venv
    
    Write-Host "Installing Python dependencies..." -ForegroundColor Yellow
    & $activateScript
    pip install -r requirements.txt
    deactivate
    
    Write-Host ""
    Write-Host "[SETUP COMPLETE] Backend dependencies installed." -ForegroundColor Green
    Write-Host ""
}

# Check if GUI dependencies are installed
if (-Not (Test-Path (Join-Path $scriptPath ".gui_setup_complete"))) {
    Write-Host "Installing GUI client dependencies..." -ForegroundColor Yellow
    Set-Location $scriptPath
    pip install -r gui_requirements.txt
    
    if ($LASTEXITCODE -eq 0) {
        New-Item -Path (Join-Path $scriptPath ".gui_setup_complete") -ItemType File | Out-Null
        Write-Host ""
        Write-Host "[SETUP COMPLETE] GUI client ready!" -ForegroundColor Green
        Write-Host ""
    } else {
        Write-Host ""
        Write-Host "[WARNING] Some dependencies may not have installed correctly." -ForegroundColor Yellow
        Write-Host ""
    }
}

Write-Host ""
Write-Host "[OFFLINE MODE] Starting game locally..." -ForegroundColor Cyan
Write-Host "All game files run on your computer." -ForegroundColor Cyan
Write-Host "No internet connection required." -ForegroundColor Cyan
Write-Host ""
Write-Host "Starting Backend Server..." -ForegroundColor Green
# Start backend in a new PowerShell window
$backendScript = @"
Set-Location '$backendPath'
& '$activateScript'
Write-Host 'Backend server (LOCAL ONLY) running on http://localhost:5000' -ForegroundColor Green
python app.py
"@
Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendScript

# Wait a moment for backend to initialize
Start-Sleep -Seconds 3

Write-Host "Starting GUI Client..." -ForegroundColor Green
Set-Location $scriptPath
python gui_client.py

Write-Host ""
Write-Host "Game closed. Stopping backend server..." -ForegroundColor Yellow
Stop-Process -Name "python" -Force -ErrorAction SilentlyContinue

Write-Host ""
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "Thank you for playing TETRIS!" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press any key to close this window..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
