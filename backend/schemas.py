from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class ContractorBase(BaseModel):
    name: str
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None
    rating: Optional[float] = None
    review_count: Optional[int] = None
    years_in_business: Optional[int] = None
    certifications: Optional[List[str]] = None
    services: Optional[List[str]] = None
    coverage_areas: Optional[List[str]] = None
    specialties: Optional[List[str]] = None

class ContractorCreate(ContractorBase):
    pass

class ContractorResponse(ContractorBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class InsightBase(BaseModel):
    contractor_id: int
    category: str
    title: str
    description: str
    details: Optional[str] = None
    confidence_score: float
    actionable: bool = False

class InsightCreate(InsightBase):
    pass

class InsightResponse(InsightBase):
    id: int
    generated_at: datetime

    class Config:
        from_attributes = True

class EvaluationBase(BaseModel):
    insight_id: int
    evaluator_type: str
    score: float
    feedback: Optional[str] = None

class EvaluationCreate(EvaluationBase):
    pass

class EvaluationResponse(EvaluationBase):
    id: int
    evaluated_at: datetime

    class Config:
        from_attributes = True

class StatsResponse(BaseModel):
    total_contractors: int
    average_rating: float
    total_insights: int
    high_confidence_insights: int
    actionable_insights: int
