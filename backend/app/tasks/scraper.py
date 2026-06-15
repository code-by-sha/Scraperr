"""
Scraping tasks using Celery.
"""
from celery import Task
from sqlalchemy.orm import Session
from datetime import datetime

from app.celery_worker import celery_app
from app.core.database import SessionLocal
from app.models.job import Job, JobStatus
from app.models.business import Business
from app.models.user import User
from app.scraper.engine import GoogleMapsScraper


class DatabaseTask(Task):
    """Base task with database session."""
    _db: Session = None
    
    @property
    def db(self) -> Session:
        if self._db is None:
            self._db = SessionLocal()
        return self._db
    
    def after_return(self, *args, **kwargs):
        if self._db is not None:
            self._db.close()
            self._db = None


@celery_app.task(bind=True, base=DatabaseTask, name="scrape_google_maps")
def scrape_google_maps(self, job_id: int):
    """
    Scrape Google Maps data for a job.
    
    Args:
        job_id: Job ID to process
    """
    db = self.db
    
    # Get job
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        return {"error": "Job not found"}
    
    # Get user
    user = db.query(User).filter(User.id == job.user_id).first()
    if not user:
        job.status = JobStatus.FAILED
        job.error_message = "User not found"
        db.commit()
        return {"error": "User not found"}
    
    try:
        # Update job status
        job.status = JobStatus.PROCESSING
        job.started_at = datetime.utcnow()
        db.commit()
        
        # Initialize scraper
        scraper = GoogleMapsScraper()
        
        # Build search query
        query = job.keyword
        if job.state:
            query += f" {job.state}"
        if job.district:
            query += f" {job.district}"
        
        # Get max_results from params (default 100)
        max_results = 100
        if job.params and isinstance(job.params, dict):
            max_results = job.params.get('max_results', 100)
        
        print(f"Starting scrape for job {job.id}: query='{query}', max_results={max_results}")
        
        # Scrape data
        businesses_data = scraper.scrape(query, max_results=max_results)
        
        # Save businesses to database (handle duplicates gracefully)
        saved_count = 0
        for business_data in businesses_data:
            try:
                # Use nested transaction (savepoint) for each business
                with db.begin_nested():
                    business = Business(
                        job_id=job.id,
                        name=business_data.get("name"),
                        category=business_data.get("category"),
                        phone=business_data.get("phone"),
                        email=business_data.get("email"),
                        website=business_data.get("website"),
                        rating=business_data.get("rating"),
                        reviews=business_data.get("reviews", 0),
                        address=business_data.get("address"),
                        latitude=business_data.get("latitude"),
                        longitude=business_data.get("longitude"),
                        google_maps_url=business_data.get("google_maps_url"),
                        place_id=business_data.get("place_id"),
                        opening_hours=business_data.get("opening_hours"),
                        photos_count=business_data.get("photos_count", 0),
                        owner_claimed=business_data.get("owner_claimed", False)
                    )
                    db.add(business)
                    db.flush()  # Flush within savepoint
                saved_count += 1
            except Exception as e:
                # Savepoint automatically rolls back only this business
                print(f"Skipping business (duplicate or invalid): {business_data.get('name')} - {str(e)[:100]}")
                continue
        
        # Update job
        job.status = JobStatus.COMPLETED
        job.progress = 100.0
        job.records_count = saved_count
        job.completed_at = datetime.utcnow()
        job.queries_completed = 1
        
        # Deduct credits (1 credit = 100 listings)
        credits_used = max(1, saved_count // 100)
        user.credits = max(0, user.credits - credits_used)
        
        db.commit()
        
        return {
            "status": "completed",
            "records": saved_count,
            "job_id": job.id
        }
        
    except Exception as e:
        # Handle errors
        db.rollback()
        job.status = JobStatus.FAILED
        job.error_message = str(e)[:500]
        job.completed_at = datetime.utcnow()
        db.commit()
        
        return {
            "status": "failed",
            "error": str(e),
            "job_id": job.id
        }
    finally:
        scraper.close()
