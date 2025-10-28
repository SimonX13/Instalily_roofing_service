from sqlalchemy import create_engine, Column, Integer, String, Float, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import os

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/sales_insights")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class Contractor(Base):
    __tablename__ = "contractors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    address = Column(Text)
    phone = Column(String)
    email = Column(String)
    website = Column(String)
    rating = Column(Float)
    review_count = Column(Integer)
    years_in_business = Column(Integer)
    certifications = Column(Text)  # JSON string
    services = Column(Text)  # JSON string
    coverage_areas = Column(Text)  # JSON string
    specialties = Column(Text)  # JSON string
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    insights = relationship("Insight", back_populates="contractor")

class Insight(Base):
    __tablename__ = "insights"

    id = Column(Integer, primary_key=True, index=True)
    contractor_id = Column(Integer, ForeignKey("contractors.id"))
    category = Column(String, index=True)
    title = Column(String)
    description = Column(Text)
    details = Column(Text)
    confidence_score = Column(Float)
    actionable = Column(Boolean, default=False)
    generated_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    contractor = relationship("Contractor", back_populates="insights")
    evaluations = relationship("Evaluation", back_populates="insight")

class Evaluation(Base):
    __tablename__ = "evaluations"

    id = Column(Integer, primary_key=True, index=True)
    insight_id = Column(Integer, ForeignKey("insights.id"))
    evaluator_type = Column(String)  # 'accuracy', 'relevance', 'quality'
    score = Column(Float)
    feedback = Column(Text)
    evaluated_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    insight = relationship("Insight", back_populates="evaluations")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
