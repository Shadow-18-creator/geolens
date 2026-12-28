from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.database import get_db, AsyncSessionLocal
from app.models.db import (
    Company,
    Report,
    ReportSource as ReportSourceModel,
    Job,
    Price,
    FundamentalsQuarterly,
    Exposure,
    Event,
)
from app.schemas.report import ReportResponse, JobStatus, ReportSource
from app.agents.fundamentals import compute_ratios
from app.agents.critic import critique_report
from app.utils.pdf import markdown_to_pdf_bytes
from datetime import datetime, timezone, timedelta
import uuid
import hashlib
import logging

logger = logging.getLogger(__name__)
router = APIRouter()
jobs_router = APIRouter()


async def _generate_report_in_process(job_id: str, company_id: int, ticker: str, cache_key: str):
    """Run report generation in-process using FastAPI BackgroundTasks (no Celery/Redis required)."""
    async with AsyncSessionLocal() as db:
        job_uuid = uuid.UUID(job_id)
        result = await db.execute(select(Job).where(Job.id == job_uuid))
        job = result.scalar_one_or_none()
        if not job:
            return

        try:
            job.status = "running"
            await db.commit()

            comp_res = await db.execute(select(Company).where(Company.id == company_id))
            company = comp_res.scalar_one_or_none()
            if not company:
                raise ValueError("Company not found")

            prices_res = await db.execute(
                select(Price).where(Price.company_id == company_id).order_by(desc(Price.trade_date)).limit(5)
            )
            prices = prices_res.scalars().all()
            latest_price = float(prices[0].adj_close) if prices else None

            fund_res = await db.execute(
                select(FundamentalsQuarterly)
                .where(FundamentalsQuarterly.company_id == company_id)
                .order_by(desc(FundamentalsQuarterly.period_end))
                .limit(20)
            )
            fundamentals = fund_res.scalars().all()
            ratios = compute_ratios(fundamentals, prices) if fundamentals else None

            exp_res = await db.execute(
                select(Exposure, Event)
                .join(Event, Exposure.event_id == Event.id)
                .where(Exposure.company_id == company_id)
                .order_by(desc(Exposure.exposure_score))
            )
            exposures = exp_res.all()

            sources_data = []
            # S1: Fundamentals & Price
            price_str = f"${latest_price:,.2f}" if latest_price else "N/A"
            ratio_summary = (
                f"P/E TTM: {ratios.pe_ttm or 'N/M'}, Gross Margin: {ratios.gross_margin_pct or 'N/A'}%, "
                f"FCF Margin: {ratios.fcf_margin_pct or 'N/A'}%, Debt/Equity: {ratios.debt_to_equity or 'N/A'}"
                if ratios
                else "No quarterly fundamentals ingested yet."
            )
            sources_data.append({
                "citation_key": "S1",
                "source_type": "fundamentals",
                "source_id": f"company:{company.ticker}",
                "title": f"{company.ticker} Verified Fundamentals & EOD Price",
                "url": f"https://www.sec.gov/edgar/browse/?CIK={company.cik or ''}",
                "excerpt": f"Latest EOD Price: {price_str}. {ratio_summary}",
            })

            # S2+: Geopolitical Exposures
            exposure_lines = []
            for idx, (exp, ev) in enumerate(exposures[:5], start=2):
                key = f"S{idx}"
                ev_summary = (exp.evidence_json or {}).get("summary", ev.summary)
                sources_data.append({
                    "citation_key": key,
                    "source_type": "event_article",
                    "source_id": str(ev.id),
                    "title": f"{ev.title} ({ev.region}, Severity {ev.severity}/5)",
                    "url": f"/events/{ev.id}",
                    "excerpt": ev_summary,
                })
                exposure_lines.append(
                    f"- **{ev.title}** ({ev.region}, Severity {ev.severity}/5) — Exposure Score: **{float(exp.exposure_score):.1f}/100** ({exp.direction}). {ev_summary} [{key}]"
                )

            if not exposure_lines:
                exposure_lines.append(
                    "- No active high-severity geopolitical events currently mapped to this ticker in the database [S1]."
                )

            markdown_body = f"""# {company.name} ({company.ticker}) — Geopolitical & Fundamental Research Brief

## 1. Executive Summary
{company.name} ({company.ticker}) operates in the **{company.sector or 'Public Equities'}** sector ({company.industry or 'General'}). As of the latest market close, {company.ticker} traded at **{price_str}** [S1]. This brief synthesizes deterministic financial health metrics alongside active geopolitical and supply-chain event exposures [S1].

## 2. Deterministic Financial Health
All quantitative metrics below are computed directly from stored financial records [S1]:
- **Latest Price:** {price_str} [S1]
- **P/E (TTM):** {ratios.pe_ttm if ratios and ratios.pe_ttm else 'N/M'} [S1]
- **EV / EBITDA:** {ratios.ev_ebitda if ratios and ratios.ev_ebitda else 'N/M'} [S1]
- **Gross Margin (TTM):** {f'{ratios.gross_margin_pct}%' if ratios and ratios.gross_margin_pct is not None else 'N/A'} [S1]
- **FCF Margin (TTM):** {f'{ratios.fcf_margin_pct}%' if ratios and ratios.fcf_margin_pct is not None else 'N/A'} [S1]
- **Debt / Equity Proxy:** {ratios.debt_to_equity if ratios and ratios.debt_to_equity is not None else 'N/A'} [S1]

## 3. Geopolitical & Supply-Chain Exposure Map
{chr(10).join(exposure_lines)}

## 4. Analytical Outlook & Uncertainty
GeoLens monitors SEC EDGAR filings and GDELT event clusters continuously. Any shift in regional trade policy, freight routing, or commodity input costs could alter the exposure weights above [S1].

---
*Disclaimer: This report is generated for research and educational purposes only. It does not constitute investment advice or a recommendation to buy or sell any security.*
"""

            critic_res = await critique_report(markdown_body, sources_data)

            # Upsert / replace existing cache_key if force_refresh
            existing_rep = await db.execute(select(Report).where(Report.cache_key == cache_key))
            old = existing_rep.scalar_one_or_none()
            if old:
                await db.delete(old)
                await db.flush()

            report = Report(
                id=uuid.uuid4(),
                company_id=company_id,
                cache_key=cache_key,
                title=f"{company.name} ({company.ticker}) — Geopolitical & Fundamental Brief",
                markdown_body=markdown_body,
                structured_json={"ticker": company.ticker, "critic": critic_res},
                model_version="geolens-deterministic-v1",
                prompt_hash=hashlib.sha256(markdown_body.encode()).hexdigest()[:16],
                critic_passed=critic_res["passed"],
                citation_coverage=round(critic_res["citation_coverage"] * 100, 2),
                created_at=datetime.now(timezone.utc),
                expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
            )
            db.add(report)
            await db.flush()

            for s in sources_data:
                db.add(
                    ReportSourceModel(
                        report_id=report.id,
                        citation_key=s["citation_key"],
                        source_type=s["source_type"],
                        source_id=s["source_id"],
                        title=s["title"],
                        url=s["url"],
                        excerpt=s["excerpt"],
                    )
                )

            job.status = "succeeded"
            job.result_ref_id = report.id
            job.completed_at = datetime.now(timezone.utc)
            await db.commit()
        except Exception as e:
            logger.exception(f"In-process report generation failed: {e}")
            job.status = "failed"
            job.error_message = str(e)
            job.completed_at = datetime.now(timezone.utc)
            await db.commit()


