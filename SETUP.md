# Google Maps Scraper SaaS - Setup Guide

## Phase 1: MVP Setup (Local Development)

### Prerequisites
- Docker & Docker Compose installed
- Node.js 20+ installed  
- Python 3.12+ installed
- PostgreSQL client (optional, for direct DB access)

---

## Backend Setup

### 1. Navigate to backend directory
```powershell
cd backend
```

### 2. Create virtual environment
```powershell
python -m venv venv
.\venv\Scripts\Activate
```

### 3. Install dependencies
```powershell
pip install -r requirements.txt
```

### 4. Install Playwright browsers
```powershell
playwright install chromium
```

### 5. Create .env file
```powershell
cp .env.example .env
```

Edit `.env` and update:
- `SECRET_KEY` - Generate a secure random key
- `JWT_SECRET_KEY` - Generate a secure random key
- Database credentials (if not using Docker)

### 6. Start infrastructure with Docker Compose
```powershell
cd ..
docker-compose up -d postgres redis
```

This starts:
- PostgreSQL on port 5432
- Redis on port 6379

### 7. Initialize database
```powershell
cd backend
python init_db.py
```

### 8. Run FastAPI server
```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API will be available at: http://localhost:8000
API Docs: http://localhost:8000/docs

### 9. Run Celery worker (in new terminal)
```powershell
cd backend
.\venv\Scripts\Activate
celery -A app.celery_worker.celery_app worker --loglevel=info --pool=solo
```

Note: Use `--pool=solo` on Windows

### 10. Run Celery Beat (optional - for scheduled tasks)
```powershell
celery -A app.celery_worker.celery_app beat --loglevel=info
```

### 11. Run Flower (optional - Celery monitoring)
```powershell
celery -A app.celery_worker.celery_app flower --port=5555
```

Flower UI: http://localhost:5555

---

## Frontend Setup

### 1. Navigate to frontend directory
```powershell
cd frontend
```

### 2. Install dependencies
```powershell
npm install
```

### 3. Create .env.local file
```powershell
cp .env.local.example .env.local
```

### 4. Run development server
```powershell
npm run dev
```

Frontend will be available at: http://localhost:3000

---

## Using Docker Compose (All Services)

### Start all services
```powershell
docker-compose up -d
```

This starts:
- PostgreSQL
- Redis
- FastAPI Backend
- Celery Worker
- Celery Beat
- Flower

### Check logs
```powershell
docker-compose logs -f
```

### Stop all services
```powershell
docker-compose down
```

### Rebuild after code changes
```powershell
docker-compose up -d --build
```

---

## Testing the Application

### 1. Register a new user
```powershell
curl -X POST http://localhost:8000/api/v1/auth/register `
  -H "Content-Type: application/json" `
  -d '{
    "name": "Test User",
    "email": "test@example.com",
    "password": "password123"
  }'
```

### 2. Login
```powershell
curl -X POST http://localhost:8000/api/v1/auth/login `
  -H "Content-Type: application/x-www-form-urlencoded" `
  -d "username=test@example.com&password=password123"
```

Save the `access_token` from the response.

### 3. Create a scraping job
```powershell
curl -X POST http://localhost:8000/api/v1/jobs/ `
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" `
  -H "Content-Type: application/json" `
  -d '{
    "keyword": "restaurants",
    "state": "California",
    "district": "San Francisco",
    "search_type": "quick"
  }'
```

### 4. Check job status
```powershell
curl http://localhost:8000/api/v1/jobs/1 `
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 5. Export results
```powershell
curl http://localhost:8000/api/v1/export/1/csv `
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" `
  -o export.csv
```

---

## Database Access

### Connect to PostgreSQL
```powershell
psql -h localhost -U scraper_user -d maps_scraper
```

Password: `scraper_password_dev`

### View tables
```sql
\dt
```

### View users
```sql
SELECT * FROM users;
```

### View jobs
```sql
SELECT id, keyword, status, records_count FROM jobs;
```

---

## Redis Access

### Connect to Redis
```powershell
docker exec -it maps_scraper_redis redis-cli
```

### View queues
```
KEYS *
```

### View queue length
```
LLEN celery
```

---

## Troubleshooting

### Backend issues

**Import errors:**
```powershell
pip install -r requirements.txt --force-reinstall
```

**Database connection errors:**
- Check if PostgreSQL is running: `docker ps`
- Verify DATABASE_URL in .env

**Celery worker not processing:**
- Check Redis is running
- Verify CELERY_BROKER_URL in .env
- Check worker logs

### Frontend issues

**Module not found errors:**
```powershell
rm -rf node_modules
npm install
```

**API connection errors:**
- Verify NEXT_PUBLIC_API_URL in .env.local
- Check if backend is running on port 8000

### Playwright issues

**Browser not found:**
```powershell
playwright install chromium
```

**On Docker:**
Rebuild the Docker image:
```powershell
docker-compose up -d --build backend worker
```

---

## Next Steps

### Phase 1 Remaining Tasks:
- ✅ Authentication system
- ✅ Quick search
- ✅ CSV export
- ✅ Job queue
- ⏳ Frontend UI components (login, dashboard)
- ⏳ Google OAuth integration
- ⏳ OTP login

### Phase 2 Preview:
- Browser pool architecture
- Proxy rotation
- Bulk search
- Category search
- Excel export
- Progress tracking

---

## Security Notes

⚠️ **Important for Production:**

1. Change all default passwords and secrets
2. Use environment-specific .env files
3. Enable HTTPS
4. Set up proper firewall rules
5. Use managed databases (AWS RDS)
6. Enable rate limiting
7. Set up monitoring and logging
8. Regular security audits

---

## Support

For issues or questions:
1. Check logs: `docker-compose logs -f`
2. Review API docs: http://localhost:8000/docs
3. Check Celery tasks: http://localhost:5555
