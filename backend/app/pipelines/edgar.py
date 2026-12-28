import asyncio
import hashlib
from datetime import datetime, timezone
from typing import Optional
import httpx
import logging

logger = logging.getLogger(__name__)

EDGAR_BASE = "https://data.sec.gov"
HEADERS = {"User-Agent": "GeoLens/1.0 (contact@geolens.app)"}


async def fetch_company_submissions(cik: str) -> dict:
    """Fetch filing history from EDGAR submissions endpoint."""
    cik_padded = cik.lstrip("0").zfill(10)
    url = f"{EDGAR_BASE}/submissions/CIK{cik_padded}.json"

    async with httpx.AsyncClient(headers=HEADERS, timeout=30) as client:
        await asyncio.sleep(0.1)  # Respect 10 req/s rate limit
        resp = await client.get(url)
        resp.raise_for_status()
        return resp.json()


async def get_latest_filings(cik: str, form_types: list[str] = None, count: int = 5) -> list[dict]:
    """Return the latest N filings of specified types."""
    if form_types is None:
        form_types = ["10-K", "10-Q", "8-K"]

    try:
        data = await fetch_company_submissions(cik)
        filings_data = data.get("filings", {}).get("recent", {})

        forms = filings_data.get("form", [])
        dates = filings_data.get("filingDate", [])
        accessions = filings_data.get("accessionNumber", [])

        results = []
        for form, date, accession in zip(forms, dates, accessions):
            if form in form_types:
                accession_clean = accession.replace("-", "")
                results.append(
                    {
                        "form_type": form,
                        "filing_date": date,
                        "accession_no": accession,
                        "source_url": f"https://www.sec.gov/Archives/edgar/full-index/{date[:4]}/QTR{(int(date[5:7])-1)//3+1}/{accession_clean}.txt",
                        "object_key": f"edgar/{cik}/{accession_clean}.html",
                    }
                )
                if len(results) >= count:
                    break

        return results

    except Exception as e:
        logger.error(f"Failed to fetch EDGAR filings for CIK {cik}: {e}")
        return []


async def download_filing_text(accession_no: str, cik: str) -> Optional[str]:
    """Download and clean filing HTML from EDGAR."""
    try:
        accession_clean = accession_no.replace("-", "")
        index_url = f"{EDGAR_BASE}/Archives/edgar/data/{int(cik)}/{accession_clean}/{accession_no}-index.json"

        async with httpx.AsyncClient(headers=HEADERS, timeout=60) as client:
            await asyncio.sleep(0.1)
            resp = await client.get(index_url)
            if resp.status_code != 200:
                return None

            index_data = resp.json()
            primary_doc = None
            for doc in index_data.get("directory", {}).get("item", []):
                if doc.get("type") in ["10-K", "10-Q", "8-K"]:
                    primary_doc = doc.get("name")
                    break

            if not primary_doc:
                return None

            doc_url = f"{EDGAR_BASE}/Archives/edgar/data/{int(cik)}/{accession_clean}/{primary_doc}"
            await asyncio.sleep(0.1)
            doc_resp = await client.get(doc_url)
            doc_resp.raise_for_status()

            return _clean_html(doc_resp.text)

    except Exception as e:
        logger.error(f"Failed to download filing {accession_no}: {e}")
        return None


def _clean_html(html: str) -> str:
    """Strip HTML tags and boilerplate, return clean text."""
    try:
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(html, "lxml")
        for tag in soup(["script", "style", "header", "footer", "nav"]):
            tag.decompose()
        return soup.get_text(separator="\n", strip=True)
    except Exception:
        import re

        return re.sub(r"<[^>]+>", " ", html)
