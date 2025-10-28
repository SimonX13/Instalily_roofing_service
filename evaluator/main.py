import os
import json
import asyncio
from typing import List, Dict, Optional, Tuple
from datetime import datetime
import logging
from dataclasses import dataclass
from sqlalchemy.orm import Session
from openai import AsyncOpenAI
import pandas as pd
from database import get_db, Insight, Evaluation, Contractor
from celery import Celery

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize OpenAI client
client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

@dataclass
class EvaluationCriteria:
    name: str
    description: str
    prompt_template: str
    weight: float

class InsightEvaluator:
    def __init__(self):
        self.evaluation_criteria = self._load_evaluation_criteria()
        
    def _load_evaluation_criteria(self) -> List[EvaluationCriteria]:
        """Load evaluation criteria for different aspects of insights"""
        return [
            EvaluationCriteria(
                name="accuracy",
                description="Factual accuracy and correctness of the insight",
                prompt_template="""
                Evaluate the factual accuracy of this insight based on the contractor data:
                
                Contractor Data:
                - Name: {contractor_name}
                - Rating: {rating}
                - Review Count: {review_count}
                - Certifications: {certifications}
                - Services: {services}
                
                Insight:
                Category: {category}
                Title: {title}
                Description: {description}
                
                Rate the accuracy from 0-1 based on:
                1. Consistency with provided data
                2. Logical reasoning
                3. Factual correctness
                4. Absence of contradictions
                
                Provide a score and brief explanation.
                """,
                weight=0.3
            ),
            EvaluationCriteria(
                name="relevance",
                description="Relevance to sales team needs and business objectives",
                prompt_template="""
                Evaluate the relevance of this insight for sales teams:
                
                Insight:
                Category: {category}
                Title: {title}
                Description: {description}
                
                Rate relevance from 0-1 based on:
                1. Sales strategy value
                2. Competitive intelligence
                3. Customer targeting potential
                4. Revenue opportunity identification
                5. Market positioning insights
                
                Provide a score and brief explanation.
                """,
                weight=0.25
            ),
            EvaluationCriteria(
                name="actionability",
                description="How actionable and implementable the insight is",
                prompt_template="""
                Evaluate the actionability of this insight:
                
                Insight:
                Category: {category}
                Title: {title}
                Description: {description}
                
                Rate actionability from 0-1 based on:
                1. Clear next steps
                2. Specific recommendations
                3. Measurable outcomes
                4. Implementation feasibility
                5. Resource requirements clarity
                
                Provide a score and brief explanation.
                """,
                weight=0.25
            ),
            EvaluationCriteria(
                name="completeness",
                description="Completeness and depth of the insight",
                prompt_template="""
                Evaluate the completeness of this insight:
                
                Insight:
                Category: {category}
                Title: {title}
                Description: {description}
                Details: {details}
                
                Rate completeness from 0-1 based on:
                1. Comprehensive analysis
                2. Multiple perspectives considered
                3. Supporting evidence provided
                4. Context and background included
                5. Limitations acknowledged
                
                Provide a score and brief explanation.
                """,
                weight=0.2
            )
        ]
    
    async def evaluate_insight(self, insight: Insight, contractor: Contractor) -> Dict[str, float]:
        """Evaluate a single insight across all criteria"""
        evaluations = {}
        
        for criteria in self.evaluation_criteria:
            try:
                score = await self._evaluate_criteria(insight, contractor, criteria)
                evaluations[criteria.name] = score
                
            except Exception as e:
                logger.error(f"Error evaluating {criteria.name} for insight {insight.id}: {e}")
                evaluations[criteria.name] = 0.5  # Default neutral score
        
        return evaluations
    
    async def _evaluate_criteria(self, insight: Insight, contractor: Contractor, criteria: EvaluationCriteria) -> float:
        """Evaluate insight against specific criteria using LLM"""
        try:
            # Prepare data for evaluation
            contractor_data = {
                "contractor_name": contractor.name,
                "rating": contractor.rating or "Not rated",
                "review_count": contractor.review_count or 0,
                "certifications": json.loads(contractor.certifications) if contractor.certifications else [],
                "services": json.loads(contractor.services) if contractor.services else []
            }
            
            insight_data = {
                "category": insight.category,
                "title": insight.title,
                "description": insight.description,
                "details": insight.details or ""
            }
            
            # Format the prompt
            prompt = criteria.prompt_template.format(**contractor_data, **insight_data)
            
            # Call OpenAI API for evaluation
            response = await client.chat.completions.create(
                model=os.getenv("LLM_MODEL", "gpt-4"),
                messages=[
                    {
                        "role": "system",
                        "content": f"You are an expert evaluator specializing in {criteria.name} assessment. Provide objective, numerical scores from 0-1 with brief explanations."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=500,
                temperature=0.1  # Low temperature for consistent evaluation
            )
            
            # Parse the score from response
            content = response.choices[0].message.content
            score = self._extract_score_from_response(content)
            
            return score
            
        except Exception as e:
            logger.error(f"Error evaluating {criteria.name}: {e}")
            return 0.5  # Default neutral score
    
    def _extract_score_from_response(self, response: str) -> float:
        """Extract numerical score from LLM response"""
        try:
            # Look for score patterns
            lines = response.split('\n')
            for line in lines:
                if 'score' in line.lower():
                    # Extract number from line
                    import re
                    numbers = re.findall(r'0\.\d+|1\.0|0|1', line)
                    if numbers:
                        return float(numbers[0])
            
            # Fallback: look for any number between 0-1
            import re
            numbers = re.findall(r'0\.\d+|1\.0', response)
            if numbers:
                return float(numbers[0])
            
            # Default score if no number found
            return 0.5
            
        except Exception as e:
            logger.error(f"Error extracting score: {e}")
            return 0.5
    
    def calculate_overall_score(self, evaluations: Dict[str, float]) -> float:
        """Calculate weighted overall score"""
        total_score = 0
        total_weight = 0
        
        for criteria in self.evaluation_criteria:
            if criteria.name in evaluations:
                total_score += evaluations[criteria.name] * criteria.weight
                total_weight += criteria.weight
        
        return total_score / total_weight if total_weight > 0 else 0.5
    
    def save_evaluations_to_database(self, insight_id: int, evaluations: Dict[str, float], overall_score: float):
        """Save evaluation results to database"""
        db = next(get_db())
        
        try:
            # Save individual criteria evaluations
            for criteria_name, score in evaluations.items():
                evaluation = Evaluation(
                    insight_id=insight_id,
                    evaluator_type=criteria_name,
                    score=score,
                    feedback=f"Automated evaluation: {criteria_name} score {score:.2f}",
                    evaluated_at=datetime.utcnow()
                )
                db.add(evaluation)
            
            # Update insight with overall score
            insight = db.query(Insight).filter(Insight.id == insight_id).first()
            if insight:
                insight.confidence_score = overall_score
                insight.updated_at = datetime.utcnow()
            
            db.commit()
            logger.info(f"Saved evaluations for insight {insight_id}, overall score: {overall_score:.2f}")
            
        except Exception as e:
            logger.error(f"Error saving evaluations: {e}")
            db.rollback()
        finally:
            db.close()

class BatchEvaluator:
    """Evaluate insights in batches"""
    
    def __init__(self):
        self.evaluator = InsightEvaluator()
    
    async def evaluate_insights_batch(self, batch_size: int = 10):
        """Evaluate insights in batches"""
        db = next(get_db())
        
        try:
            # Get insights that need evaluation
            insights = db.query(Insight).limit(batch_size).all()
            
            logger.info(f"Evaluating {len(insights)} insights")
            
            for insight in insights:
                try:
                    # Get contractor data
                    contractor = db.query(Contractor).filter(Contractor.id == insight.contractor_id).first()
                    if not contractor:
                        logger.warning(f"Contractor not found for insight {insight.id}")
                        continue
                    
                    # Evaluate insight
                    evaluations = await self.evaluator.evaluate_insight(insight, contractor)
                    overall_score = self.evaluator.calculate_overall_score(evaluations)
                    
                    # Save evaluations
                    self.evaluator.save_evaluations_to_database(insight.id, evaluations, overall_score)
                    
                    logger.info(f"Evaluated insight {insight.id}: {overall_score:.2f}")
                    
                    # Add delay to respect API limits
                    await asyncio.sleep(1)
                    
                except Exception as e:
                    logger.error(f"Error evaluating insight {insight.id}: {e}")
                    continue
            
        finally:
            db.close()

class QualityMonitor:
    """Monitor and report on insight quality trends"""
    
    def __init__(self):
        self.evaluator = InsightEvaluator()
    
    def generate_quality_report(self) -> Dict:
        """Generate quality report for insights"""
        db = next(get_db())
        
        try:
            # Get evaluation statistics
            total_insights = db.query(Insight).count()
            evaluated_insights = db.query(Insight).filter(Insight.confidence_score.isnot(None)).count()
            
            # Get average scores by category
            category_scores = {}
            categories = db.query(Insight.category).distinct().all()
            
            for category_tuple in categories:
                category = category_tuple[0]
                avg_score = db.query(Insight.confidence_score).filter(
                    Insight.category == category,
                    Insight.confidence_score.isnot(None)
                ).all()
                
                if avg_score:
                    category_scores[category] = sum(score[0] for score in avg_score) / len(avg_score)
            
            # Get quality trends
            recent_insights = db.query(Insight).filter(
                Insight.generated_at >= datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
            ).all()
            
            recent_avg_score = sum(insight.confidence_score for insight in recent_insights if insight.confidence_score) / len(recent_insights) if recent_insights else 0
            
            return {
                "total_insights": total_insights,
                "evaluated_insights": evaluated_insights,
                "evaluation_coverage": evaluated_insights / total_insights if total_insights > 0 else 0,
                "category_scores": category_scores,
                "recent_average_score": recent_avg_score,
                "generated_at": datetime.utcnow()
            }
            
        finally:
            db.close()

# Celery task for background evaluation
celery_app = Celery('evaluator', broker='redis://localhost:6379')

@celery_app.task
def evaluate_insights_task(batch_size: int = 10):
    """Celery task for evaluating insights"""
    evaluator = BatchEvaluator()
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    result = loop.run_until_complete(evaluator.evaluate_insights_batch(batch_size))
    loop.close()
    return result

@celery_app.task
def generate_quality_report_task():
    """Celery task for generating quality report"""
    monitor = QualityMonitor()
    report = monitor.generate_quality_report()
    return report

if __name__ == "__main__":
    # Run evaluation job directly
    evaluator = BatchEvaluator()
    result = asyncio.run(evaluator.evaluate_insights_batch())
    print(f"Evaluation result: {result}")
