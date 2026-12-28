"""
Seed realistic demo prices, quarterly fundamentals, geopolitical events,
articles, and exposure scores into geolens.db for immediate local testing.
Run: python scripts/seed_demo_data.py
"""
import asyncio
import hashlib
import os
import sys
import uuid
from datetime import datetime, date, timedelta, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from sqlalchemy import select
from app.database import AsyncSessionLocal, create_all_tables, engine
from app.models.db import (
    Company,
    Price,
    FundamentalsQuarterly,
    Event,
    EventArticle,
    CompanyExposureStatic,
    Exposure,
    WatchlistItem,
)
from app.agents.exposure import compute_exposure_score

SAMPLE_PRICES = {
    "NVDA": (135.40, 3.12, 3_320_000_000_000),
    "AAPL": (228.80, -0.45, 3_480_000_000_000),
    "MSFT": (418.50, 0.82, 3_110_000_000_000),
    "XOM": (119.20, 1.64, 520_000_000_000),
    "TSLA": (245.10, -2.10, 780_000_000_000),
    "JPM": (215.30, 0.35, 610_000_000_000),
    "AMD": (148.90, 2.40, 240_000_000_000),
    "AVGO": (172.30, 1.15, 800_000_000_000),
    "CVX": (154.60, 1.28, 285_000_000_000),
    "BA": (162.40, -1.35, 102_000_000_000),
}

DEMO_EVENTS = [
    {
        "cluster_key": "evt-red-sea-freight-2026",
        "title": "Middle East Maritime Route Disruptions Accelerate Container Freight Rates",
        "summary": "Rerouting around the Cape of Good Hope drives an 18% weekly increase in global spot rates, extending component transit times for hardware and industrial manufacturers.",
        "region": "Middle East",
        "sectors": ["Technology", "Industrials", "Energy"],
        "commodities": ["Crude Oil", "Container Freight"],
        "event_type": "supply_disruption",
        "severity": 4,
        "articles": [
            {
                "source_name": "Reuters",
                "title": "Red Sea vessel reroutes push Asia-Europe spot container rates up 18%",
                "url": "https://www.reuters.com/world/middle-east/red-sea-shipping-example",
                "snippet": "Major carriers extended Cape of Good Hope diversions through Q4, adding 10-14 days to electronics and industrial freight schedules.",
            },
            {
                "source_name": "Bloomberg",
                "title": "Energy and freight insurers raise war-risk premiums across Red Sea corridor",
                "url": "https://www.bloomberg.com/news/articles/red-sea-insurance-example",
                "snippet": "Tanker and container operators face higher transit surcharges, lifting landed costs for European and US importers.",
            },
        ],
    },
    {
        "cluster_key": "evt-export-controls-2026",
        "title": "Export Control Revisions Proposed on Advanced Computing Accelerators",
        "summary": "Commerce department drafts revised performance density thresholds impacting semiconductor equipment, packaging, and fabrication dependencies in East Asia.",
        "region": "East Asia",
        "sectors": ["Technology", "Semiconductors"],
        "commodities": ["Silicon Wafers"],
        "event_type": "sanctions",
        "severity": 4,
        "articles": [
            {
                "source_name": "Financial Times",
                "title": "US weighs updated thresholds on high-bandwidth memory and AI accelerator exports",
                "url": "https://www.ft.com/content/export-controls-example",
                "snippet": "Proposed rules target advanced packaging bottlenecks and high-density interconnect shipments to restricted entities.",
            }
        ],
    },
    {
        "cluster_key": "evt-eu-critical-minerals-2026",
        "title": "European Union Finalizes Critical Raw Materials Subsidy & Procurement Framework",
        "summary": "New regulation targets 10% domestic extraction and 40% processing of strategic battery metals by 2030, offering expedited permitting for EV and grid suppliers.",
        "region": "Europe",
        "sectors": ["Consumer Discretionary", "Industrials"],
        "commodities": ["Lithium", "Cobalt", "Nickel"],
        "event_type": "policy",
        "severity": 3,
        "articles": [
            {
                "source_name": "Politico EU",
                "title": "Brussels clears fast-track permits for domestic lithium and battery refining",
                "url": "https://www.politico.eu/article/critical-raw-materials-example",
                "snippet": "Automakers and grid storage developers gain incentives for non-concentrated mineral sourcing under the 2030 framework.",
            }
        ],
    },
    {
        "cluster_key": "evt-opec-supply-2026",
        "title": "OPEC+ Signals Gradual Output Adjustments Amid Refining Margin Shifts",
        "summary": "Producer coalition outlines conditional quota extensions while North American shale output reaches record seasonal highs, creating mixed crude price volatility.",
        "region": "Middle East",
        "sectors": ["Energy", "Industrials"],
        "commodities": ["Crude Oil", "Natural Gas"],
        "event_type": "policy",
        "severity": 3,
        "articles": [
            {
                "source_name": "WSJ",
                "title": "OPEC+ weighs Q1 quota discipline against rising Atlantic Basin supply",
                "url": "https://www.wsj.com/articles/opec-supply-example",
                "snippet": "Brent crude hovered near $78/bbl as traders balanced Middle East geopolitical risk premiums against non-OPEC production.",
            }
        ],
    },
]

