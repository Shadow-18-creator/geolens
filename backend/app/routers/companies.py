from collections import defaultdict
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.db import Company, Price, FundamentalsQuarterly, Exposure, Event
from app.schemas.company import CompanyOverview, CompanyListItem, CompanyRatios
from app.agents.fundamentals import compute_ratios

router = APIRouter()


def _price_change_1d(prices: list[Price]) -> tuple[float | None, float | None]:
    """Return (latest_price, 1-day percent change) from newest-first prices."""
    if not prices:
        return None, None
    latest = float(prices[0].adj_close)
    if len(prices) < 2 or not prices[1].adj_close:
        return latest, None
    prev = float(prices[1].adj_close)
    return latest, round((latest - prev) / prev * 100, 2)


@router.get("/", response_model=list[CompanyListItem])
async def list_companies(db: AsyncSession = Depends(get_db)):
    companies = (
        await db.execute(select(Company).where(Company.is_active == True).order_by(Company.ticker))
    ).scalars().all()

    # Fetch prices in one query instead of one query per company
    all_prices = (
        await db.execute(select(Price).order_by(Price.company_id, desc(Price.trade_date)))
    ).scalars().all()
    prices_by_company: dict[int, list[Price]] = defaultdict(list)
    for row in all_prices:
        if len(prices_by_company[row.company_id]) < 2:
            prices_by_company[row.company_id].append(row)

    items = []
    for c in companies:
        latest_price, change_1d = _price_change_1d(prices_by_company[c.id])
        items.append(
            CompanyListItem(
                id=c.id,
                ticker=c.ticker,
                name=c.name,
                sector=c.sector,
                latest_price=latest_price,
                price_change_1d_pct=change_1d,
            )
        )
    return items


@router.get("/{ticker}", response_model=CompanyOverview)
async def get_company(ticker: str, db: AsyncSession = Depends(get_db)):
    company = (
        await db.execute(select(Company).where(Company.ticker == ticker.upper()))
    ).scalar_one_or_none()
    if not company:
        raise HTTPException(status_code=404, detail=f"Company {ticker} not found")

    prices = (
        await db.execute(
            select(Price).where(Price.company_id == company.id).order_by(desc(Price.trade_date)).limit(2)
        )
    ).scalars().all()
    latest_price, change_1d = _price_change_1d(prices)

    fundamentals = (
        await db.execute(
            select(FundamentalsQuarterly)
            .where(FundamentalsQuarterly.company_id == company.id)
            .order_by(desc(FundamentalsQuarterly.period_end))
            .limit(20)
        )
    ).scalars().all()

    ratios = compute_ratios(fundamentals, prices) if fundamentals else CompanyRatios()

    return CompanyOverview(
        id=company.id,
        ticker=company.ticker,
        name=company.name,
        exchange=company.exchange,
        sector=company.sector,
        latest_price=latest_price,
        price_change_1d_pct=change_1d,
        market_cap_usd=company.market_cap_usd,
        ratios=ratios,
        as_of=prices[0].fetched_at if prices else datetime.now(timezone.utc),
    )


@router.get("/{ticker}/prices")
async def get_prices(ticker: str, days: int = 365, db: AsyncSession = Depends(get_db)):
    company = (
        await db.execute(select(Company).where(Company.ticker == ticker.upper()))
    ).scalar_one_or_none()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    prices = (
        await db.execute(
            select(Price).where(Price.company_id == company.id).order_by(Price.trade_date).limit(days)
        )
    ).scalars().all()
    return [
        {"date": str(p.trade_date), "close": float(p.close), "adj_close": float(p.adj_close), "volume": p.volume}
        for p in prices
    ]


@router.get("/{ticker}/exposures")
async def get_company_exposures(ticker: str, db: AsyncSession = Depends(get_db)):
    company = (
        await db.execute(select(Company).where(Company.ticker == ticker.upper()))
    ).scalar_one_or_none()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    rows = (
        await db.execute(
            select(Exposure, Event)
            .join(Event, Exposure.event_id == Event.id)
            .where(Exposure.company_id == company.id)
            .order_by(desc(Exposure.exposure_score))
        )
    ).all()
    return [
        {
            "event_id": str(ev.id),
            "event_title": ev.title,
            "region": ev.region,
            "severity": ev.severity,
            "exposure_score": float(exp.exposure_score),
            "direction": exp.direction,
            "channels": exp.channels if isinstance(exp.channels, list) else [],
            "evidence_summary": (exp.evidence_json or {}).get("summary", ""),
            "computed_at": exp.computed_at.isoformat(),
        }
        for exp, ev in rows
    ]
