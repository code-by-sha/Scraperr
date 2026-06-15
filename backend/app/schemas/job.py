"""
Job schemas.
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

from app.models.job import JobStatus, SearchType


class JobCreate(BaseModel):
    """Schema for creating a job."""
    keyword: str = Field(..., min_length=2, max_length=255)
    state: Optional[str] = Field(None, max_length=100)
    district: Optional[str] = Field(None, max_length=100)
    search_type: SearchType = SearchType.QUICK
    params: Optional[Dict[str, Any]] = None


class JobResponse(BaseModel):
    """Schema for job response."""
    id: int
    user_id: int
    keyword: str
    state: Optional[str]
    district: Optional[str]
    search_type: SearchType
    status: JobStatus
    progress: float
    records_count: int
    queries_generated: int
    queries_completed: int
    export_url: Optional[str]
    error_message: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]
    completed_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class JobListResponse(BaseModel):
    """Schema for job list response."""
    total: int
    jobs: List[JobResponse]


class BusinessResponse(BaseModel):
    """Schema for business response."""
    id: int
    job_id: int
    name: str
    category: Optional[str]
    phone: Optional[str]
    email: Optional[str]
    website: Optional[str]
    rating: Optional[float]
    reviews: int
    address: Optional[str]
    latitude: Optional[float]
    longitude: Optional[float]
    google_maps_url: Optional[str]
    opening_hours: Optional[str]
    photos_count: int
    owner_claimed: bool
    scraped_at: datetime
    
    class Config:
        from_attributes = True
