# GeoLens

**GeoLens** tracks world news and company data so you can see which events touch the stocks you follow, and why — with links to every source.

> **Research only:** GeoLens is for learning and analysis, not investment advice.

## Live Links
- **Website (Vercel):** https://geolens-liart.vercel.app
- **Source Code (GitHub):** https://github.com/Shadow-18-creator/geolens

## Key Features
- **Dashboard (`/dashboard`)** — Your watchlist alongside active world events affecting those companies, topped with an animated `ParticleRays` ambient banner.
- **Company Page (`/company/NVDA`)** — Latest price, calculated financial ratios (computed in code, never guessed by AI), event exposure scores, and one-click report generation.
- **Events (`/events` & `/events/[id]`)** — World news grouped into events with severity badges, affected companies, source articles, and **FinBERT sentiment scores** (positive, neutral, or negative).
- **Reports (`/reports` & `/reports/[id]`)** — Cited company reports with a sticky source panel, automatic citation & advice-language checks, and **PDF download**.
- **Chat (`/chat`)** — Ask questions about companies or events and receive streamed answers with inline source tags.

## UI Component: `ParticleRays`
GeoLens includes the reusable Canvas2D `ParticleRays` component at [`frontend/src/components/shared/ParticleRays.tsx`](frontend/src/components/shared/ParticleRays.tsx) (no extra dependencies, respects `prefers-reduced-motion`).

```tsx
import ParticleRays from '@/components/shared/ParticleRays';

<div style={{ width: '100%', height: '600px', position: 'relative' }}>
  <ParticleRays
    color="#ff4d3d"
    particleColor="#ff9270"
    angle={0}
    spread={1}
    particleCount={16500}
    sparkle={1}
    rippleStrength={1}
    intro={true}
  />
</div>
```

## Project Layout
```text
geolens/
├── backend/
│   ├── app/
│   │   ├── main.py             # Starts the FastAPI server
│   │   ├── config.py           # Settings & optional API keys (from .env)
│   │   ├── database.py         # Database connection (SQLite by default)
│   │   ├── routers/            # Companies, events, reports, chat, watchlists
│   │   ├── agents/             # Ratio math, exposure scoring, sentiment, report checks
│   │   ├── pipelines/          # SEC filings, prices, news & text chunking helpers
│   │   └── utils/              # PDF export & optional LLM caller
│   ├── scripts/
│   │   ├── seed_companies.py   # Seeds 30 US companies
│   │   └── seed_demo_data.py   # Seeds sample prices, events & exposure links
│   ├── tests/                  # 17 unit & API integration tests
│   └── .env.example            # Placeholder env vars (no real keys)
├── frontend/
│   └── src/
│       ├── app/                # Next.js pages (Dashboard, Company, Events, Reports, Chat)
│       ├── components/shared/  # ParticleRays, FreshnessTag, SeverityBadge, MetricCard
│       └── lib/                # Typed API client, store & formatters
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
API docs: http://localhost:8000/docs

### 2. Start the Website
```cmd
cd geolens\frontend
npm install
npm run dev
```
Open: http://localhost:3000/dashboard

## Optional: Turn On Live FinBERT Sentiment
By default, GeoLens uses a simple built-in word scorer so everything works offline. To use real **`ProsusAI/finbert`** (~89% accuracy on financial news), copy `backend/.env.example` to `backend/.env` and set **one** of these:
- **Hugging Face API (always on):** `HF_API_TOKEN=your_token_here`
- **Colab / Kaggle notebook:** Run all cells in `ml/finbert_sentiment_server.ipynb` and set `FINBERT_API_URL=https://your-url.trycloudflare.com`

## Run Tests & Build Checks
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

## Security & Privacy
- **No secrets or local databases are committed.** `.gitignore` excludes `.env`, `.env.local`, `*.db`, `*.sqlite`, `node_modules/`, and `.next/`.
- Only placeholder values appear in `backend/.env.example` and `frontend/.env.local.example`.
- All reports and answers include an educational, non-advice disclaimer.
