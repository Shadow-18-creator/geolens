import asyncio
import hashlib
from datetime import datetime, timezone, timedelta
from typing import Optional
import httpx
import logging

logger = logging.getLogger(__name__)

GDELT_GKG_URL = "http://data.gdeltproject.org/api/v2/doc/doc"


async def fetch_gdelt_articles(
    query: str = "geopolitical trade sanctions", max_records: int = 50, days: int = 1
) -> list[dict]:
    """Fetch articles from GDELT Document 2.0 API."""
    end_date = datetime.now(timezone.utc)
    start_date = end_date - timedelta(days=days)

    params = {
        "query": query,
        "mode": "artlist",
        "maxrecords": min(max_records, 250),
        "format": "json",
        "startdatetime": start_date.strftime("%Y%m%d%H%M%S"),
        "enddatetime": end_date.strftime("%Y%m%d%H%M%S"),
        "sort": "DateDesc",
    }

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(GDELT_GKG_URL, params=params)
            if resp.status_code != 200:
                logger.warning(f"GDELT returned {resp.status_code}")
                return []

            data = resp.json()
            articles = []

            for art in data.get("articles", []):
                url = art.get("url", "")
                if not url:
                    continue

                url_hash = hashlib.sha256(url.encode()).hexdigest()
                articles.append(
                    {
                        "url_hash": url_hash,
                        "url": url,
                        "source_name": art.get("domain", "Unknown"),
                        "title": art.get("title", "")[:500],
                        "snippet": art.get("seendate", "")[:500],
                        "published_at": _parse_gdelt_date(art.get("seendate", "")),
                    }
                )

            return articles

    except Exception as e:
        logger.error(f"GDELT fetch failed: {e}")
        return []


def _parse_gdelt_date(date_str: str) -> datetime:
    """Parse GDELT's date format YYYYMMDDTHHMMSSZ."""
    try:
        return datetime.strptime(date_str[:15], "%Y%m%dT%H%M%S").replace(tzinfo=timezone.utc)
    except Exception:
        return datetime.now(timezone.utc)
