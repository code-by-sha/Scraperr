"""
Main API router.
"""
from fastapi import APIRouter

from app.api.v1.endpoints import auth, jobs, users, export

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(jobs.router, prefix="/jobs", tags=["Jobs"])
api_router.include_router(export.router, prefix="/export", tags=["Export"])
