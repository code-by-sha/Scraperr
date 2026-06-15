"""
Export endpoint for downloading scraped data.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse, Response, JSONResponse
from sqlalchemy.orm import Session
import io
import json

from app.core.database import get_db
from app.models.user import User
from app.models.job import Job, JobStatus
from app.api.v1.endpoints.auth import get_current_user
from app.utils.exporter import DataExporter

router = APIRouter()


@router.get("/{job_id}/csv")
async def export_csv(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Export job results as CSV."""
    # Verify job ownership and status
    job = db.query(Job).filter(
        Job.id == job_id,
        Job.user_id == current_user.id
    ).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    if job.status != JobStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job is not completed yet"
        )
    
    # Get businesses
    businesses = job.businesses
    
    if not businesses:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No data to export"
        )
    
    # Generate CSV
    csv_data = DataExporter.to_csv(businesses)
    
    # Return as downloadable file
    return StreamingResponse(
        io.StringIO(csv_data),
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=export_job_{job_id}.csv"
        }
    )


@router.get("/{job_id}/excel")
async def export_excel(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Export job results as Excel."""
    # Verify job ownership and status
    job = db.query(Job).filter(
        Job.id == job_id,
        Job.user_id == current_user.id
    ).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    if job.status != JobStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job is not completed yet"
        )
    
    # Get businesses
    businesses = job.businesses
    
    if not businesses:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No data to export"
        )
    
    # Generate Excel
    excel_data = DataExporter.to_excel(businesses)
    
    # Return as downloadable file
    return Response(
        content=excel_data,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f"attachment; filename=export_job_{job_id}.xlsx"
        }
    )


@router.get("/{job_id}/json")
async def export_json(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Export job results as JSON."""
    # Verify job ownership and status
    job = db.query(Job).filter(
        Job.id == job_id,
        Job.user_id == current_user.id
    ).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    if job.status != JobStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job is not completed yet"
        )
    
    # Get businesses
    businesses = job.businesses
    
    if not businesses:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No data to export"
        )
    
    # Generate JSON
    json_data = DataExporter.to_json(businesses)
    json_string = json.dumps(json_data, indent=2)
    
    # Return as downloadable file
    return StreamingResponse(
        io.StringIO(json_string),
        media_type="application/json",
        headers={
            "Content-Disposition": f"attachment; filename=export_job_{job_id}.json"
        }
    )
