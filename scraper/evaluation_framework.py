import json
import os
import openai
from dotenv import load_dotenv
import psycopg2
from datetime import datetime

# Load environment variables
load_dotenv()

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

def get_latest_insights():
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

def get_contractors_for_evaluation():
    """Get contractors data for evaluation context"""
    connection = get_db_connection()
    if not connection:
        return []
    
    cursor = connection.cursor()
    
    try:
        cursor.execute("SELECT contractor_data FROM contractors ORDER BY id")
        results = cursor.fetchall()
        
        contractors = [row[0] for row in results]
        print(f"📊 Retrieved {len(contractors)} contractors for evaluation context")
        
        return contractors
        
    except Exception as e:
        print(f"❌ Error retrieving contractors: {e}")
        return []
    finally:
        cursor.close()
        connection.close()

def evaluate_contractor_insights_with_gpt4(contractor_name, contractor_data, contractor_insights, contractors_context):
    """Evaluate individual contractor insights quality using GPT-4"""
    
    api_key = os.getenv("OPENAI_API_KEY")
    
    if not api_key:
        print("❌ OpenAI API key not found. Please set OPENAI_API_KEY in your .env file")
        return None
    
    client = openai.OpenAI(api_key=api_key)
    
    # Create evaluation prompt for individual contractor
    prompt = f"""
You are an expert evaluator assessing the quality of business insights generated for a specific roofing contractor.

CONTRACTOR BEING EVALUATED: {contractor_name}

ORIGINAL CONTRACTOR DATA:
{json.dumps(contractor_data, indent=2)}

CONTRACTOR'S INSIGHTS TO EVALUATE:
{json.dumps(contractor_insights, indent=2)}

CONTEXT (other contractors for comparison):
{json.dumps(contractors_context[:3], indent=2)}

EVALUATION CRITERIA:
1. **Clarity**: How clear and understandable are the insights for this contractor?
2. **Relevance**: How relevant are the insights to sales team needs for this contractor?
3. **Accuracy**: How accurate are the statistics and analysis for this contractor?
4. **Usefulness**: How actionable and useful are the recommendations for this contractor?

Please evaluate the insights for this specific contractor and provide a score from 0.0 to 1.0 for each criterion, plus an overall rating and feedback.

Return ONLY this JSON format:
{{
  "contractor_name": "{contractor_name}",
  "clarity_score": 0.91,
  "relevance_score": 0.89,
  "accuracy_score": 0.94,
  "usefulness_score": 0.90,
  "overall_rating": 0.91,
  "feedback": "Accurate summary. Clear structure. Slightly generic tone.",
  "eval_model": "gpt-4o",
  "evaluated_at": "{datetime.utcnow().isoformat()}Z"
}}

INSTRUCTIONS:
- Score each criterion from 0.0 (poor) to 1.0 (excellent)
- Overall rating should be the average of the four scores
- Provide specific, constructive feedback for this contractor
- Focus on actionable improvements
- Return ONLY valid JSON, no additional text
"""

    try:
        print(f"🤖 Evaluating insights for {contractor_name} with GPT-4...")
        
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are an expert evaluator of business insights. Always respond with valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1000,
            temperature=0.2
        )
        
        evaluation_text = response.choices[0].message.content.strip()
        
        # Strip markdown code blocks if present
        if evaluation_text.startswith('```json'):
            evaluation_text = evaluation_text[7:]  # Remove ```json
        if evaluation_text.startswith('```'):
            evaluation_text = evaluation_text[3:]  # Remove ```
        if evaluation_text.endswith('```'):
            evaluation_text = evaluation_text[:-3]  # Remove ```
        evaluation_text = evaluation_text.strip()
        
        # Parse JSON response
        evaluation = json.loads(evaluation_text)
        
        print(f"✅ Successfully evaluated insights for {contractor_name}")
        return evaluation
        
    except json.JSONDecodeError as e:
        print(f"❌ Error parsing evaluation response as JSON for {contractor_name}: {e}")
        print(f"Raw response: {evaluation_text}")
        return None
    except Exception as e:
        print(f"❌ Error calling GPT-4 API for {contractor_name}: {e}")
        return None

def evaluate_all_contractor_insights(insights_data, contractors_data):
    """Evaluate insights for each contractor individually"""
    
    contractor_summaries = insights_data.get('contractor_summaries', [])
    
    if not contractor_summaries:
        print("❌ No contractor summaries found in insights data")
        return []
    
    print(f"📊 Found {len(contractor_summaries)} contractor summaries to evaluate")
    
    evaluations = []
    
    for i, contractor_insights in enumerate(contractor_summaries):
        contractor_name = contractor_insights.get('contractor_name', f'Contractor_{i+1}')
        
        # Find matching contractor data
        contractor_data = None
        for contractor in contractors_data:
            if contractor.get('name') == contractor_name:
                contractor_data = contractor
                break
        
        if not contractor_data:
            print(f"⚠️ No contractor data found for {contractor_name}, using first contractor as context")
            contractor_data = contractors_data[0] if contractors_data else {}
        
        # Evaluate this contractor's insights
        evaluation = evaluate_contractor_insights_with_gpt4(
            contractor_name, 
            contractor_data, 
            contractor_insights, 
            contractors_data
        )
        
        if evaluation:
            evaluations.append(evaluation)
        else:
            print(f"❌ Failed to evaluate {contractor_name}")
    
    return evaluations

