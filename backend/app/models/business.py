"""
Business model for scraped data.
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class Business(Base):
    """Business model."""
    __tablename__ = "businesses"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False, index=True)
    
    # Basic information
    name = Column(String(255), nullable=False, index=True)
    category = Column(String(255), nullable=True, index=True)
    
    # Contact information
    phone = Column(String(50), nullable=True)
    email = Column(String(255), nullable=True)
    website = Column(String(500), nullable=True)
    
    # Rating and reviews
    rating = Column(Float, nullable=True)
    reviews = Column(Integer, default=0)
    
    # Location
    address = Column(Text, nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    
    # Google Maps data
    google_maps_url = Column(String(500), nullable=True)
    place_id = Column(String(255), nullable=True, index=True)  # Removed unique constraint
    
    # Additional information
    opening_hours = Column(Text, nullable=True)
    photos_count = Column(Integer, default=0)
    owner_claimed = Column(Boolean, default=False)
    
    # Metadata
    scraped_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationship
    job = relationship("Job", back_populates="businesses")
    
    def __repr__(self):
        return f"<Business {self.name}>"
