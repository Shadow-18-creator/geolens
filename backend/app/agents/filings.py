"""Filings agent stub — retrieves and parses SEC EDGAR filings."""
import logging
from typing import Optional

logger = logging.getLogger(__name__)


async def get_company_filings(company_id: int, cik: str, form_types: list[str] = None) -> list[dict]:
    """
    Retrieve processed filing chunks from DB, or trigger ingestion.
    TODO: hook into edgar.py pipeline and filing_chunks table.
    """
    logger.info(f"Getting filings for company_id={company_id}")
    return []
