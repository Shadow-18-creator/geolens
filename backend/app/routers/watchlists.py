import uuid
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.db import Watchlist, WatchlistItem, Company

router = APIRouter()
DEMO_USER_ID = uuid.UUID("00000000-0000-0000-0000-000000000001")


class WatchlistCreate(BaseModel):
    name: str = "Default"


class WatchlistItemAdd(BaseModel):
    ticker: str


def _parse_uuid(value: str) -> uuid.UUID:
    try:
        return uuid.UUID(value)
    except ValueError:
        raise HTTPException(status_code=404, detail="Invalid watchlist ID")


@router.get("/")
async def list_watchlists(db: AsyncSession = Depends(get_db)):
    watchlists = (await db.execute(select(Watchlist))).scalars().all()
    return [{"id": str(w.id), "name": w.name, "created_at": w.created_at} for w in watchlists]


@router.post("/", status_code=201)
async def create_watchlist(body: WatchlistCreate, db: AsyncSession = Depends(get_db)):
    name = body.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Watchlist name cannot be empty")
    wl = Watchlist(id=uuid.uuid4(), user_id=DEMO_USER_ID, name=name)
    db.add(wl)
    await db.commit()
    return {"id": str(wl.id), "name": wl.name}


@router.delete("/{watchlist_id}")
async def delete_watchlist(watchlist_id: str, db: AsyncSession = Depends(get_db)):
    wl_uuid = _parse_uuid(watchlist_id)
    wl = (await db.execute(select(Watchlist).where(Watchlist.id == wl_uuid))).scalar_one_or_none()
    if not wl:
        raise HTTPException(status_code=404, detail="Watchlist not found")
    await db.delete(wl)
    await db.commit()
    return {"deleted": True, "id": watchlist_id}


@router.post("/{watchlist_id}/items", status_code=201)
async def add_to_watchlist(watchlist_id: str, body: WatchlistItemAdd, db: AsyncSession = Depends(get_db)):
    wl_uuid = _parse_uuid(watchlist_id)
    wl = (await db.execute(select(Watchlist).where(Watchlist.id == wl_uuid))).scalar_one_or_none()
    if not wl:
        raise HTTPException(status_code=404, detail="Watchlist not found")

    ticker = body.ticker.strip().upper()
    company = (await db.execute(select(Company).where(Company.ticker == ticker))).scalar_one_or_none()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    existing = (
        await db.execute(
            select(WatchlistItem).where(
                WatchlistItem.watchlist_id == wl_uuid,
                WatchlistItem.company_id == company.id,
            )
        )
    ).scalar_one_or_none()
    if existing:
        return {"message": f"{ticker} is already in watchlist", "already_exists": True}

    db.add(WatchlistItem(watchlist_id=wl_uuid, company_id=company.id))
    await db.commit()
    return {"message": f"Added {ticker} to watchlist", "already_exists": False}


@router.delete("/{watchlist_id}/items/{ticker}")
async def remove_from_watchlist(watchlist_id: str, ticker: str, db: AsyncSession = Depends(get_db)):
    wl_uuid = _parse_uuid(watchlist_id)
    company = (await db.execute(select(Company).where(Company.ticker == ticker.upper()))).scalar_one_or_none()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    item = (
        await db.execute(
            select(WatchlistItem).where(
                WatchlistItem.watchlist_id == wl_uuid,
                WatchlistItem.company_id == company.id,
            )
        )
    ).scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Item not in watchlist")

    await db.delete(item)
    await db.commit()
    return {"removed": True, "ticker": company.ticker}


@router.get("/{watchlist_id}/items")
async def get_watchlist_items(watchlist_id: str, db: AsyncSession = Depends(get_db)):
    wl_uuid = _parse_uuid(watchlist_id)
    wl = (await db.execute(select(Watchlist).where(Watchlist.id == wl_uuid))).scalar_one_or_none()
    if not wl:
        raise HTTPException(status_code=404, detail="Watchlist not found")

    companies = (
        await db.execute(
            select(Company)
            .join(WatchlistItem, WatchlistItem.company_id == Company.id)
            .where(WatchlistItem.watchlist_id == wl_uuid)
        )
    ).scalars().all()
    return [{"id": c.id, "ticker": c.ticker, "name": c.name, "sector": c.sector} for c in companies]
