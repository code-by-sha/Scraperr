# Development start script - runs backend and worker manually

Write-Host "🚀 Starting development environment..." -ForegroundColor Green
Write-Host ""

# Start infrastructure only
Write-Host "📦 Starting PostgreSQL and Redis..." -ForegroundColor Yellow
docker-compose up -d postgres redis

Write-Host ""
Write-Host "⏳ Waiting for databases to be ready..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

Write-Host ""
Write-Host "✅ Infrastructure ready!" -ForegroundColor Green
Write-Host ""

Write-Host "📋 Now start these in separate terminals:" -ForegroundColor Cyan
Write-Host ""
Write-Host "Terminal 1 - Backend:" -ForegroundColor Yellow
Write-Host "   cd backend" -ForegroundColor Gray
Write-Host "   .\venv\Scripts\Activate" -ForegroundColor Gray
Write-Host "   uvicorn app.main:app --reload" -ForegroundColor Gray
Write-Host ""
Write-Host "Terminal 2 - Celery Worker:" -ForegroundColor Yellow
Write-Host "   cd backend" -ForegroundColor Gray
Write-Host "   .\venv\Scripts\Activate" -ForegroundColor Gray
Write-Host "   celery -A app.celery_worker.celery_app worker --loglevel=info --pool=solo" -ForegroundColor Gray
Write-Host ""
Write-Host "Terminal 3 - Frontend:" -ForegroundColor Yellow
Write-Host "   cd frontend" -ForegroundColor Gray
Write-Host "   npm run dev" -ForegroundColor Gray
Write-Host ""
Write-Host "Optional - Celery Flower (monitoring):" -ForegroundColor Yellow
Write-Host "   cd backend" -ForegroundColor Gray
Write-Host "   .\venv\Scripts\Activate" -ForegroundColor Gray
Write-Host "   celery -A app.celery_worker.celery_app flower --port=5555" -ForegroundColor Gray
Write-Host ""