STATIC_EXPOSURES = {
    "NVDA": [
        ("supplier", "TSMC / East Asia Foundry", 0.72, "Item 1A 10-K: Substantial reliance on third-party foundries in Taiwan for wafer fabrication and CoWoS packaging."),
        ("region", "East Asia", 0.22, "Note 14 Segment Info: ~22% of revenue billed to customers in East Asia / China & Taiwan."),
        ("sector", "Semiconductors", 0.90, "Item 1 Business: Core revenue derived from accelerated computing and data center GPUs."),
    ],
    "AAPL": [
        ("region", "East Asia", 0.19, "10-K Geographic Revenue: Greater China accounted for ~19% of net sales."),
        ("commodity", "Container Freight", 0.28, "Item 1A Risk Factors: Global air and ocean freight dependencies for consumer hardware assembly."),
        ("sector", "Technology", 0.85, "Item 1 Business: Consumer hardware and services ecosystem."),
    ],
    "TSLA": [
        ("commodity", "Lithium", 0.40, "10-K Supply Chain: Battery cell cost structure sensitive to lithium carbonate and nickel pricing."),
        ("region", "Europe", 0.20, "10-K Geographic Mix: Gigafactory Berlin-Brandenburg serves European EV deliveries."),
        ("commodity", "Container Freight", 0.22, "Item 1A: Component shipments between Asia, Europe, and North America."),
    ],
    "XOM": [
        ("commodity", "Crude Oil", 0.82, "10-K Upstream Segment: Earnings directly levered to Brent and WTI crude benchmarks."),
        ("region", "Middle East", 0.18, "10-K Upstream Operations: Joint ventures and LNG shipping routes transiting Middle East."),
        ("sector", "Energy", 0.95, "Integrated oil, gas, and petrochemicals operations."),
    ],
    "CVX": [
        ("commodity", "Crude Oil", 0.78, "10-K Upstream: Global crude oil and natural gas exploration & production."),
        ("sector", "Energy", 0.90, "Integrated energy producer."),
    ],
    "AMD": [
        ("supplier", "TSMC / East Asia Foundry", 0.65, "10-K Item 1A: Advanced node CPUs and GPUs fabricated at TSMC in East Asia."),
        ("sector", "Semiconductors", 0.88, "High-performance computing and data center processors."),
    ],
    "BA": [
        ("commodity", "Container Freight", 0.25, "10-K Supply Chain: Global aerospace tier-1/tier-2 supplier logistics."),
        ("sector", "Industrials", 0.85, "Commercial airplanes and defense systems."),
    ],
}


