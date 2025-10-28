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

def retrieve_contractors():
    """Retrieve contractors from database as JSONB"""
    connection = get_db_connection()
    if not connection:
        return []
    
    cursor = connection.cursor()
    
    try:
        cursor.execute("SELECT contractor_data FROM contractors ORDER BY id")
        results = cursor.fetchall()
        
        contractors = [row[0] for row in results]
        print(f"📊 Retrieved {len(contractors)} contractors from database")
        
        return contractors
        
    except Exception as e:
        print(f"❌ Error retrieving contractors: {e}")
        return []
    finally:
        cursor.close()
        connection.close()

def generate_insights_with_chatgpt(contractors_data):
    """Generate actionable insights using ChatGPT"""
    
    # Set up OpenAI client
    api_key = os.getenv("OPENAI_API_KEY")
    
    if not api_key:
        print("❌ OpenAI API key not found. Please set OPENAI_API_KEY in your .env file")
        return None
    
    client = openai.OpenAI(api_key=api_key)
    
    # Create the prompt with context
    prompt = f"""
You are a business analyst providing actionable insights for a sales team analyzing roofing contractors. 

CONTEXT DATA:
{json.dumps(contractors_data, indent=2)}

REQUIREMENTS:
Please analyze this contractor data and provide insights in the following JSON format:

{{
  "contractor_summaries": [
    {{
      "contractor_name": "string",
      "location": "string", 
      "rating": "number",
      "rating_count": "number",
      "rating_comparison": "above/below/average compared to overall average",
      "funding_year": "extracted from about/details or 'unknown' if not found",
      "key_insights": "string - actionable insights for sales team"
    }}
  ],
  "overall_analysis": {{
    "highest_rating": "number",
    "lowest_rating": "number", 
    "average_rating": "number",
    "total_contractors": "number",
    "rating_distribution": {{
      "excellent_4_5_plus": "count",
      "good_3_5_to_4_4": "count", 
      "average_2_5_to_3_4": "count",
      "poor_below_2_5": "count"
    }},
    "top_performers": [
      {{
        "name": "string",
        "rating": "number",
        "rating_count": "number",
        "why_top": "string"
      }}
    ],
    "opportunities": [
      {{
        "contractor_name": "string", 
        "rating": "number",
        "opportunity": "string - why this contractor needs attention"
      }}
    ],
    "market_insights": [
      "string - key market trends and opportunities"
    ]
  }}
}}

INSTRUCTIONS:
1. Extract funding year from about/details text if mentioned
2. Calculate overall statistics accurately
3. Provide actionable insights for sales team
4. Focus on business opportunities and contractor performance
5. Be specific and data-driven in your analysis
6. Return ONLY valid JSON, no additional text
"""

    try:
        print("🤖 Generating insights with ChatGPT...")
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a business analyst expert at providing actionable insights from contractor data. Always respond with valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=4000,
            temperature=0.3
        )
        
        insights_text = response.choices[0].message.content.strip()
        
        # Parse JSON response
        insights = json.loads(insights_text)
        
        print("✅ Successfully generated insights with ChatGPT")
        return insights
        
    except json.JSONDecodeError as e:
        print(f"❌ Error parsing ChatGPT response as JSON: {e}")
        print(f"Raw response: {insights_text}")
        return None
    except Exception as e:
        print(f"❌ Error calling ChatGPT API: {e}")
        return None

def save_insights_to_file(insights, filename="insights.json"):
    """Save insights to JSON file"""
    try:
        with open(filename, "w") as f:
            json.dump(insights, f, indent=2)
        print(f"💾 Insights saved to {filename}")
    except Exception as e:
        print(f"❌ Error saving insights: {e}")

def save_insights_to_database(insights):
    """Save insights to database"""
    connection = get_db_connection()
    if not connection:
        return
    
    cursor = connection.cursor()
    
    try:
        # Create insights table if it doesn't exist
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS insights (
            id SERIAL PRIMARY KEY,
            insights_data JSONB,
            generated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
        );
        """
        cursor.execute(create_table_sql)
        
        # Insert insights
        insert_sql = """
        INSERT INTO insights (insights_data)
        VALUES (%s)
        """
        cursor.execute(insert_sql, (json.dumps(insights),))
        
        connection.commit()
        print("✅ Insights saved to database")
        
    except Exception as e:
        print(f"❌ Error saving insights to database: {e}")
        connection.rollback()
    finally:
        cursor.close()
        connection.close()

def main():
    """Main function to generate insights"""
    print("🚀 LLM Insights Generator")
    print("=" * 50)
    
    # Retrieve contractors from database
    print("1. Retrieving contractors from database...")
    contractors = retrieve_contractors()
    
    if not contractors:
        print("❌ No contractors found. Please run the scraper first.")
        return
    
    # Generate insights with ChatGPT
    print(f"\n2. Generating insights for {len(contractors)} contractors...")
    insights = generate_insights_with_chatgpt(contractors)
    
    if not insights:
        print("❌ Failed to generate insights")
        return
    
    # Save insights
    print("\n3. Saving insights...")
    save_insights_to_file(insights)
    save_insights_to_database(insights)
    
    # Display summary
    print("\n📊 INSIGHTS SUMMARY:")
    print(f"Contractors analyzed: {len(insights.get('contractor_summaries', []))}")
    print(f"Average rating: {insights.get('overall_analysis', {}).get('average_rating', 'N/A')}")
    print(f"Top performers: {len(insights.get('overall_analysis', {}).get('top_performers', []))}")
    print(f"Opportunities identified: {len(insights.get('overall_analysis', {}).get('opportunities', []))}")
    
    print("\n✅ Insights generation completed!")

if __name__ == "__main__":
    main()
