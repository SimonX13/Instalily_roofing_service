# Sales Insights App - Development Setup

## Prerequisites

- Node.js 18+ and npm
- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker and Docker Compose (optional)

## Quick Start with Docker

1. **Clone and setup environment:**
   ```bash
   git clone <repository-url>
   cd sales-insights-app
   cp env.example .env
   # Edit .env with your API keys and configuration
   ```

2. **Start all services:**
   ```bash
   docker-compose up -d
   ```

3. **Access the application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## Manual Setup

### 1. Database Setup

```bash
# Install PostgreSQL and create database
createdb sales_insights

# Run migrations (when available)
cd backend
alembic upgrade head
```

### 2. Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Start the API server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Frontend Setup

```bash
cd frontend
npm install
npm start
```

### 4. Scraper Setup

```bash
cd scraper
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Run scraper
python main.py
```

### 5. LLM Processor Setup

```bash
cd llm-processor
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run processor
python main.py
```

### 6. Evaluator Setup

```bash
cd evaluator
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run evaluator
python main.py
```

## Configuration

### Environment Variables

Copy `env.example` to `.env` and configure:

- `OPENAI_API_KEY`: Your OpenAI API key
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `SCRAPING_DELAY`: Delay between requests (seconds)
- `LLM_MODEL`: OpenAI model to use (default: gpt-4)

### API Endpoints

- `GET /api/contractors` - List contractors with filtering
- `GET /api/contractors/{id}` - Get contractor details
- `GET /api/insights` - List AI-generated insights
- `GET /api/insights/{id}` - Get insight details
- `POST /api/scrape` - Trigger scraping job
- `GET /api/evaluation/{id}` - Get evaluation results
- `GET /api/stats` - Dashboard statistics

## Development Workflow

1. **Data Collection**: Run scraper to collect contractor data
2. **Insight Generation**: Process contractors through LLM processor
3. **Quality Evaluation**: Run evaluator to assess insight quality
4. **Frontend Usage**: View insights through React dashboard

## Architecture

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Frontend  │────│   Backend   │────│  Database   │
│   (React)   │    │  (FastAPI)  │    │(PostgreSQL)│
└─────────────┘    └─────────────┘    └─────────────┘
                           │
                   ┌───────┼───────┐
                   │       │       │
            ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
            │   Scraper   │ │LLM Processor│ │ Evaluator   │
            │(Playwright) │ │  (OpenAI)   │ │  (Agent)    │
            └─────────────┘ └─────────────┘ └─────────────┘
```

## Troubleshooting

### Common Issues

1. **Database Connection**: Ensure PostgreSQL is running and credentials are correct
2. **OpenAI API**: Verify API key is valid and has sufficient credits
3. **Scraping Issues**: Check if target website structure has changed
4. **CORS Errors**: Ensure frontend URL is whitelisted in backend CORS settings

### Logs

- Backend logs: Check terminal output or Docker logs
- Scraper logs: Configured with Python logging
- Frontend errors: Check browser console

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

MIT License - see LICENSE file for details
