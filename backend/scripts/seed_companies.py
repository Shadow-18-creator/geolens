"""
Seed 30 US companies into the GeoLens database.
Run: python scripts/seed_companies.py
"""
import asyncio
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.database import AsyncSessionLocal, create_all_tables, engine
from app.models.db import Company, User, Watchlist
from sqlalchemy import select, text
from datetime import datetime, timezone
import uuid

COMPANIES = [
    {"ticker": "AAPL", "cik": "0000320193", "name": "Apple Inc.", "sector": "Technology", "industry": "Consumer Electronics"},
    {"ticker": "MSFT", "cik": "0000789019", "name": "Microsoft Corp.", "sector": "Technology", "industry": "Software"},
    {"ticker": "NVDA", "cik": "0001045810", "name": "NVIDIA Corp.", "sector": "Technology", "industry": "Semiconductors"},
    {"ticker": "GOOGL", "cik": "0001652044", "name": "Alphabet Inc.", "sector": "Technology", "industry": "Internet Services"},
    {"ticker": "AMZN", "cik": "0001018724", "name": "Amazon.com Inc.", "sector": "Consumer Discretionary", "industry": "E-Commerce"},
    {"ticker": "META", "cik": "0001326801", "name": "Meta Platforms Inc.", "sector": "Technology", "industry": "Social Media"},
    {"ticker": "TSLA", "cik": "0001318605", "name": "Tesla Inc.", "sector": "Consumer Discretionary", "industry": "Electric Vehicles"},
    {"ticker": "JPM", "cik": "0000019617", "name": "JPMorgan Chase & Co.", "sector": "Financials", "industry": "Banking"},
    {"ticker": "V", "cik": "0001403161", "name": "Visa Inc.", "sector": "Financials", "industry": "Payment Processing"},
    {"ticker": "MA", "cik": "0001141391", "name": "Mastercard Inc.", "sector": "Financials", "industry": "Payment Processing"},
    {"ticker": "XOM", "cik": "0000034088", "name": "Exxon Mobil Corp.", "sector": "Energy", "industry": "Oil & Gas"},
    {"ticker": "CVX", "cik": "0000093410", "name": "Chevron Corp.", "sector": "Energy", "industry": "Oil & Gas"},
    {"ticker": "LLY", "cik": "0000059478", "name": "Eli Lilly & Co.", "sector": "Healthcare", "industry": "Pharmaceuticals"},
    {"ticker": "JNJ", "cik": "0000200406", "name": "Johnson & Johnson", "sector": "Healthcare", "industry": "Diversified Healthcare"},
    {"ticker": "UNH", "cik": "0000731766", "name": "UnitedHealth Group", "sector": "Healthcare", "industry": "Managed Healthcare"},
    {"ticker": "PG", "cik": "0000080424", "name": "Procter & Gamble Co.", "sector": "Consumer Staples", "industry": "Household Products"},
    {"ticker": "HD", "cik": "0000354950", "name": "Home Depot Inc.", "sector": "Consumer Discretionary", "industry": "Home Improvement Retail"},
    {"ticker": "COST", "cik": "0000909832", "name": "Costco Wholesale Corp.", "sector": "Consumer Staples", "industry": "Wholesale Clubs"},
    {"ticker": "ABBV", "cik": "0001551152", "name": "AbbVie Inc.", "sector": "Healthcare", "industry": "Biotechnology"},
    {"ticker": "MRK", "cik": "0000310158", "name": "Merck & Co.", "sector": "Healthcare", "industry": "Pharmaceuticals"},
    {"ticker": "BAC", "cik": "0000070858", "name": "Bank of America Corp.", "sector": "Financials", "industry": "Banking"},
    {"ticker": "WFC", "cik": "0000072971", "name": "Wells Fargo & Co.", "sector": "Financials", "industry": "Banking"},
    {"ticker": "AVGO", "cik": "0001730168", "name": "Broadcom Inc.", "sector": "Technology", "industry": "Semiconductors"},
    {"ticker": "AMD", "cik": "0000002488", "name": "Advanced Micro Devices", "sector": "Technology", "industry": "Semiconductors"},
    {"ticker": "CRM", "cik": "0001108524", "name": "Salesforce Inc.", "sector": "Technology", "industry": "CRM Software"},
    {"ticker": "ORCL", "cik": "0001341439", "name": "Oracle Corp.", "sector": "Technology", "industry": "Enterprise Software"},
    {"ticker": "GE", "cik": "0000040534", "name": "GE Aerospace", "sector": "Industrials", "industry": "Aerospace & Defense"},
    {"ticker": "CAT", "cik": "0000018230", "name": "Caterpillar Inc.", "sector": "Industrials", "industry": "Heavy Machinery"},
    {"ticker": "BA", "cik": "0000012927", "name": "Boeing Co.", "sector": "Industrials", "industry": "Aerospace & Defense"},
    {"ticker": "RTX", "cik": "0000101830", "name": "RTX Corp.", "sector": "Industrials", "industry": "Aerospace & Defense"},
]

async def seed():
    await create_all_tables()
    
    async with AsyncSessionLocal() as db:
        # Enable pgvector on Postgres only
        from app.config import settings
        if not settings.DATABASE_URL.startswith("sqlite"):
            try:
                await db.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
                await db.commit()
            except Exception as e:
                await db.rollback()
                print(f"Vector extension note: {e}")
        
        # Seed demo user
        existing_user = await db.execute(select(User).where(User.email == "demo@geolens.app"))
        if not existing_user.scalar_one_or_none():
            demo_user = User(
                id=uuid.UUID("00000000-0000-0000-0000-000000000001"),
                auth_provider_id="demo",
                email="demo@geolens.app",
                tier="analyst",
                daily_token_limit=200000,
            )
            db.add(demo_user)
            await db.flush()
            
            default_watchlist = Watchlist(
                id=uuid.UUID("00000000-0000-0000-0000-000000000002"),
                user_id=demo_user.id,
                name="My Watchlist",
            )
            db.add(default_watchlist)
        
        # Seed companies
        seeded = 0
        for c in COMPANIES:
            existing = await db.execute(select(Company).where(Company.ticker == c["ticker"]))
            if not existing.scalar_one_or_none():
                db.add(Company(
                    ticker=c["ticker"],
                    cik=c["cik"],
                    name=c["name"],
                    sector=c["sector"],
                    industry=c["industry"],
                    country="US",
                    exchange="US",
                    is_active=True,
                    updated_at=datetime.now(timezone.utc),
                ))
                seeded += 1
        
        await db.commit()
        print(f"Seeded {seeded} companies and 1 demo user.")
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(seed())
