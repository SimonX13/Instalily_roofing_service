# LLM Insights Generator

## Overview
This script uses ChatGPT to analyze contractor data and generate actionable insights for the sales team.

## Setup

### 1. Install Dependencies
```bash
pip install openai==0.28.1
```

### 2. Set Environment Variables
Add to your `.env` file:
```bash
OPENAI_API_KEY=your-openai-api-key-here
```

### 3. Run the Script
```bash
python generate_insights.py
```

## Output Format

The script generates insights in this JSON format for the frontend:

```json
{
  "contractor_summaries": [
    {
      "contractor_name": "ABC Roofing",
      "location": "New York, NY",
      "rating": 4.5,
      "rating_count": 25,
      "rating_comparison": "above average",
      "funding_year": "2018",
      "key_insights": "High-performing contractor with consistent quality ratings"
    }
  ],
  "overall_analysis": {
    "highest_rating": 4.8,
    "lowest_rating": 2.1,
    "average_rating": 3.7,
    "total_contractors": 50,
    "rating_distribution": {
      "excellent_4_5_plus": 15,
      "good_3_5_to_4_4": 20,
      "average_2_5_to_3_4": 10,
      "poor_below_2_5": 5
    },
    "top_performers": [
      {
        "name": "ABC Roofing",
        "rating": 4.8,
        "rating_count": 45,
        "why_top": "Consistently high ratings with large customer base"
      }
    ],
    "opportunities": [
      {
        "contractor_name": "XYZ Roofing",
        "rating": 2.1,
        "opportunity": "Low ratings indicate service issues - potential for improvement partnership"
      }
    ],
    "market_insights": [
      "Most contractors are located in urban areas",
      "Higher-rated contractors tend to have more customer reviews",
      "Funding year correlates with contractor stability"
    ]
  }
}
```

## Features

- **Contractor Summaries**: Individual analysis of each contractor
- **Overall Analysis**: Market-wide statistics and trends
- **Top Performers**: Best-rated contractors with reasons
- **Opportunities**: Contractors needing attention
- **Market Insights**: Key trends and patterns

## Database Storage

Insights are saved to:
- `insights.json` file
- `insights` table in Supabase (JSONB format)

## Frontend Integration

The generated JSON can be directly consumed by your React frontend for:
- Dashboard displays
- Contractor comparisons
- Market analysis charts
- Sales team recommendations
