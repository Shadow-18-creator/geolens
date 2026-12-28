import asyncio
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.dialects.postgresql import insert as pg_insert
from app.models.db import Price
from app.config import settings
import logging

logger = logging.getLogger(__name__)


async def fetch_and_store_prices(ticker: str, company_id: int, db: AsyncSession, days: int = 365) -> int:
    """Fetch EOD prices via yfinance (MVP) or Polygon (if API key set) and upsert into DB."""
    try:
        import yfinance as yf

        loop = asyncio.get_event_loop()
        hist = await loop.run_in_executor(
            None, lambda: yf.download(ticker, period=f"{days}d", auto_adjust=True, progress=False)
        )

        if hist.empty:
            logger.warning(f"No price data for {ticker}")
            return 0

        rows = []
        for date, row in hist.iterrows():
            rows.append(
                {
                    "company_id": company_id,
                    "trade_date": date.date(),
                    "open": float(row.get("Open", 0) or 0),
                    "high": float(row.get("High", 0) or 0),
                    "low": float(row.get("Low", 0) or 0),
                    "close": float(row.get("Close", 0) or 0),
                    "adj_close": float(row.get("Close", 0) or 0),
                    "volume": int(row.get("Volume", 0) or 0),
                    "source": "yfinance",
                    "fetched_at": datetime.now(timezone.utc),
                }
            )

        if rows:
            stmt = pg_insert(Price).values(rows).on_conflict_do_update(
                index_elements=["company_id", "trade_date"],
                set_={
                    "adj_close": pg_insert(Price).excluded.adj_close,
                    "fetched_at": pg_insert(Price).excluded.fetched_at,
                },
            )
            await db.execute(stmt)
            await db.commit()

        return len(rows)

    except Exception as e:
        logger.error(f"Failed to fetch prices for {ticker}: {e}")
        return 0