def save_evaluations_to_database(evaluations_list):
    """Save multiple evaluation results to database"""
    connection = get_db_connection()
    if not connection:
        return
    
    cursor = connection.cursor()
    
    try:
        # Create evaluations table if it doesn't exist
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS evaluations (
            id SERIAL PRIMARY KEY,
            contractor_name VARCHAR(255),
            evaluation_data JSONB,
            evaluated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
        );
        """
        cursor.execute(create_table_sql)
        
        # Insert each evaluation
        insert_sql = """
        INSERT INTO evaluations (contractor_name, evaluation_data)
        VALUES (%s, %s)
        """
        
        for evaluation in evaluations_list:
            contractor_name = evaluation.get('contractor_name', 'Unknown')
            cursor.execute(insert_sql, (contractor_name, json.dumps(evaluation)))
        
        connection.commit()
        print(f"✅ {len(evaluations_list)} evaluations saved to database")
        
    except Exception as e:
        print(f"❌ Error saving evaluations to database: {e}")
        connection.rollback()
    finally:
        cursor.close()
        connection.close()

def save_evaluations_to_file(evaluations_list, filename="evaluation_results.json"):
    """Save multiple evaluation results to JSON file"""
    try:
        with open(filename, "w") as f:
            json.dump(evaluations_list, f, indent=2)
        print(f"💾 {len(evaluations_list)} evaluations saved to {filename}")
    except Exception as e:
        print(f"❌ Error saving evaluations: {e}")

def get_evaluation_history():
    """Get evaluation history from database"""
    connection = get_db_connection()
    if not connection:
        return []
    
    cursor = connection.cursor()
    
    try:
        cursor.execute("""
            SELECT evaluation_data, evaluated_at 
            FROM evaluations 
            ORDER BY evaluated_at DESC 
            LIMIT 10
        """)
        results = cursor.fetchall()
        
        evaluations = []
        for row in results:
            eval_data, eval_time = row
            eval_data['evaluated_at'] = eval_time.isoformat()
            evaluations.append(eval_data)
        
        print(f"📊 Retrieved {len(evaluations)} evaluation records")
        return evaluations
        
    except Exception as e:
        print(f"❌ Error retrieving evaluation history: {e}")
        return []
    finally:
        cursor.close()
        connection.close()

def main():
    """Main function to run evaluation framework"""
    print("🚀 Individual Contractor Insights Evaluation Framework")
    print("=" * 60)
    
    # Get latest insights
    print("1. Retrieving latest insights...")
    insights_data = get_latest_insights()
    
    if not insights_data:
        print("❌ No insights found. Please run generate_insights.py first.")
        return
    
    # Get contractors for context
    print("\n2. Retrieving contractors for evaluation context...")
    contractors_data = get_contractors_for_evaluation()
    
    if not contractors_data:
        print("❌ No contractors found. Please run the scraper first.")
        return
    
    # Evaluate each contractor's insights individually
    print(f"\n3. Evaluating insights quality for each contractor...")
    evaluations = evaluate_all_contractor_insights(insights_data, contractors_data)
    
    if not evaluations:
        print("❌ Failed to evaluate any contractor insights")
        return
    
    # Save evaluations
    print(f"\n4. Saving {len(evaluations)} evaluation results...")
    save_evaluations_to_file(evaluations)
    save_evaluations_to_database(evaluations)
    
    # Display results summary
    print("\n📊 EVALUATION RESULTS SUMMARY:")
    print(f"Total contractors evaluated: {len(evaluations)}")
    
    if evaluations:
        # Calculate averages
        avg_clarity = sum(e.get('clarity_score', 0) for e in evaluations) / len(evaluations)
        avg_relevance = sum(e.get('relevance_score', 0) for e in evaluations) / len(evaluations)
        avg_accuracy = sum(e.get('accuracy_score', 0) for e in evaluations) / len(evaluations)
        avg_usefulness = sum(e.get('usefulness_score', 0) for e in evaluations) / len(evaluations)
        avg_overall = sum(e.get('overall_rating', 0) for e in evaluations) / len(evaluations)
        
        print(f"Average Clarity Score: {avg_clarity:.2f}")
        print(f"Average Relevance Score: {avg_relevance:.2f}")
        print(f"Average Accuracy Score: {avg_accuracy:.2f}")
        print(f"Average Usefulness Score: {avg_usefulness:.2f}")
        print(f"Average Overall Rating: {avg_overall:.2f}")
        
        print(f"\n📋 Individual Contractor Results:")
        for evaluation in evaluations:
            contractor_name = evaluation.get('contractor_name', 'Unknown')
            overall_rating = evaluation.get('overall_rating', 0)
            print(f"  • {contractor_name}: {overall_rating:.2f}")
    
    print("\n✅ Individual contractor evaluations completed!")

if __name__ == "__main__":
    main()
