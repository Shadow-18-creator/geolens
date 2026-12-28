from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.database import get_db
from app.models.db import Company, Price, FundamentalsQuarterly, Exposure, Event
from app.schemas.company import CompanyOverview, CompanyListItem, CompanyRatios
from app.agents.fundamentals import compute_ratios
from datetime import datetime, timezone

router = APIRouter()


@router.get("/", response_model=list[CompanyListItem])
async def list_companies(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Company).where(Company.is_active == True).order_by(Company.ticker))
    companies = result.scalars().all()
    items = []
    for c in companies:
        prices_result = await db.execute(
            select(Price).where(Price.company_id == c.id).order_by(desc(Price.trade_date)).limit(2)
        )
        prices = prices_result.scalars().all()
        latest_price = float(prices[0].adj_close) if prices else None
        price_change_1d = None
        if len(prices) == 2 and prices[1].adj_close:
            price_change_1d = round(
                (float(prices[0].adj_close) - float(prices[1].adj_close)) / float(prices[1].adj_close) * 100, 2
            )
        items.append(
            CompanyListItem(
                id=c.id,
                ticker=c.ticker,
                name=c.name,
                sector=c.sector,
                latest_price=latest_price,
                price_change_1d_pct=price_change_1d,
            )
        )
    return items


@router.get("/{ticker}", response_model=CompanyOverview)
async def get_company(ticker: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Company).where(Company.ticker == ticker.upper()))
    company = result.scalar_one_or_none()
    if not company:
        raise HTTPException(status_code=404, detail=f"Company {ticker} not found")

    prices_result = await db.execute(
        select(Price).where(Price.company_id == company.id).order_by(desc(Price.trade_date)).limit(2)
    )
    prices = prices_result.scalars().all()
    latest_price = float(prices[0].adj_close) if prices else None
    price_change_1d = None
    if len(prices) == 2 and prices[1].adj_close:
        price_change_1d = round(
            (float(prices[0].adj_close) - float(prices[1].adj_close)) / float(prices[1].adj_close) * 100, 2
        )

    fund_result = await db.execute(
        select(FundamentalsQuarterly)
        .where(FundamentalsQuarterly.company_id == company.id)
        .order_by(desc(FundamentalsQuarterly.period_end))
        .limit(20)
    )
    fundamentals = fund_result.scalars().all()

    ratios = compute_ratios(fundamentals, prices) if fundamentals else CompanyRatios()

    return CompanyOverview(
        id=company.id,
        ticker=company.ticker,
        name=company.name,
        exchange=company.exchange,
        sector=company.sector,
        latest_price=latest_price,
        price_change_1d_pct=price_change_1d,
        market_cap_usd=company.market_cap_usd,
        ratios=ratios,
        as_of=prices[0].fetched_at if prices else datetime.now(timezone.utc),
    )


@router.get("/{ticker}/prices")
async def get_prices(ticker: str, days: int = 365, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Company).where(Company.ticker == ticker.upper()))
    company = result.scalar_one_or_none()
    if not company:
        raise HTTPException(status_code=404, detail="Not found")
    prices_result = await db.execute(
        select(Price).where(Price.company_id == company.id).order_by(Price.trade_date).limit(days)
    )
    prices = prices_result.scalars().all()
    return [
        {"date": str(p.trade_date), "close": float(p.close), "adj_close": float(p.adj_close), "volume": p.volume}
        for p in prices
    ]


@router.get("/{ticker}/exposures")
async def get_company_exposures(ticker: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Company).where(Company.ticker == ticker.upper()))
    company = result.scalar_one_or_none()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    exp_result = await db.execute(
        select(Exposure, Event)
        .join(Event, Exposure.event_id == Event.id)
        .where(Exposure.company_id == company.id)
        .order_by(desc(Exposure.exposure_score))
    )
    rows = exp_result.all()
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
