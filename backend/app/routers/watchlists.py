from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.db import Watchlist, WatchlistItem, Company
from pydantic import BaseModel
import uuid

router = APIRouter()


class WatchlistCreate(BaseModel):
    name: str = "Default"


class WatchlistItemAdd(BaseModel):
    ticker: str


@router.get("/")
async def list_watchlists(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Watchlist))
    return [{"id": str(w.id), "name": w.name, "created_at": w.created_at} for w in result.scalars().all()]


@router.post("/", status_code=201)
async def create_watchlist(body: WatchlistCreate, db: AsyncSession = Depends(get_db)):
    wl = Watchlist(
        id=uuid.uuid4(),
        user_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),
        name=body.name,
    )
    db.add(wl)
    await db.commit()
    return {"id": str(wl.id), "name": wl.name}


@router.post("/{watchlist_id}/items", status_code=201)
async def add_to_watchlist(watchlist_id: str, body: WatchlistItemAdd, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Company).where(Company.ticker == body.ticker.upper()))
    company = result.scalar_one_or_none()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    item = WatchlistItem(watchlist_id=uuid.UUID(watchlist_id), company_id=company.id)
    db.add(item)
    await db.commit()
    return {"message": f"Added {body.ticker} to watchlist"}


@router.get("/{watchlist_id}/items")
async def get_watchlist_items(watchlist_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Company)
        .join(WatchlistItem, WatchlistItem.company_id == Company.id)
        .where(WatchlistItem.watchlist_id == uuid.UUID(watchlist_id))
    )
    companies = result.scalars().all()
    return [{"id": c.id, "ticker": c.ticker, "name": c.name, "sector": c.sector} for c in companies]
