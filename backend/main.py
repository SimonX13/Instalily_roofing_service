from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import os
from dotenv import load_dotenv

from .database import get_db, engine
from .models import Base, Contractor, Insight, Evaluation
from .schemas import ContractorResponse, InsightResponse, EvaluationResponse
from .services import ContractorService, InsightService, EvaluationService

# Load environment variables
load_dotenv()

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Sales Insights API",
    description="API for GAF contractor data analysis and insights",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React app
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency injection
contractor_service = ContractorService()
insight_service = InsightService()
evaluation_service = EvaluationService()

@app.get("/")
async def root():
    return {"message": "Sales Insights API", "version": "1.0.0"}

@app.get("/api/contractors", response_model=List[ContractorResponse])
async def get_contractors(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    rating_min: Optional[float] = None,
    db: Session = Depends(get_db)
):
    """Get list of contractors with optional filtering"""
    contractors = await contractor_service.get_contractors(
        db, skip=skip, limit=limit, search=search, rating_min=rating_min
    )
    return contractors

@app.get("/api/contractors/{contractor_id}", response_model=ContractorResponse)
async def get_contractor(contractor_id: int, db: Session = Depends(get_db)):
    """Get specific contractor details"""
    contractor = await contractor_service.get_contractor(db, contractor_id)
    if not contractor:
        raise HTTPException(status_code=404, detail="Contractor not found")
    return contractor

@app.get("/api/insights", response_model=List[InsightResponse])
async def get_insights(
    skip: int = 0,
    limit: int = 50,
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get AI-generated insights"""
    insights = await insight_service.get_insights(
        db, skip=skip, limit=limit, category=category
    )
    return insights

@app.get("/api/insights/{insight_id}", response_model=InsightResponse)
async def get_insight(insight_id: int, db: Session = Depends(get_db)):
    """Get specific insight details"""
    insight = await insight_service.get_insight(db, insight_id)
    if not insight:
        raise HTTPException(status_code=404, detail="Insight not found")
    return insight

@app.post("/api/scrape")
async def trigger_scraping(background_tasks: BackgroundTasks):
    """Trigger scraping job"""
    background_tasks.add_task(scraper_service.scrape_contractors)
    return {"message": "Scraping job started"}

@app.get("/api/evaluation/{insight_id}", response_model=EvaluationResponse)
async def get_evaluation(insight_id: int, db: Session = Depends(get_db)):
    """Get evaluation results for an insight"""
    evaluation = await evaluation_service.get_evaluation(db, insight_id)
    if not evaluation:
        raise HTTPException(status_code=404, detail="Evaluation not found")
    return evaluation

@app.get("/api/stats")
async def get_stats(db: Session = Depends(get_db)):
    """Get dashboard statistics"""
    stats = await contractor_service.get_stats(db)
    return stats

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
