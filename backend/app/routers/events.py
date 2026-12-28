from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from app.database import get_db
from app.models.db import Event, EventArticle, Exposure, Company
from app.schemas.event import EventResponse

router = APIRouter()


@router.get("/", response_model=list[EventResponse])
async def list_events(
    region: str | None = None,
    min_severity: int = Query(default=1, ge=1, le=5),
    limit: int = Query(default=20, le=100),
    db: AsyncSession = Depends(get_db),
):
    q = select(Event).where(Event.severity >= min_severity).order_by(desc(Event.last_updated_at)).limit(limit)
    if region:
        q = q.where(Event.region == region)
    result = await db.execute(q)
    events = result.scalars().all()

    out = []
    for ev in events:
        cnt_result = await db.execute(
            select(func.count()).select_from(EventArticle).where(EventArticle.event_id == ev.id)
        )
        cnt = cnt_result.scalar() or 0
        out.append(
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
                article_count=cnt,
            )
        )
    return out


@router.get("/{event_id}")
async def get_event(event_id: str, db: AsyncSession = Depends(get_db)):
    try:
        import uuid
        ev_uuid = uuid.UUID(event_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Invalid event ID")

    result = await db.execute(select(Event).where(Event.id == ev_uuid))
    ev = result.scalar_one_or_none()
    if not ev:
        raise HTTPException(status_code=404, detail="Event not found")

    art_result = await db.execute(
        select(EventArticle).where(EventArticle.event_id == ev.id).order_by(desc(EventArticle.published_at))
    )
    articles = art_result.scalars().all()

    exp_result = await db.execute(
        select(Exposure, Company)
        .join(Company, Exposure.company_id == Company.id)
        .where(Exposure.event_id == ev.id)
        .order_by(desc(Exposure.exposure_score))
    )
    exposures = exp_result.all()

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
