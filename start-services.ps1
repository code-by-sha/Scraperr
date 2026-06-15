# Start all services script

Write-Host "🚀 Starting all services..." -ForegroundColor Green
Write-Host ""

# Start infrastructure
Write-Host "📦 Starting Docker containers..." -ForegroundColor Yellow
docker-compose up -d

Write-Host ""
Write-Host "✅ All Docker services started!" -ForegroundColor Green
Write-Host ""
Write-Host "🔍 Service Status:" -ForegroundColor Cyan
docker-compose ps
Write-Host ""

Write-Host "📋 To view logs:" -ForegroundColor Yellow
Write-Host "   docker-compose logs -f" -ForegroundColor Gray
Write-Host ""

Write-Host "🌐 Access points:" -ForegroundColor Cyan
Write-Host "   Backend API:    http://localhost:8000" -ForegroundColor White
Write-Host "   API Docs:       http://localhost:8000/docs" -ForegroundColor White
Write-Host "   Flower (Celery): http://localhost:5555" -ForegroundColor White
Write-Host ""

Write-Host "⚠️  Note: Frontend needs to be started separately:" -ForegroundColor Yellow
Write-Host "   cd frontend" -ForegroundColor Gray
Write-Host "   npm run dev" -ForegroundColor Gray
Write-Host ""

Write-Host "🛑 To stop all services:" -ForegroundColor Yellow
Write-Host "   docker-compose down" -ForegroundColor Gray
