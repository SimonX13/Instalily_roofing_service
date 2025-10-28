# Sales Insights App - API Documentation

## Overview

The Sales Insights API provides endpoints for managing contractor data, AI-generated insights, and evaluation results.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the API does not require authentication. In production, implement JWT-based authentication.

## Endpoints

### Contractors

#### GET /api/contractors

Retrieve a list of contractors with optional filtering.

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Maximum number of records to return (default: 100)
- `search` (string, optional): Search term for name or address
- `rating_min` (float, optional): Minimum rating filter

**Response:**
```json
[
  {
    "id": 1,
    "name": "ABC Roofing Solutions",
    "address": "123 Main St, Los Angeles, CA 90210",
    "phone": "(555) 123-4567",
    "email": "info@abcroofing.com",
    "website": "https://abcroofing.com",
    "rating": 4.8,
    "review_count": 127,
    "years_in_business": 15,
    "certifications": ["GAF Master Elite", "BBB A+"],
    "services": ["Residential", "Commercial", "Storm Damage"],
    "coverage_areas": ["Los Angeles County", "Orange County"],
    "specialties": ["Tile Roofing", "Metal Roofing"],
    "created_at": "2024-01-15T10:30:00Z",
    "updated_at": "2024-01-15T10:30:00Z"
  }
]
```

#### GET /api/contractors/{contractor_id}

Retrieve details for a specific contractor.

**Path Parameters:**
- `contractor_id` (integer): Unique contractor identifier

**Response:**
```json
{
  "id": 1,
  "name": "ABC Roofing Solutions",
  "address": "123 Main St, Los Angeles, CA 90210",
  "phone": "(555) 123-4567",
  "email": "info@abcroofing.com",
  "website": "https://abcroofing.com",
  "rating": 4.8,
  "review_count": 127,
  "years_in_business": 15,
  "certifications": ["GAF Master Elite", "BBB A+"],
  "services": ["Residential", "Commercial", "Storm Damage"],
  "coverage_areas": ["Los Angeles County", "Orange County"],
  "specialties": ["Tile Roofing", "Metal Roofing"],
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z"
}
```

### Insights

#### GET /api/insights

Retrieve AI-generated insights with optional filtering.

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Maximum number of records to return (default: 50)
- `category` (string, optional): Filter by insight category

**Response:**
```json
[
  {
    "id": 1,
    "contractor_id": 1,
    "category": "Market Analysis",
    "title": "High-Demand Region Analysis",
    "description": "California shows highest contractor density with premium pricing opportunities.",
    "details": "Detailed analysis of market positioning...",
    "confidence_score": 0.89,
    "actionable": true,
    "generated_at": "2024-01-15T11:00:00Z"
  }
]
```

#### GET /api/insights/{insight_id}

Retrieve details for a specific insight.

**Path Parameters:**
- `insight_id` (integer): Unique insight identifier

**Response:**
```json
{
  "id": 1,
  "contractor_id": 1,
  "category": "Market Analysis",
  "title": "High-Demand Region Analysis",
  "description": "California shows highest contractor density with premium pricing opportunities.",
  "details": "Detailed analysis of market positioning...",
  "confidence_score": 0.89,
  "actionable": true,
  "generated_at": "2024-01-15T11:00:00Z"
}
```

### Operations

#### POST /api/scrape

Trigger a scraping job to collect contractor data.

**Response:**
```json
{
  "message": "Scraping job started"
}
```

#### GET /api/evaluation/{insight_id}

Retrieve evaluation results for a specific insight.

**Path Parameters:**
- `insight_id` (integer): Unique insight identifier

**Response:**
```json
{
  "id": 1,
  "insight_id": 1,
  "evaluator_type": "accuracy",
  "score": 0.92,
  "feedback": "High accuracy based on factual consistency",
  "evaluated_at": "2024-01-15T12:00:00Z"
}
```

#### GET /api/stats

Retrieve dashboard statistics.

**Response:**
```json
{
  "total_contractors": 1247,
  "average_rating": 4.2,
  "total_insights": 89,
  "high_confidence_insights": 67,
  "actionable_insights": 72
}
```

## Error Responses

All endpoints may return the following error responses:

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["query", "limit"],
      "msg": "ensure this value is greater than 0",
      "type": "value_error.number.not_gt"
    }
  ]
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

## Rate Limiting

Currently, no rate limiting is implemented. In production, implement rate limiting to prevent abuse.

## CORS

The API supports CORS for the frontend application running on `http://localhost:3000`.

## Data Models

### Contractor
- `id`: Unique identifier
- `name`: Company name
- `address`: Business address
- `phone`: Contact phone number
- `email`: Contact email
- `website`: Company website URL
- `rating`: Average customer rating (0-5)
- `review_count`: Number of customer reviews
- `years_in_business`: Years of operation
- `certifications`: Array of certifications
- `services`: Array of services offered
- `coverage_areas`: Array of service areas
- `specialties`: Array of specialties
- `created_at`: Record creation timestamp
- `updated_at`: Record last update timestamp

### Insight
- `id`: Unique identifier
- `contractor_id`: Reference to contractor
- `category`: Insight category (e.g., "Market Analysis")
- `title`: Insight title
- `description`: Brief description
- `details`: Detailed analysis
- `confidence_score`: AI confidence score (0-1)
- `actionable`: Whether insight is actionable
- `generated_at`: Generation timestamp

### Evaluation
- `id`: Unique identifier
- `insight_id`: Reference to insight
- `evaluator_type`: Type of evaluation (accuracy, relevance, etc.)
- `score`: Evaluation score (0-1)
- `feedback`: Evaluation feedback
- `evaluated_at`: Evaluation timestamp
