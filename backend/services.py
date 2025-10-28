from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import List, Optional
import json
from .models import Contractor, Insight, Evaluation
from .schemas import ContractorResponse, InsightResponse, EvaluationResponse, StatsResponse

class ContractorService:
    async def get_contractors(
        self, 
        db: Session, 
        skip: int = 0, 
        limit: int = 100,
        search: Optional[str] = None,
        rating_min: Optional[float] = None
    ) -> List[ContractorResponse]:
        query = db.query(Contractor)
        
        if search:
            query = query.filter(
                Contractor.name.ilike(f"%{search}%") |
                Contractor.address.ilike(f"%{search}%")
            )
        
        if rating_min:
            query = query.filter(Contractor.rating >= rating_min)
        
        contractors = query.offset(skip).limit(limit).all()
        return contractors

    async def get_contractor(self, db: Session, contractor_id: int) -> Optional[ContractorResponse]:
        contractor = db.query(Contractor).filter(Contractor.id == contractor_id).first()
        return contractor

    async def get_stats(self, db: Session) -> StatsResponse:
        total_contractors = db.query(Contractor).count()
        avg_rating = db.query(func.avg(Contractor.rating)).scalar() or 0
        total_insights = db.query(Insight).count()
        high_confidence_insights = db.query(Insight).filter(Insight.confidence_score >= 0.8).count()
        actionable_insights = db.query(Insight).filter(Insight.actionable == True).count()
        
        return StatsResponse(
            total_contractors=total_contractors,
            average_rating=round(avg_rating, 2),
            total_insights=total_insights,
            high_confidence_insights=high_confidence_insights,
            actionable_insights=actionable_insights
        )

class InsightService:
    async def get_insights(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 50,
        category: Optional[str] = None
    ) -> List[InsightResponse]:
        query = db.query(Insight)
        
        if category:
            query = query.filter(Insight.category == category)
        
        insights = query.offset(skip).limit(limit).all()
        return insights

    async def get_insight(self, db: Session, insight_id: int) -> Optional[InsightResponse]:
        insight = db.query(Insight).filter(Insight.id == insight_id).first()
        return insight

    async def create_insight(self, db: Session, insight_data: dict) -> InsightResponse:
        insight = Insight(**insight_data)
        db.add(insight)
        db.commit()
        db.refresh(insight)
        return insight

class EvaluationService:
    async def get_evaluation(self, db: Session, insight_id: int) -> Optional[EvaluationResponse]:
        evaluation = db.query(Evaluation).filter(Evaluation.insight_id == insight_id).first()
        return evaluation

    async def create_evaluation(self, db: Session, evaluation_data: dict) -> EvaluationResponse:
        evaluation = Evaluation(**evaluation_data)
        db.add(evaluation)
        db.commit()
        db.refresh(evaluation)
        return evaluation

    async def get_evaluations_by_insight(self, db: Session, insight_id: int) -> List[EvaluationResponse]:
        evaluations = db.query(Evaluation).filter(Evaluation.insight_id == insight_id).all()
        return evaluations
