import uuid
from fastapi import APIRouter, Depends, Query, HTTPException
from pydantic import BaseModel
from sqlalchemy import select, desc, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.db import Event, EventArticle, Exposure, Company
from app.schemas.event import EventResponse
from app.agents.sentiment import analyze_sentiment, SentimentResult

router = APIRouter()


class SentimentRequest(BaseModel):
    text: str


@router.post("/sentiment", response_model=SentimentResult)
async def score_sentiment(body: SentimentRequest):
    """Score headline or event sentiment (positive, negative, or neutral)."""
    return await analyze_sentiment(body.text)


@router.get("/", response_model=list[EventResponse])
async def list_events(
    region: str | None = None,
    min_severity: int = Query(default=1, ge=1, le=5),
    limit: int = Query(default=20, le=100),
    db: AsyncSession = Depends(get_db),
):
    query = select(Event).where(Event.severity >= min_severity).order_by(desc(Event.last_updated_at)).limit(limit)
    if region:
        query = query.where(Event.region == region)
    events = (await db.execute(query)).scalars().all()

    if not events:
        return []

    # Count articles for all events in a single query
    event_ids = [ev.id for ev in events]
    count_rows = (
        await db.execute(
            select(EventArticle.event_id, func.count())
            .where(EventArticle.event_id.in_(event_ids))
            .group_by(EventArticle.event_id)
        )
    ).all()
    article_counts = dict(count_rows)

    return [
        EventResponse(
            id=str(ev.id),
            title=ev.title,
            summary=ev.summary,
            region=ev.region,
            event_type=ev.event_type,
            severity=ev.severity,
            sectors=ev.sectors or [],
            commodities=ev.commodities or [],
            first_seen_at=ev.first_seen_at,
            last_updated_at=ev.last_updated_at,
            article_count=article_counts.get(ev.id, 0),
        )
        for ev in events
    ]


@router.get("/{event_id}")
async def get_event(event_id: str, db: AsyncSession = Depends(get_db)):
    try:
        ev_uuid = uuid.UUID(event_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Invalid event ID")

    ev = (await db.execute(select(Event).where(Event.id == ev_uuid))).scalar_one_or_none()
    if not ev:
        raise HTTPException(status_code=404, detail="Event not found")

    articles = (
        await db.execute(
            select(EventArticle).where(EventArticle.event_id == ev.id).order_by(desc(EventArticle.published_at))
        )
    ).scalars().all()

    exposures = (
        await db.execute(
            select(Exposure, Company)
            .join(Company, Exposure.company_id == Company.id)
            .where(Exposure.event_id == ev.id)
            .order_by(desc(Exposure.exposure_score))
        )
    ).all()

    return {
        "id": str(ev.id),
        "title": ev.title,
        "summary": ev.summary,
        "region": ev.region,
        "event_type": ev.event_type,
        "severity": ev.severity,
        "sectors": ev.sectors or [],
        "commodities": ev.commodities or [],
        "first_seen_at": ev.first_seen_at,
        "last_updated_at": ev.last_updated_at,
        "article_count": len(articles),
        "articles": [
            {
                "id": str(a.id),
                "title": a.title,
                "source": a.source_name,
                "url": a.url,
                "snippet": a.snippet,
                "published_at": a.published_at,
            }
            for a in articles
        ],
        "exposures": [
            {
                "company_id": c.id,
                "ticker": c.ticker,
                "company_name": c.name,
                "sector": c.sector,
                "exposure_score": float(exp.exposure_score),
                "direction": exp.direction,
                "channels": exp.channels if isinstance(exp.channels, list) else [],
                "evidence_summary": (exp.evidence_json or {}).get("summary", ""),
            }
            for exp, c in exposures
        ],
    }
