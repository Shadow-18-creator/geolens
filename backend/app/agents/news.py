"""News agent stub — fetches and classifies news articles for a company."""
import logging
from typing import Optional

logger = logging.getLogger(__name__)


async def fetch_company_news(ticker: str, days: int = 7) -> list[dict]:
    """
    Fetch recent news articles for a company.
    TODO: integrate with Finnhub or NewsAPI.
    """
    logger.info(f"Fetching news for {ticker}")
    return []
