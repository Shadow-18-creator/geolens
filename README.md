# GeoLens Quickstart Guide

GeoLens is an AI market intelligence platform mapping geopolitical events to company exposures with verified citations.

## Architecture & Layout
```
geolens/
├── docker-compose.yml       # Production services (Postgres+pgvector, Redis, MinIO)
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI application
│   │   ├── config.py        # Settings & environment configuration
│   │   ├── database.py      # SQLAlchemy engine
│   │   ├── models/db.py     # Relational & pgvector schemas
│   │   ├── agents/          # LangGraph orchestrator, fundamentals, exposure agents
│   │   ├── pipelines/       # EDGAR, GDELT, yfinance price pipelines
│   │   ├── routers/         # Companies, events, reports, streaming chat
│   │   ├── workers/         # Celery tasks & scheduler
│   │   └── utils/           # LLM router with cost accounting, PDF generator
│   └── scripts/
│       └── seed_companies.py # Seeds 30 S&P 500 companies & initial watchlists
└── frontend/
    └── src/
        ├── app/             # Next.js 14 App Router (Dashboard, Company, Events, Chat, Reports)
        ├── components/      # Glassmorphic dark-theme UI components & charts
        └── lib/             # API client & state management
```

## Running the Backend

1. Navigate to the backend directory:
   ```bash
   cd geolens/backend
   ```
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Seed 30 US companies into the database:
   ```bash
   python scripts/seed_companies.py
   ```
4. Start the FastAPI development server:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```
   API Docs will be available at: http://localhost:8000/docs

## Running the Frontend

1. Navigate to the frontend directory:
   ```bash
   cd geolens/frontend
   ```
2. Install Node dependencies:
   ```bash
   npm install
   ```
3. Start the Next.js development server:
   ```bash
   npm run dev
   ```
4. Open [http://localhost:3000](http://localhost:3000) in your browser.

## Docker Stack (Optional)
If Docker Desktop is installed:
```bash
cd geolens
docker compose up -d
```
