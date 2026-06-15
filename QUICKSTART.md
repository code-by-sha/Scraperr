# Quick Setup Guide

## Choose Your Setup Method

### Option 1: With Docker (Recommended for Production-like Environment)

**Requirements:**
- Docker Desktop for Windows
- Node.js 20+
- Python 3.12+

**Steps:**
1. Install Docker Desktop from https://www.docker.com/products/docker-desktop/
2. Restart your computer
3. Run: `.\quick-start.ps1`

**Advantages:**
- PostgreSQL and Redis running in containers
- Production-like environment
- Easy to reset/clean up
- All services managed together

---

### Option 2: Without Docker (Simpler for Development)

**Requirements:**
- Node.js 20+
- Python 3.12+
- (Optional) Redis or Memurai

**Steps:**
1. Run: `.\setup-no-docker.ps1`
2. Follow the on-screen instructions

**Advantages:**
- No Docker installation needed
- Uses SQLite (simpler database)
- Lighter on system resources
- Faster startup

**Note:** Without Redis, background scraping jobs won't process automatically. The API will work, but you'll need to install Redis separately for full functionality.

---

## Installing Redis for Windows (Optional but Recommended)

### Option A: Memurai (Native Windows Redis)
1. Download from: https://www.memurai.com/get-memurai
2. Install and start the service
3. Redis will run on `localhost:6379`

### Option B: WSL (Windows Subsystem for Linux)
1. Install WSL: `wsl --install`
2. Install Redis in WSL: `sudo apt-get install redis-server`
3. Start Redis: `redis-server`

### Option C: Skip Redis (Development Only)
- The backend API will work
- Scraping jobs won't process in the background
- You can still test the API endpoints

---

## After Setup

### Start the Application

**Terminal 1 - Backend:**
```powershell
cd backend
.\venv\Scripts\Activate
uvicorn app.main:app --reload
```

**Terminal 2 - Worker (if Redis is available):**
```powershell
cd backend
.\venv\Scripts\Activate
celery -A app.celery_worker.celery_app worker --loglevel=info --pool=solo
```

**Terminal 3 - Frontend:**
```powershell
cd frontend
npm run dev
```

### Access the Application

- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Documentation:** http://localhost:8000/docs
- **Flower (Celery Monitor):** http://localhost:5555 (if running)

---

## Testing the API

1. Open http://localhost:8000/docs
2. Try the `/api/v1/auth/register` endpoint:
   ```json
   {
     "name": "Test User",
     "email": "test@example.com",
     "password": "password123"
   }
   ```
3. Login with `/api/v1/auth/login`
4. Use the token to create scraping jobs

---

## Troubleshooting

### "Docker is not installed"
- Use `.\setup-no-docker.ps1` instead
- Or install Docker Desktop

### "Module not found" errors
```powershell
# Backend
cd backend
.\venv\Scripts\Activate
pip install -r requirements.txt --force-reinstall

# Frontend
cd frontend
rm -rf node_modules
npm install
```

### "Database connection error"
- Check if PostgreSQL/SQLite is accessible
- Verify DATABASE_URL in `.env`
- Try recreating the database: `python init_db.py`

### "Redis connection error"
- Install Redis or Memurai
- Or comment out Celery worker commands
- The API will still work without Redis

### Port already in use
```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill the process (replace PID with actual number)
taskkill /PID <PID> /F
```

---

## Next Steps

1. **Complete Setup** - Get all services running
2. **Test API** - Use the Swagger docs at /docs
3. **Build Frontend** - Add authentication and dashboard UI
4. **Add Features** - Implement Phase 2 features

See [SETUP.md](SETUP.md) for detailed documentation.
