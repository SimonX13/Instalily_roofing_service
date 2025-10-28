# Sales Insights App

A comprehensive full-stack application for sales teams to obtain AI-powered insights from GAF roofing contractor data.

## 🚀 Features

- **Modern React Dashboard**: Beautiful, responsive UI for viewing contractor insights
- **Scalable Web Scraping**: Playwright-based pipeline for extracting contractor data
- **AI-Powered Analysis**: OpenAI integration for generating actionable sales insights
- **Quality Evaluation**: Automated agent-based assessment of insight quality
- **Real-time Updates**: Live data processing and insight generation
- **Docker Support**: Containerized deployment for easy setup

## 🏗️ Architecture

The application consists of five main components:

1. **Frontend (React)**: Modern web interface with Tailwind CSS
2. **Backend (FastAPI)**: RESTful API with PostgreSQL database
3. **Scraper (Playwright)**: Scalable web scraping pipeline
4. **LLM Processor (OpenAI)**: AI-powered data transformation and insight generation
5. **Evaluator (Agent)**: Quality assessment and validation system

## 📊 Data Flow

```
GAF Website → Scraper → Database → LLM Processor → Insights → Evaluator → Dashboard
```

## 🛠️ Tech Stack

- **Frontend**: React 18, Tailwind CSS, Recharts, Lucide React
- **Backend**: FastAPI, SQLAlchemy, PostgreSQL, Redis
- **Scraping**: Playwright, BeautifulSoup, Selenium
- **AI**: OpenAI GPT-4, Custom prompt engineering
- **Deployment**: Docker, Docker Compose
- **Task Queue**: Celery with Redis broker

## 📁 Project Structure

```
├── frontend/          # React web application
│   ├── src/
│   │   ├── components/
│   │   └── App.js
│   ├── package.json
│   └── Dockerfile
├── backend/           # outdated
│   ├── main.py
│   ├── database.py
│   ├── schemas.py
│   ├── services.py
│   └── requirements.txt
├── scraper/           # Web scraping pipeline 
│   ├── web_scraping.py
│   ├── api_servery.py
│   └── requirements.txt
├── llm-processor/     # outdated
│   ├── main.py
│   ├── database.py
│   └── requirements.txt
├── evaluator/         # outdated
│   ├── main.py
│   ├── database.py
│   └── requirements.txt
├── docker-compose.yml
├── env.example
└── README.md
```

## 🚀 Quick Start

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd sales-insights-app
   ```

2. **Set up environment:**
   ```bash
   cp env.example .env
   # Edit .env with your OpenAI API key and database credentials
   ```

3. **Start with Docker:**
   ```bash
   docker-compose up -d
   ```

4. **Access the application:**
   - Frontend: http://localhost:3000
   - API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## 📋 API Endpoints

### Contractors
- `GET /api/contractors` - List contractors with filtering
- `GET /api/contractors/{id}` - Get contractor details

### Insights
- `GET /api/insights` - List AI-generated insights
- `GET /api/insights/{id}` - Get insight details

### Operations
- `POST /api/scrape` - Trigger scraping job
- `GET /api/evaluation/{id}` - Get evaluation results
- `GET /api/stats` - Dashboard statistics

## 🔧 Configuration

Key environment variables:

- `OPENAI_API_KEY`: Your OpenAI API key
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `SCRAPING_DELAY`: Delay between requests (seconds)
- `LLM_MODEL`: OpenAI model to use (default: gpt-4)

## 📈 Usage Workflow

1. **Data Collection**: Run scraper to collect contractor data from GAF website
2. **Insight Generation**: Process contractors through LLM processor for AI insights
3. **Quality Evaluation**: Run evaluator to assess insight quality and accuracy
4. **Dashboard Usage**: View insights through React dashboard for sales decisions

## 🤖 AI Features

- **Market Analysis**: Competitive positioning and market opportunities
- **Customer Satisfaction**: Review analysis and satisfaction trends
- **Service Quality**: Certification and capability assessment
- **Actionable Recommendations**: Sales strategy and targeting insights

## 🔍 Quality Assurance

The evaluator agent assesses insights across multiple criteria:
- **Accuracy**: Factual correctness and consistency
- **Relevance**: Sales team value and business impact
- **Actionability**: Implementation feasibility and clarity
- **Completeness**: Depth and comprehensiveness of analysis

## 🐳 Docker Deployment

All services are containerized for easy deployment:

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 🧪 Development

For local development without Docker:

1. Set up PostgreSQL and Redis
2. Install Python dependencies in each service
3. Install Node.js dependencies for frontend
4. Run each service individually

See `SETUP.md` for detailed development instructions.

## 📝 License

MIT License - see LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📞 Support

For issues and questions:
- Create an issue in the repository
- Check the troubleshooting section in `SETUP.md`
- Review the API documentation at `/docs` endpoint