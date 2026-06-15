# Google Maps Scraper SaaS - Quick Start Script
# Run this script to set up the entire project

Write-Host "Google Maps Scraper SaaS - Quick Start" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Green
Write-Host ""

# Check prerequisites
Write-Host "Checking prerequisites..." -ForegroundColor Yellow

# Check Docker
try {
    docker --version | Out-Null
    Write-Host "[OK] Docker is installed" -ForegroundColor Green
}
catch {
    Write-Host "[ERROR] Docker is not installed. Please install Docker Desktop first." -ForegroundColor Red
    exit 1
}

# Check Node.js
try {
    node --version | Out-Null
    Write-Host "[OK] Node.js is installed" -ForegroundColor Green
}
catch {
    Write-Host "[ERROR] Node.js is not installed. Please install Node.js 20+ first." -ForegroundColor Red
    exit 1
}

# Check Python
try {
    python --version | Out-Null
    Write-Host "[OK] Python is installed" -ForegroundColor Green
}
catch {
    Write-Host "[ERROR] Python is not installed. Please install Python 3.12+ first." -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Starting infrastructure (PostgreSQL & Redis)..." -ForegroundColor Yellow
docker-compose up -d postgres redis

Write-Host ""
Write-Host "Waiting for databases to be ready..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

# Backend setup
Write-Host ""
Write-Host "Setting up backend..." -ForegroundColor Yellow
Set-Location backend

# Create .env if it doesn't exist
if (-not (Test-Path ".env"))
{
    Write-Host "Creating .env file..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "Please edit backend/.env and update SECRET_KEY and JWT_SECRET_KEY" -ForegroundColor Cyan
}

# Create virtual environment
if (-not (Test-Path "venv"))
{
    Write-Host "Creating Python virtual environment..." -ForegroundColor Yellow
    python -m venv venv
}

# Activate virtual environment and install dependencies
Write-Host "Installing Python dependencies..." -ForegroundColor Yellow
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

Write-Host "Installing Playwright browsers..." -ForegroundColor Yellow
playwright install chromium

Write-Host "Initializing database..." -ForegroundColor Yellow
python init_db.py

Set-Location ..

# Frontend setup
Write-Host ""
Write-Host "Setting up frontend..." -ForegroundColor Yellow
Set-Location frontend

# Create .env.local if it doesn't exist
if (-not (Test-Path ".env.local"))
{
    Write-Host "Creating .env.local file..." -ForegroundColor Yellow
    Copy-Item .env.local.example .env.local
}

# Install dependencies
Write-Host "Installing Node.js dependencies..." -ForegroundColor Yellow
npm install

Set-Location ..

Write-Host ""
Write-Host "Setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Start the backend:" -ForegroundColor White
Write-Host "   cd backend" -ForegroundColor Gray
Write-Host "   .\venv\Scripts\Activate" -ForegroundColor Gray
Write-Host "   uvicorn app.main:app --reload" -ForegroundColor Gray
Write-Host ""
Write-Host "2. Start the Celery worker (new terminal):" -ForegroundColor White
Write-Host "   cd backend" -ForegroundColor Gray
Write-Host "   .\venv\Scripts\Activate" -ForegroundColor Gray
Write-Host "   celery -A app.celery_worker.celery_app worker --loglevel=info --pool=solo" -ForegroundColor Gray
Write-Host ""
Write-Host "3. Start the frontend (new terminal):" -ForegroundColor White
Write-Host "   cd frontend" -ForegroundColor Gray
Write-Host "   npm run dev" -ForegroundColor Gray
Write-Host ""
Write-Host "Access points:" -ForegroundColor Cyan
Write-Host "   Frontend:  http://localhost:3000" -ForegroundColor White
Write-Host "   Backend:   http://localhost:8000" -ForegroundColor White
Write-Host "   API Docs:  http://localhost:8000/docs" -ForegroundColor White
Write-Host "   Flower:    http://localhost:5555 (optional)" -ForegroundColor White
Write-Host ""
Write-Host "For more details, see SETUP.md" -ForegroundColor Yellow
