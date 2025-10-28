import os
import json
import asyncio
from typing import List, Dict, Optional
from datetime import datetime
import logging
from dataclasses import dataclass
from sqlalchemy.orm import Session
from openai import AsyncOpenAI
import pandas as pd
from database import get_db, Contractor, Insight
from celery import Celery

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize OpenAI client
client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

@dataclass
class InsightTemplate:
    category: str
    prompt_template: str
    evaluation_criteria: List[str]

class LLMProcessor:
    def __init__(self):
        self.insight_templates = self._load_insight_templates()
        
    def _load_insight_templates(self) -> List[InsightTemplate]:
        """Load predefined insight generation templates"""
        return [
            InsightTemplate(
                category="Market Analysis",
                prompt_template="""
                Analyze the following contractor data and provide market insights:
                
                Contractor: {name}
                Location: {address}
                Rating: {rating}
                Review Count: {review_count}
                Certifications: {certifications}
                Services: {services}
                
                Provide insights on:
                1. Market positioning and competitive advantage
                2. Service quality indicators
                3. Geographic market opportunities
                4. Pricing strategy recommendations
                
                Format your response as structured insights with confidence scores.
                """,
                evaluation_criteria=["accuracy", "relevance", "actionability"]
            ),
            InsightTemplate(
                category="Customer Satisfaction",
                prompt_template="""
                Evaluate customer satisfaction indicators for this contractor:
                
                Contractor: {name}
                Rating: {rating}
                Review Count: {review_count}
                Years in Business: {years_in_business}
                Certifications: {certifications}
                
                Analyze:
                1. Customer satisfaction trends
                2. Review quality indicators
                3. Trust and reliability factors
                4. Customer retention potential
                
                Provide actionable insights for sales teams.
                """,
                evaluation_criteria=["accuracy", "customer_focus", "actionability"]
            ),
            InsightTemplate(
                category="Service Quality",
                prompt_template="""
                Assess service quality and capabilities for this contractor:
                
                Contractor: {name}
                Services: {services}
                Certifications: {certifications}
                Specialties: {specialties}
                Coverage Areas: {coverage_areas}
                
                Evaluate:
                1. Service breadth and depth
                2. Certification value and credibility
                3. Specialization strengths
                4. Market coverage effectiveness
                
                Generate insights for sales strategy.
                """,
                evaluation_criteria=["accuracy", "completeness", "strategic_value"]
            )
        ]
    
    async def generate_insights_for_contractor(self, contractor: Contractor) -> List[Dict]:
        """Generate AI insights for a specific contractor"""
        insights = []
        
        for template in self.insight_templates:
            try:
                # Prepare contractor data for prompt
                contractor_data = {
                    "name": contractor.name,
                    "address": contractor.address or "Not specified",
                    "rating": contractor.rating or "Not rated",
                    "review_count": contractor.review_count or 0,
                    "years_in_business": contractor.years_in_business or "Unknown",
                    "certifications": json.loads(contractor.certifications) if contractor.certifications else [],
                    "services": json.loads(contractor.services) if contractor.services else [],
                    "specialties": json.loads(contractor.specialties) if contractor.specialties else [],
                    "coverage_areas": json.loads(contractor.coverage_areas) if contractor.coverage_areas else []
                }
                
                # Generate insight using OpenAI
                insight = await self._generate_insight_with_llm(template, contractor_data)
                if insight:
                    insights.append(insight)
                    
            except Exception as e:
                logger.error(f"Error generating insight for contractor {contractor.name}: {e}")
                continue
        
        return insights
    
    async def _generate_insight_with_llm(self, template: InsightTemplate, contractor_data: Dict) -> Optional[Dict]:
        """Generate insight using OpenAI API"""
        try:
            # Format the prompt with contractor data
            prompt = template.prompt_template.format(**contractor_data)
            
            # Call OpenAI API
            response = await client.chat.completions.create(
                model=os.getenv("LLM_MODEL", "gpt-4"),
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert sales analyst specializing in roofing contractor insights. Provide structured, actionable insights with confidence scores."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=int(os.getenv("MAX_TOKENS", "2000")),
                temperature=float(os.getenv("TEMPERATURE", "0.3"))
            )
            
            # Parse response
            content = response.choices[0].message.content
            
            # Extract structured data from response
            insight_data = self._parse_llm_response(content, template)
            
            return {
                "contractor_id": contractor_data.get("id"),
                "category": template.category,
                "title": insight_data.get("title", f"{template.category} Analysis"),
                "description": insight_data.get("description", content[:500]),
                "details": content,
                "confidence_score": insight_data.get("confidence_score", 0.7),
                "actionable": insight_data.get("actionable", True),
                "generated_at": datetime.utcnow()
            }
            
        except Exception as e:
            logger.error(f"Error calling OpenAI API: {e}")
            return None
    
    def _parse_llm_response(self, response: str, template: InsightTemplate) -> Dict:
        """Parse LLM response to extract structured data"""
        try:
            # Try to extract JSON from response
            if "```json" in response:
                json_start = response.find("```json") + 7
                json_end = response.find("```", json_start)
                json_str = response[json_start:json_end].strip()
                return json.loads(json_str)
            
            # Fallback: extract key information using text parsing
            lines = response.split('\n')
            parsed_data = {
                "title": "",
                "description": "",
                "confidence_score": 0.7,
                "actionable": True
            }
            
            for line in lines:
                if "confidence" in line.lower():
                    try:
                        score = float(line.split(":")[1].strip().replace("%", "")) / 100
                        parsed_data["confidence_score"] = score
                    except:
                        pass
                elif "actionable" in line.lower():
                    parsed_data["actionable"] = "yes" in line.lower() or "true" in line.lower()
            
            # Use first meaningful line as title
            for line in lines:
                if line.strip() and not line.startswith("#") and len(line.strip()) < 100:
                    parsed_data["title"] = line.strip()
                    break
            
            # Use first paragraph as description
            paragraphs = response.split('\n\n')
            if paragraphs:
                parsed_data["description"] = paragraphs[0][:200] + "..." if len(paragraphs[0]) > 200 else paragraphs[0]
            
            return parsed_data
            
        except Exception as e:
            logger.error(f"Error parsing LLM response: {e}")
            return {
                "title": f"{template.category} Analysis",
                "description": response[:200] + "..." if len(response) > 200 else response,
                "confidence_score": 0.7,
                "actionable": True
            }
    
    def save_insights_to_database(self, insights: List[Dict]):
        """Save generated insights to database"""
        db = next(get_db())
        
        for insight_data in insights:
            try:
                insight = Insight(**insight_data)
                db.add(insight)
                db.commit()
                logger.info(f"Saved insight: {insight_data['title']}")
                
            except Exception as e:
                logger.error(f"Error saving insight: {e}")
                db.rollback()
        
        db.close()

