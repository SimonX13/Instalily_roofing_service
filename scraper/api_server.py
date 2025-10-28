import json
import os
import psycopg2
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from typing import Optional, Dict, Any, List

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Contractor Insights API",
    description="API for contractor insights and evaluation data",
    version="1.0.0"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db_connection():
    """Get PostgreSQL database connection"""
    HOST = os.getenv("SUPABASE_PG_HOST")
    PORT = os.getenv("SUPABASE_PG_PORT")
    DBNAME = os.getenv("SUPABASE_PG_DB")
    USER = os.getenv("SUPABASE_PG_USER")
    PASSWORD = os.getenv("SUPABASE_PG_PASSWORD")
    
    try:
        connection = psycopg2.connect(
            host=HOST,
            port=PORT,
            dbname=DBNAME,
            user=USER,
            password=PASSWORD,
            sslmode="require"
        )
        return connection
    except Exception as e:
        print(f"❌ Failed to connect to database: {e}")
        return None

def get_latest_insights() -> Optional[Dict[str, Any]]:
    """Get the most recent insights from database"""
    connection = get_db_connection()
    if not connection:
        return None
    
    cursor = connection.cursor()
    
    try:
        cursor.execute("""
            SELECT insights_data, generated_at 
            FROM insights 
            ORDER BY generated_at DESC 
            LIMIT 1
        """)
        result = cursor.fetchone()
        
        if result:
            insights_data, generated_at = result
            print(f"📊 Retrieved latest insights from {generated_at}")
            return insights_data
        else:
            print("❌ No insights found in database")
            return None
            
    except Exception as e:
        print(f"❌ Error retrieving insights: {e}")
        return None
    finally:
        cursor.close()
        connection.close()

def get_contractor_evaluation(contractor_name: str) -> Optional[Dict[str, Any]]:
    """Get evaluation for a specific contractor"""
    connection = get_db_connection()
    if not connection:
        return None
    
    cursor = connection.cursor()
    
    try:
        cursor.execute("""
            SELECT evaluation_data, evaluated_at 
            FROM evaluations 
            WHERE contractor_name = %s
            ORDER BY evaluated_at DESC 
            LIMIT 1
        """, (contractor_name,))
        result = cursor.fetchone()
        
        if result:
            evaluation_data, evaluated_at = result
            print(f"📊 Retrieved evaluation for {contractor_name} from {evaluated_at}")
            return evaluation_data
        else:
            print(f"❌ No evaluation found for contractor: {contractor_name}")
            return None
            
    except Exception as e:
        print(f"❌ Error retrieving evaluation for {contractor_name}: {e}")
        return None
    finally:
        cursor.close()
        connection.close()

def get_all_contractor_evaluations() -> List[Dict[str, Any]]:
    """Get all contractor evaluations"""
    connection = get_db_connection()
    if not connection:
        return []
    
    cursor = connection.cursor()
    
    try:
        cursor.execute("""
            SELECT contractor_name, evaluation_data, evaluated_at 
            FROM evaluations 
            ORDER BY contractor_name, evaluated_at DESC
        """)
        results = cursor.fetchall()
        
        evaluations = []
        for row in results:
            contractor_name, evaluation_data, evaluated_at = row
            evaluation_data['contractor_name'] = contractor_name
            evaluation_data['evaluated_at'] = evaluated_at.isoformat()
            evaluations.append(evaluation_data)
        
        print(f"📊 Retrieved {len(evaluations)} contractor evaluations")
        return evaluations
        
    except Exception as e:
        print(f"❌ Error retrieving contractor evaluations: {e}")
        return []
    finally:
        cursor.close()
        connection.close()

def get_latest_evaluation() -> Optional[Dict[str, Any]]:
    """Get the most recent evaluation from database (for backward compatibility)"""
    connection = get_db_connection()
    if not connection:
        return None
    
    cursor = connection.cursor()
    
    try:
        cursor.execute("""
            SELECT evaluation_data, evaluated_at 
            FROM evaluations 
            ORDER BY evaluated_at DESC 
            LIMIT 1
        """)
        result = cursor.fetchone()
        
        if result:
            evaluation_data, evaluated_at = result
            print(f"📊 Retrieved latest evaluation from {evaluated_at}")
            return evaluation_data
        else:
            print("❌ No evaluation found in database")
            return None
            
    except Exception as e:
        print(f"❌ Error retrieving evaluation: {e}")
        return None
    finally:
        cursor.close()
        connection.close()