@router.get("/")
async def list_reports(limit: int = 20, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Report, Company)
        .join(Company, Report.company_id == Company.id)
        .order_by(desc(Report.created_at))
        .limit(limit)
    )
    rows = result.all()
    return [
        {
            "id": str(r.id),
            "company_id": r.company_id,
            "ticker": c.ticker,
            "company_name": c.name,
            "title": r.title,
            "critic_passed": r.critic_passed,
            "citation_coverage": float(r.citation_coverage) if r.citation_coverage else 0.0,
            "model_version": r.model_version,
            "created_at": r.created_at.isoformat(),
        }
        for r, c in rows
    ]


@router.post("/", status_code=202)
async def enqueue_report(
    ticker: str,
    force_refresh: bool = False,
    background_tasks: BackgroundTasks = None,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Company).where(Company.ticker == ticker.upper()))
    company = result.scalar_one_or_none()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    cache_key = hashlib.sha256(f"{company.id}:{company.ticker}".encode()).hexdigest()
    if not force_refresh:
        cached = await db.execute(
            select(Report).where(Report.cache_key == cache_key, Report.expires_at > datetime.now(timezone.utc))
        )
        cached_report = cached.scalar_one_or_none()
        if cached_report:
            return {"job_id": None, "status": "cached", "cached_report_id": str(cached_report.id)}

    job = Job(
        id=uuid.uuid4(),
        job_type="company_report",
        status="queued",
        payload={"company_id": company.id, "ticker": company.ticker, "cache_key": cache_key},
    )
    db.add(job)
    await db.commit()

    background_tasks.add_task(_generate_report_in_process, str(job.id), company.id, company.ticker, cache_key)

    return {
        "job_id": str(job.id),
        "status": "queued",
        "cached_report_id": None,
        "poll_url": f"/api/v1/jobs/{job.id}",
    }


@jobs_router.get("/{job_id}", response_model=JobStatus)
@router.get("/jobs/{job_id}", response_model=JobStatus)
async def get_job_status(job_id: str, db: AsyncSession = Depends(get_db)):
    try:
        job_uuid = uuid.UUID(job_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Invalid job ID")

    result = await db.execute(select(Job).where(Job.id == job_uuid))
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return JobStatus(
        job_id=str(job.id),
        status=job.status,
        progress_pct=100 if job.status == "succeeded" else (50 if job.status == "running" else 10),
        result_ref_id=str(job.result_ref_id) if job.result_ref_id else None,
        error_message=job.error_message,
        created_at=job.created_at,
    )


@router.get("/{report_id}", response_model=ReportResponse)
async def get_report(report_id: str, db: AsyncSession = Depends(get_db)):
    try:
        rep_uuid = uuid.UUID(report_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Invalid report ID")

    result = await db.execute(select(Report).where(Report.id == rep_uuid))
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    sources_result = await db.execute(select(ReportSourceModel).where(ReportSourceModel.report_id == report.id))
    sources = sources_result.scalars().all()
    return ReportResponse(
        id=str(report.id),
        company_id=report.company_id,
        title=report.title,
        markdown_body=report.markdown_body,
        sources=[
            ReportSource(
                citation_key=s.citation_key,
                source_type=s.source_type,
                title=s.title,
                url=s.url,
                excerpt=s.excerpt,
            )
            for s in sources
        ],
        critic_passed=report.critic_passed,
        citation_coverage=float(report.citation_coverage) if report.citation_coverage else None,
        model_version=report.model_version,
        created_at=report.created_at,
    )


@router.get("/{report_id}/pdf")
async def download_report_pdf(report_id: str, db: AsyncSession = Depends(get_db)):
    try:
        rep_uuid = uuid.UUID(report_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Invalid report ID")

    result = await db.execute(select(Report).where(Report.id == rep_uuid))
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    pdf_bytes = markdown_to_pdf_bytes(report.title, report.markdown_body)
    filename = f"geolens-report-{report_id[:8]}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