class BatchProcessor:
    """Process contractors in batches for efficiency"""
    
    def __init__(self):
        self.llm_processor = LLMProcessor()
    
    async def process_contractors_batch(self, batch_size: int = 10):
        """Process contractors in batches"""
        db = next(get_db())
        
        try:
            # Get contractors without insights
            contractors = db.query(Contractor).limit(batch_size).all()
            
            logger.info(f"Processing {len(contractors)} contractors")
            
            for contractor in contractors:
                try:
                    # Generate insights for contractor
                    insights = await self.llm_processor.generate_insights_for_contractor(contractor)
                    
                    # Save insights
                    if insights:
                        self.llm_processor.save_insights_to_database(insights)
                        logger.info(f"Generated {len(insights)} insights for {contractor.name}")
                    
                    # Add delay to respect API limits
                    await asyncio.sleep(1)
                    
                except Exception as e:
                    logger.error(f"Error processing contractor {contractor.name}: {e}")
                    continue
            
        finally:
            db.close()

# Celery task for background processing
celery_app = Celery('llm_processor', broker='redis://localhost:6379')

@celery_app.task
def process_contractors_task(batch_size: int = 10):
    """Celery task for processing contractors"""
    processor = BatchProcessor()
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    result = loop.run_until_complete(processor.process_contractors_batch(batch_size))
    loop.close()
    return result

if __name__ == "__main__":
    # Run processing job directly
    processor = BatchProcessor()
    result = asyncio.run(processor.process_contractors_batch())
    print(f"Processing result: {result}")
