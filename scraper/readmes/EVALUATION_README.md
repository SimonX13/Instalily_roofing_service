# Evaluation Framework

## Overview
This framework evaluates the quality of generated insights by comparing them against the original contractor data and assessing various quality metrics.

## Features

### 📊 Evaluation Metrics
- **Clarity Score**: How clear and understandable are the insights?
- **Relevance Score**: How relevant are the insights to sales team needs?
- **Accuracy Score**: How accurate are the statistics and analysis?
- **Usefulness Score**: How actionable and useful are the recommendations?
- **Overall Rating**: Average of all four scores

### 🔍 Evaluation Process
1. **Retrieves latest insights** from database
2. **Gets contractor data** for context and validation
3. **Uses GPT-4** to evaluate insight quality
4. **Stores evaluation results** in database and file

## Output Format

```json
{
  "clarity_score": 0.91,
  "relevance_score": 0.89,
  "accuracy_score": 0.94,
  "usefulness_score": 0.90,
  "overall_rating": 0.91,
  "feedback": "Accurate summary. Clear structure. Slightly generic tone.",
  "eval_model": "gpt-4o",
  "evaluated_at": "2025-10-28T18:10:23Z"
}
```

## Database Schema

### Evaluations Table
```sql
CREATE TABLE evaluations (
    id SERIAL PRIMARY KEY,
    evaluation_data JSONB,
    evaluated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

## Usage

### 1. Prerequisites
- Run `generate_insights.py` first to create insights
- Ensure OpenAI API key is set in `.env`

### 2. Run Evaluation
```bash
python evaluation_framework.py
```

### 3. View Results
- **File**: `evaluation_results.json`
- **Database**: `evaluations` table
- **Console**: Summary scores and feedback

## Evaluation Criteria

### Clarity (0.0 - 1.0)
- Are insights easy to understand?
- Is the language clear and concise?
- Are key points well-structured?

### Relevance (0.0 - 1.0)
- Do insights address sales team needs?
- Are recommendations actionable?
- Is the analysis business-focused?

### Accuracy (0.0 - 1.0)
- Are statistics calculated correctly?
- Do insights match the source data?
- Are claims supported by evidence?

### Usefulness (0.0 - 1.0)
- Can insights drive business decisions?
- Are recommendations specific and actionable?
- Do insights provide competitive advantage?

## Integration

### Frontend Integration
The evaluation results can be displayed in your React frontend to show:
- Insight quality metrics
- Improvement suggestions
- Historical evaluation trends
- Confidence levels for recommendations

### API Endpoints
You can create API endpoints to:
- Get latest evaluation results
- Retrieve evaluation history
- Compare insight quality over time
- Generate quality reports

## Benefits

- **Quality Assurance**: Ensures insights meet high standards
- **Continuous Improvement**: Identifies areas for enhancement
- **Confidence Metrics**: Provides reliability scores for recommendations
- **Audit Trail**: Maintains evaluation history for analysis
- **Feedback Loop**: Enables iterative improvement of insight generation
