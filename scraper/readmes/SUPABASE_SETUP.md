# Supabase Integration Setup

## 1. Install Dependencies
```bash
pip install -r requirements.txt
```

## 2. Get Supabase Credentials
1. Go to [Supabase Dashboard](https://supabase.com/dashboard)
2. Create a new project or select existing project
3. Go to Settings → API
4. Copy your:
   - **Project URL** (SUPABASE_URL)
   - **Anon/Public Key** (SUPABASE_ANON_KEY)

## 3. Set Environment Variables
Create a `.env` file in the scraper folder:
```bash
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_ANON_KEY=your-anon-key-here
```

## 4. Run the Script
```bash
python insert_to_supabase.py
```

## What the Script Does:
1. **Creates contractors table** with proper schema
2. **Reads contractors.json** from data folder
3. **Inserts all contractors** into Supabase PostgreSQL database

## Table Schema:
```sql
CREATE TABLE contractors (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255),
    address TEXT,
    rating DECIMAL(3,2),
    rating_count INTEGER,
    about TEXT,
    details TEXT,
    url TEXT,
    scraped_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

## Troubleshooting:
- Make sure your `.env` file is in the scraper folder
- Check that contractors.json exists in data folder
- Verify Supabase credentials are correct
- Check Supabase dashboard for any errors