async def seed_demo():
    await create_all_tables()
    async with AsyncSessionLocal() as db:
        now = datetime.now(timezone.utc)
        today = date.today()

        # 1. Seed 30-day prices & 4 quarters of fundamentals for key tickers
        for ticker, (base_price, chg_pct, mkt_cap) in SAMPLE_PRICES.items():
            res = await db.execute(select(Company).where(Company.ticker == ticker))
            comp = res.scalar_one_or_none()
            if not comp:
                continue
            comp.market_cap_usd = mkt_cap

            # Ensure in default watchlist
            wl_id = uuid.UUID("00000000-0000-0000-0000-000000000002")
            existing_wl = await db.execute(
                select(WatchlistItem).where(WatchlistItem.watchlist_id == wl_id, WatchlistItem.company_id == comp.id)
            )
            if not existing_wl.scalar_one_or_none():
                db.add(WatchlistItem(watchlist_id=wl_id, company_id=comp.id))

            # Price history (10 days)
            prev_price = round(base_price / (1 + chg_pct / 100), 4)
            for d_offset in range(10):
                t_date = today - timedelta(days=d_offset)
                px = base_price if d_offset == 0 else (prev_price if d_offset == 1 else round(prev_price * (1 - 0.004 * d_offset), 4))
                existing_px = await db.execute(
                    select(Price).where(Price.company_id == comp.id, Price.trade_date == t_date)
                )
                if not existing_px.scalar_one_or_none():
                    db.add(
                        Price(
                            company_id=comp.id,
                            trade_date=t_date,
                            open=px,
                            high=round(px * 1.01, 4),
                            low=round(px * 0.99, 4),
                            close=px,
                            adj_close=px,
                            volume=25_000_000,
                            source="demo_seed",
                            fetched_at=now,
                        )
                    )

            # 4 Quarters of fundamentals
            q_rev = int(mkt_cap * 0.015)
            for q_idx, q_label in enumerate(["2026Q3", "2026Q2", "2026Q1", "2025Q4"]):
                existing_f = await db.execute(
                    select(FundamentalsQuarterly).where(
                        FundamentalsQuarterly.company_id == comp.id,
                        FundamentalsQuarterly.fiscal_period == q_label,
                    )
                )
                if not existing_f.scalar_one_or_none():
                    db.add(
                        FundamentalsQuarterly(
                            company_id=comp.id,
                            fiscal_period=q_label,
                            period_end=today - timedelta(days=90 * (q_idx + 1)),
                            revenue_usd=q_rev,
                            gross_profit_usd=int(q_rev * 0.62),
                            ebitda_usd=int(q_rev * 0.34),
                            net_income_usd=int(q_rev * 0.24),
                            total_debt_usd=int(mkt_cap * 0.08),
                            cash_usd=int(mkt_cap * 0.05),
                            fcf_usd=int(q_rev * 0.22),
                            shares_diluted=int(mkt_cap / base_price),
                            metrics_json={},
                            fetched_at=now,
                        )
                    )

        # 2. Seed Events & Articles
        event_objs = []
        for ev_data in DEMO_EVENTS:
            res = await db.execute(select(Event).where(Event.cluster_key == ev_data["cluster_key"]))
            ev = res.scalar_one_or_none()
            if not ev:
                ev = Event(
                    id=uuid.uuid4(),
                    cluster_key=ev_data["cluster_key"],
                    title=ev_data["title"],
                    summary=ev_data["summary"],
                    region=ev_data["region"],
                    sectors=ev_data["sectors"],
                    commodities=ev_data["commodities"],
                    event_type=ev_data["event_type"],
                    severity=ev_data["severity"],
                    first_seen_at=now - timedelta(hours=18),
                    last_updated_at=now,
                )
                db.add(ev)
                await db.flush()

            for art in ev_data["articles"]:
                u_hash = hashlib.sha256(art["url"].encode()).hexdigest()
                existing_art = await db.execute(select(EventArticle).where(EventArticle.url_hash == u_hash))
                if not existing_art.scalar_one_or_none():
                    db.add(
                        EventArticle(
                            id=uuid.uuid4(),
                            event_id=ev.id,
                            url_hash=u_hash,
                            url=art["url"],
                            source_name=art["source_name"],
                            title=art["title"],
                            snippet=art["snippet"],
                            published_at=now - timedelta(hours=6),
                            ingested_at=now,
                        )
                    )
            event_objs.append(ev)

        # 3. Seed Static Exposures & Compute Event-to-Company Exposures
        for ticker, dims in STATIC_EXPOSURES.items():
            res = await db.execute(select(Company).where(Company.ticker == ticker))
            comp = res.scalar_one_or_none()
            if not comp:
                continue

            static_dicts = []
            for dim_type, dim_val, weight, quote in dims:
                existing_s = await db.execute(
                    select(CompanyExposureStatic).where(
                        CompanyExposureStatic.company_id == comp.id,
                        CompanyExposureStatic.dimension_type == dim_type,
                        CompanyExposureStatic.dimension_value == dim_val,
                    )
                )
                if not existing_s.scalar_one_or_none():
                    db.add(
                        CompanyExposureStatic(
                            id=uuid.uuid4(),
                            company_id=comp.id,
                            dimension_type=dim_type,
                            dimension_value=dim_val,
                            weight=weight,
                            evidence_quote=quote,
                            updated_at=now,
                        )
                    )
                static_dicts.append({"dimension_type": dim_type, "dimension_value": dim_val, "weight": weight, "quote": quote})

            for ev in event_objs:
                ev_dims = {
                    "region": [ev.region],
                    "sector": ev.sectors or [],
                    "commodity": ev.commodities or [],
                    "supplier": ["TSMC / East Asia Foundry"] if ev.region == "East Asia" else [],
                }
                exp_res = compute_exposure_score(static_dicts, ev_dims, ev.severity)
                if exp_res.exposure_score > 0:
                    existing_exp = await db.execute(
                        select(Exposure).where(Exposure.event_id == ev.id, Exposure.company_id == comp.id)
                    )
                    if not existing_exp.scalar_one_or_none():
                        top_quote = static_dicts[0]["quote"]
                        db.add(
                            Exposure(
                                id=uuid.uuid4(),
                                event_id=ev.id,
                                company_id=comp.id,
                                exposure_score=exp_res.exposure_score,
                                direction=exp_res.direction,
                                channels=exp_res.channels,
                                evidence_json={"summary": f"{exp_res.rationale} {top_quote}"},
                                computed_at=now,
                            )
                        )

        await db.commit()
        print("Demo prices, fundamentals, events, articles, and exposures seeded successfully.")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_demo())
