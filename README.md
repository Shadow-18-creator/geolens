# GeoLens

**GeoLens** tracks world news and company data so you can see which events touch the stocks you follow, and why — with links to the sources.

> **Research only:** GeoLens is for learning and analysis, not investment advice.

## Live Links
- **Website (Vercel):** https://geolens-liart.vercel.app
- **Source Code (GitHub):** https://github.com/Shadow-18-creator/geolens

## What's Included
- **Dashboard (`/dashboard`)** — Your watchlist alongside active world events affecting those companies.
- **Company Page (`/company/NVDA`)** — Latest price, key financial ratios (calculated in code, not guessed by AI), event exposure scores, and one-click report generation.
- **Events (`/events` & `/events/[id]`)** — World news grouped by event with severity tags, affected companies, source articles, and **FinBERT sentiment scores** (positive, neutral, or negative).
- **Reports (`/reports` & `/reports/[id]`)** — Cited company reports with a side panel of sources, automatic advice-language checks, and **PDF download**.
- **Chat (`/chat`)** — Ask questions about companies or events and get streamed answers with source tags.

## Project Layout
```text
geolens/
├── backend/
│   ├── app/
│   │   ├── main.py             # Starts the API server
│   │   ├── config.py           # Settings & optional API keys
│   │   ├── database.py         # Database connection (SQLite by default)
│   │   ├── routers/            # Companies, events, reports, chat, watchlists
│   │   ├── agents/             # Ratio math, exposure scoring, sentiment, report checks
│   │   ├── pipelines/          # SEC filings, prices, news & text chunking helpers
│   │   └── utils/              # PDF export & optional LLM caller
│   ├── scripts/
│   │   ├── seed_companies.py   # Adds 30 US companies
│   │   └── seed_demo_data.py   # Adds sample prices, events & exposure links
│   └── tests/                  # Unit & API tests
├── frontend/                   # Next.js web app
├── ml/
│   └── finbert_sentiment_server.ipynb  # Optional Colab/Kaggle FinBERT server
└── docker-compose.yml          # Optional Postgres + Redis + MinIO setup
```

## Run Locally (No Docker Needed)

Open **two terminal windows**.

### 1. Start the Backend API
```cmd
cd geolens\backend
pip install -r requirements.txt
python scripts/seed_companies.py
python scripts/seed_demo_data.py
uvicorn app.main:app --reload --port 8000
```
Interactive API docs: http://localhost:8000/docs

### 2. Start the Website
```cmd
cd geolens\frontend
npm install
npm run dev
```
Open: http://localhost:3000/dashboard

## Optional: Turn On Live FinBERT Sentiment
By default, GeoLens uses a simple built-in word scorer so everything works offline. To use real **`ProsusAI/finbert`** (~89% accuracy on financial news), copy `backend/.env.example` to `backend/.env` and set **one** of these:
- **Hugging Face API (always on):** `HF_API_TOKEN=hf_your_free_token`
- **Colab / Kaggle notebook:** Open `ml/finbert_sentiment_server.ipynb`, run all cells, and set `FINBERT_API_URL=https://your-url.trycloudflare.com`

## Run Tests
From `geolens/backend`:
```cmd
python -m unittest discover -s tests -v
```

From `geolens/frontend`:
```cmd
npx tsc --noEmit
npm run build
```

## Key API Endpoints
| Method | Endpoint | What it does |
|---|---|---|
| `GET` | `/health` | Check if the API is running |
| `GET` | `/api/v1/companies/` | List companies with latest price & 1-day change |
| `GET` | `/api/v1/companies/{ticker}` | Company overview and calculated ratios |
| `GET` | `/api/v1/companies/{ticker}/exposures` | Events affecting a company with scores |
| `GET` | `/api/v1/events/` | List world events (filter by `region`, `min_severity`) |
| `GET` | `/api/v1/events/{event_id}` | Event details, articles, and affected companies |
| `POST` | `/api/v1/events/sentiment` | Score text sentiment via FinBERT (or fallback) |
| `GET` | `/api/v1/reports/` | List generated reports |
| `POST` | `/api/v1/reports/?ticker=NVDA` | Start generating a cited report |
| `GET` | `/api/v1/jobs/{job_id}` | Check report generation status |
| `GET` | `/api/v1/reports/{report_id}` | Read a report and its sources |
| `GET` | `/api/v1/reports/{report_id}/pdf` | Download the report as a PDF |
| `POST` | `/api/v1/chat/stream` | Stream chat answers with citations (SSE) |
