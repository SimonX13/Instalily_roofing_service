import os
from dotenv import load_dotenv
import psycopg2

# Load environment variables from .env
load_dotenv()

# Connect to Supabase PostgreSQL
conn = psycopg2.connect(
    host=os.getenv("SUPABASE_PG_HOST"),
    port=os.getenv("SUPABASE_PG_PORT"),
    dbname=os.getenv("SUPABASE_PG_DB"),
    user=os.getenv("SUPABASE_PG_USER"),
    password=os.getenv("SUPABASE_PG_PASSWORD"),
    sslmode="require"
)

cur = conn.cursor()
cur.execute("SELECT version();")
print("✅ Connected to Supabase:", cur.fetchone()[0])

cur.close()
conn.close()