@app.get("/api/insights")
async def get_insights():
    """API endpoint to get latest insights data"""
    try:
        insights_data = get_latest_insights()
        
        if not insights_data:
            raise HTTPException(
                status_code=404,
                detail={
                    'error': 'No insights data found',
                    'message': 'Please run generate_insights.py first'
                }
            )
        
        return insights_data
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                'error': 'Failed to retrieve insights',
                'message': str(e)
            }
        )

@app.get("/api/evaluation")
async def get_evaluation():
    """API endpoint to get latest evaluation data"""
    try:
        evaluation_data = get_latest_evaluation()
        
        if not evaluation_data:
            raise HTTPException(
                status_code=404,
                detail={
                    'error': 'No evaluation data found',
                    'message': 'Please run evaluation_framework.py first'
                }
            )
        
        return evaluation_data
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                'error': 'Failed to retrieve evaluation',
                'message': str(e)
            }
        )

@app.get("/api/evaluation/{contractor_name}")
async def get_contractor_evaluation_endpoint(contractor_name: str):
    """API endpoint to get evaluation for a specific contractor"""
    try:
        evaluation_data = get_contractor_evaluation(contractor_name)
        
        if not evaluation_data:
            raise HTTPException(
                status_code=404,
                detail={
                    'error': f'No evaluation data found for contractor: {contractor_name}',
                    'message': 'Please run evaluation_framework.py first'
                }
            )
        
        return evaluation_data
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                'error': f'Failed to retrieve evaluation for {contractor_name}',
                'message': str(e)
            }
        )

@app.get("/api/evaluations/all")
async def get_all_evaluations():
    """API endpoint to get all contractor evaluations"""
    try:
        evaluations = get_all_contractor_evaluations()
        
        if not evaluations:
            raise HTTPException(
                status_code=404,
                detail={
                    'error': 'No evaluation data found',
                    'message': 'Please run evaluation_framework.py first'
                }
            )
        
        return {
            'evaluations': evaluations,
            'total_count': len(evaluations)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                'error': 'Failed to retrieve evaluations',
                'message': str(e)
            }
        )

@app.get("/api/insights-with-evaluation")
async def get_insights_with_evaluation():
    """API endpoint to get insights data with evaluation scores"""
    try:
        insights_data = get_latest_insights()
        evaluation_data = get_latest_evaluation()
        
        if not insights_data:
            raise HTTPException(
                status_code=404,
                detail={
                    'error': 'No insights data found',
                    'message': 'Please run generate_insights.py first'
                }
            )
        
        response_data = {
            'insights': insights_data,
            'evaluation': evaluation_data,
            'generated_at': datetime.utcnow().isoformat()
        }
        
        return response_data
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                'error': 'Failed to retrieve data',
                'message': str(e)
            }
        )

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    try:
        connection = get_db_connection()
        if connection:
            connection.close()
            return {
                'status': 'healthy',
                'database': 'connected',
                'timestamp': datetime.utcnow().isoformat()
            }
        else:
            raise HTTPException(
                status_code=500,
                detail={
                    'status': 'unhealthy',
                    'database': 'disconnected',
                    'timestamp': datetime.utcnow().isoformat()
                }
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                'status': 'unhealthy',
                'error': str(e),
                'timestamp': datetime.utcnow().isoformat()
            }
        )

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        'message': 'Contractor Insights API',
        'version': '1.0.0',
        'endpoints': {
            '/api/insights': 'Get latest insights data',
            '/api/evaluation': 'Get latest evaluation data (backward compatibility)',
            '/api/evaluation/{contractor_name}': 'Get evaluation for specific contractor',
            '/api/evaluations/all': 'Get all contractor evaluations',
            '/api/insights-with-evaluation': 'Get insights with evaluation scores',
            '/api/health': 'Health check'
        },
        'timestamp': datetime.utcnow().isoformat()
    }

if __name__ == '__main__':
    import uvicorn
    print("🚀 Starting Contractor Insights API Server")
    print("=" * 50)
    print("Available endpoints:")
    print("- GET /api/insights - Latest insights data")
    print("- GET /api/evaluation - Latest evaluation data (backward compatibility)")
    print("- GET /api/evaluation/{contractor_name} - Evaluation for specific contractor")
    print("- GET /api/evaluations/all - All contractor evaluations")
    print("- GET /api/insights-with-evaluation - Combined data")
    print("- GET /api/health - Health check")
    print("- GET /docs - Interactive API documentation")
    print("=" * 50)
    
    uvicorn.run(app, host="127.0.0.1", port=8000)
