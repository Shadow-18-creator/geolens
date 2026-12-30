from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.database import create_all_tables
from app.routers.companies import router as companies_router
from app.routers.events import router as events_router
from app.routers.reports import router as reports_router, jobs_router
from app.routers.chat import router as chat_router
from app.routers.watchlists import router as watchlists_router
from app.routers.studio import router as studio_router
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting GeoLens API...")
    await create_all_tables()
    yield
    logger.info("Shutting down GeoLens API...")


app = FastAPI(
    title="GeoLens API",
    description="AI Market Intelligence Platform — research and analysis only, not investment advice.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(companies_router, prefix="/api/v1/companies", tags=["Companies"])
app.include_router(events_router, prefix="/api/v1/events", tags=["Events"])
app.include_router(reports_router, prefix="/api/v1/reports", tags=["Reports"])
app.include_router(jobs_router, prefix="/api/v1/jobs", tags=["Jobs"])
app.include_router(chat_router, prefix="/api/v1/chat", tags=["Chat"])
app.include_router(watchlists_router, prefix="/api/v1/watchlists", tags=["Watchlists"])
app.include_router(studio_router, prefix="/api/v1/studio", tags=["AI Studio"])


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "ok", "service": "GeoLens API", "version": "1.0.0"}
