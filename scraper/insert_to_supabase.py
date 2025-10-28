import json
import psycopg2
from dotenv import load_dotenv
import os
from datetime import datetime

# Load environment variables from .env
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
        print("✅ Database connection successful!")
        return connection
    except Exception as e:
        print(f"❌ Failed to connect to database: {e}")
        return None

def create_contractors_table():
    """Create contractors table in PostgreSQL database"""
    connection = get_db_connection()
    if not connection:
        return
    
    cursor = connection.cursor()
    
    # SQL to create contractors table with JSONB
    create_table_sql = """
    CREATE TABLE IF NOT EXISTS contractors (
        id SERIAL PRIMARY KEY,
        contractor_data JSONB,
        created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
    );
    """
    
    try:
        cursor.execute(create_table_sql)
        connection.commit()
        print("✅ Contractors table created successfully")
    except Exception as e:
        print(f"❌ Error creating table: {e}")
    finally:
        cursor.close()
        connection.close()

def insert_contractors_to_db():
    """Insert contractors from JSON file into PostgreSQL database as JSONB"""
    connection = get_db_connection()
    if not connection:
        return
    
    # Read contractors from JSON file
    json_path = "data/contractors.json"
    if not os.path.exists(json_path):
        print(f"❌ JSON file not found: {json_path}")
        return
    
    with open(json_path, "r") as f:
        contractors = json.load(f)
    
    if not contractors:
        print("❌ No contractors found in JSON file")
        return
    
    print(f"📊 Found {len(contractors)} contractors to insert")
    
    cursor = connection.cursor()
    
    try:
        # Insert entire contractor object as JSONB
        insert_sql = """
        INSERT INTO contractors (contractor_data)
        VALUES (%s)
        """
        
        for contractor in contractors:
            cursor.execute(insert_sql, (json.dumps(contractor),))
        
        connection.commit()
        print(f"✅ Successfully inserted {len(contractors)} contractors into database")
        
    except Exception as e:
        print(f"❌ Error inserting contractors: {e}")
        connection.rollback()
    finally:
        cursor.close()
        connection.close()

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

if __name__ == "__main__":
    print("🚀 PostgreSQL Contractors Insertion Script")
    print("=" * 50)
    
    # Test connection first
    print("1. Testing database connection...")
    connection = get_db_connection()
    if connection:
        cursor = connection.cursor()
        cursor.execute("SELECT NOW();")
        result = cursor.fetchone()
        print(f"✅ Current database time: {result[0]}")
        cursor.close()
        connection.close()
    
    # Create the table
    print("\n2. Creating contractors table...")
    create_contractors_table()
    
    # Insert contractors
    print("\n3. Inserting contractors...")
    insert_contractors_to_db()
    
    print("\n✅ Script completed!")
