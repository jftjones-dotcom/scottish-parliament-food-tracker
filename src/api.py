"""FastAPI web application"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from loguru import logger
from src.utils.config import get_settings
from src.main import run_daily_scan
from src.db.connection import SessionLocal
from src.db.models import Publication
import os

app = FastAPI(
    title="Scottish Parliament Food Tracker",
    description="API for tracking food-related Scottish Parliament publications",
    version="0.1.0",
)


# Pydantic models
class PublicationResponse(BaseModel):
    """Publication response model"""

    id: str
    title: str
    description: Optional[str]
    source: str
    publication_type: str
    source_url: str
    published_date: datetime
    is_food_related: bool
    confidence_score: Optional[float]
    matched_keywords: Optional[List[str]]

    class Config:
        from_attributes = True


class SummaryResponse(BaseModel):
    """Summary statistics response"""

    total_publications: int
    food_related: int
    avg_confidence: float
    top_keywords: List[tuple]


# Routes
@app.get("/")
def root():
    """Health check endpoint"""
    return {"status": "ok", "message": "Scottish Parliament Food Tracker API"}


@app.get("/api/publications", response_model=List[PublicationResponse])
def get_publications(
    skip: int = 0,
    limit: int = 50,
    food_related_only: bool = True,
    days: int = 7,
):
    """
    Get recent publications.
    
    Args:
        skip: Number of records to skip
        limit: Maximum number of records to return
        food_related_only: Only return food-related publications
        days: Days back to search
        
    Returns:
        List of publications
    """
    try:
        db = SessionLocal()
        query = db.query(Publication)
        
        if food_related_only:
            query = query.filter(Publication.is_food_related == True)
        
        publications = (
            query.order_by(Publication.published_date.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
        
        db.close()
        return publications
        
    except Exception as e:
        logger.error(f"Error fetching publications: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/api/publications/{publication_id}", response_model=PublicationResponse)
def get_publication(publication_id: str):
    """
    Get specific publication details.
    
    Args:
        publication_id: Publication ID
        
    Returns:
        Publication details
    """
    try:
        db = SessionLocal()
        publication = db.query(Publication).filter(Publication.id == publication_id).first()
        db.close()
        
        if not publication:
            raise HTTPException(status_code=404, detail="Publication not found")
        
        return publication
        
    except Exception as e:
        logger.error(f"Error fetching publication: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/api/stats")
def get_statistics(days: int = 7) -> SummaryResponse:
    """
    Get aggregated statistics.
    
    Args:
        days: Days back to analyze
        
    Returns:
        Summary statistics
    """
    try:
        from datetime import datetime, timedelta
        from sqlalchemy import func
        
        db = SessionLocal()
        start_date = datetime.utcnow() - timedelta(days=days)
        
        total = db.query(func.count(Publication.id)).filter(
            Publication.collected_date >= start_date
        ).scalar()
        
        food_related = db.query(func.count(Publication.id)).filter(
            Publication.is_food_related == True,
            Publication.collected_date >= start_date,
        ).scalar()
        
        avg_confidence = db.query(func.avg(Publication.confidence_score)).filter(
            Publication.is_food_related == True,
            Publication.collected_date >= start_date,
        ).scalar() or 0
        
        db.close()
        
        return SummaryResponse(
            total_publications=total,
            food_related=food_related,
            avg_confidence=float(avg_confidence),
            top_keywords=[],
        )
        
    except Exception as e:
        logger.error(f"Error fetching statistics: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.post("/api/scan")
def trigger_scan():
    """
    Trigger manual scan of parliamentary publications.
    
    Returns:
        Status message
    """
    try:
        logger.info("Manual scan triggered via API")
        run_daily_scan()
        return {"status": "success", "message": "Scan completed"}
        
    except Exception as e:
        logger.error(f"Error during manual scan: {e}")
        raise HTTPException(status_code=500, detail="Scan failed")


@app.get("/api/rss")
def get_rss_feed():
    """
    Get RSS feed of food-related publications.
    
    Returns:
        RSS feed
    """
    try:
        if not os.path.exists("data/feed.rss"):
            raise HTTPException(status_code=404, detail="RSS feed not yet generated")
        
        return FileResponse(
            "data/feed.rss",
            media_type="application/rss+xml",
            filename="scottish-parliament-food.rss",
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error serving RSS feed: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


if __name__ == "__main__":
    import uvicorn
    settings = get_settings()
    uvicorn.run(
        app,
        host=settings.api_host,
        port=settings.api_port,
    )
