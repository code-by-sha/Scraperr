# Google Maps Scraper SaaS - Manual Setup (Without Docker)
# For development when Docker is not available

Write-Host "Google Maps Scraper SaaS - Manual Setup" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

Write-Host "This setup will configure the project to use:" -ForegroundColor Yellow
Write-Host "  - SQLite database (instead of PostgreSQL)" -ForegroundColor Yellow
Write-Host "  - Local Redis (or file-based task queue)" -ForegroundColor Yellow
Write-Host ""

# Check prerequisites
Write-Host "Checking prerequisites..." -ForegroundColor Yellow

# Check Node.js
try {
    node --version | Out-Null
    Write-Host "[OK] Node.js is installed" -ForegroundColor Green
}
catch {
    Write-Host "[ERROR] Node.js is not installed. Please install Node.js 20+" -ForegroundColor Red
    Write-Host "Download from: https://nodejs.org/" -ForegroundColor Cyan
    exit 1
}

# Check Python
try {
    python --version | Out-Null
    Write-Host "[OK] Python is installed" -ForegroundColor Green
}
catch {
    Write-Host "[ERROR] Python is not installed. Please install Python 3.12+" -ForegroundColor Red
    Write-Host "Download from: https://www.python.org/downloads/" -ForegroundColor Cyan
    exit 1
}

Write-Host ""
Write-Host "Setting up backend..." -ForegroundColor Yellow
Set-Location backend

# Create .env with SQLite configuration
Write-Host "Creating .env file with SQLite database..." -ForegroundColor Yellow
@"
# Application
APP_NAME=Google Maps Scraper SaaS
ENVIRONMENT=development
DEBUG=True
SECRET_KEY=dev-secret-key-change-in-production-$(Get-Random)
API_VERSION=v1

# Database - SQLite for development
DATABASE_URL=sqlite:///./maps_scraper.db

# Redis - Using memory for development
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# JWT
JWT_SECRET_KEY=dev-jwt-secret-$(Get-Random)
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS
FRONTEND_URL=http://localhost:3000

# Rate Limiting
RATE_LIMIT_PER_MINUTE=60

# Scraping
PROXY_ENABLED=False
"@ | Out-File -FilePath .env -Encoding utf8

# Create virtual environment
if (-not (Test-Path "venv"))
{
    Write-Host "Creating Python virtual environment..." -ForegroundColor Yellow
    python -m venv venv
}

# Activate and install
Write-Host "Installing Python dependencies (this may take a few minutes)..." -ForegroundColor Yellow
& .\venv\Scripts\python.exe -m pip install --upgrade pip
& .\venv\Scripts\pip.exe install -r requirements.txt

Write-Host "Installing Playwright browsers..." -ForegroundColor Yellow
& .\venv\Scripts\playwright.exe install chromium

Write-Host "Initializing SQLite database..." -ForegroundColor Yellow
& .\venv\Scripts\python.exe init_db.py

Set-Location ..

# Frontend setup
Write-Host ""
Write-Host "Setting up frontend..." -ForegroundColor Yellow
Set-Location frontend

# Create .env.local
if (-not (Test-Path ".env.local"))
{
    Write-Host "Creating .env.local file..." -ForegroundColor Yellow
    @"
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
"@ | Out-File -FilePath .env.local -Encoding utf8
}

Write-Host "Installing Node.js dependencies (this may take a few minutes)..." -ForegroundColor Yellow
npm install

Set-Location ..

Write-Host ""
Write-Host "Setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "IMPORTANT: Install Redis (optional but recommended)" -ForegroundColor Yellow
Write-Host "  Option 1: Install Redis using WSL" -ForegroundColor Cyan
Write-Host "  Option 2: Download Memurai (Redis for Windows)" -ForegroundColor Cyan
Write-Host "            https://www.memurai.com/get-memurai" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Start Redis (if installed)" -ForegroundColor White
Write-Host "   redis-server" -ForegroundColor Gray
Write-Host ""
Write-Host "2. Start the backend:" -ForegroundColor White
Write-Host "   cd backend" -ForegroundColor Gray
Write-Host "   .\venv\Scripts\Activate" -ForegroundColor Gray
Write-Host "   uvicorn app.main:app --reload" -ForegroundColor Gray
Write-Host ""
Write-Host "3. Start the Celery worker (new terminal, if Redis is running):" -ForegroundColor White
Write-Host "   cd backend" -ForegroundColor Gray
Write-Host "   .\venv\Scripts\Activate" -ForegroundColor Gray
Write-Host "   celery -A app.celery_worker.celery_app worker --loglevel=info --pool=solo" -ForegroundColor Gray
Write-Host ""
Write-Host "4. Start the frontend (new terminal):" -ForegroundColor White
Write-Host "   cd frontend" -ForegroundColor Gray
Write-Host "   npm run dev" -ForegroundColor Gray
Write-Host ""
Write-Host "Access points:" -ForegroundColor Cyan
Write-Host "   Frontend:  http://localhost:3000" -ForegroundColor White
Write-Host "   Backend:   http://localhost:8000" -ForegroundColor White
Write-Host "   API Docs:  http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
Write-Host "Note: Without Redis, background tasks won't work." -ForegroundColor Yellow
Write-Host "      The API will still function, but scraping jobs won't process." -ForegroundColor Yellow
