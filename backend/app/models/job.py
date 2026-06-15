"""
Job model for scraping tasks.
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SQLEnum, Float, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.core.database import Base


class JobStatus(str, enum.Enum):
    """Job status."""
    PENDING = "pending"
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class SearchType(str, enum.Enum):
    """Search type."""
    QUICK = "quick"
    BULK = "bulk"
    CATEGORY = "category"
    CUSTOM = "custom"


class Job(Base):
    """Job model."""
    __tablename__ = "jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Search parameters
    keyword = Column(String(255), nullable=False)
    state = Column(String(100), nullable=True)
    district = Column(String(100), nullable=True)
    search_type = Column(SQLEnum(SearchType), default=SearchType.QUICK)
    
    # Additional parameters (for bulk/category search)
    params = Column(JSON, nullable=True)
    
    # Status
    status = Column(SQLEnum(JobStatus), default=JobStatus.PENDING, index=True)
    progress = Column(Float, default=0.0)  # 0-100
    
    # Results
    records_count = Column(Integer, default=0)
    queries_generated = Column(Integer, default=1)
    queries_completed = Column(Integer, default=0)
    
    # Error tracking
    error_message = Column(String(500), nullable=True)
    retry_count = Column(Integer, default=0)
    
    # Export
    export_url = Column(String(500), nullable=True)
    export_format = Column(String(10), default="csv")
    
    # Celery task ID
    celery_task_id = Column(String(255), nullable=True, index=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="jobs")
    businesses = relationship("Business", back_populates="job", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Job {self.id}: {self.keyword} - {self.status}>"
