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
from app.agents.orchestrator import run_report_swarm
from app.utils.pdf import markdown_to_pdf_bytes
from datetime import datetime, timezone, timedelta
import uuid
import hashlib
import logging

logger = logging.getLogger(__name__)
router = APIRouter()
jobs_router = APIRouter()


async def _generate_report_in_process(job_id: str, company_id: int, ticker: str, cache_key: str):
    """Run the parallel agent swarm in the background and save the cited report."""
    async with AsyncSessionLocal() as db:
        job_uuid = uuid.UUID(job_id)
        job = (await db.execute(select(Job).where(Job.id == job_uuid))).scalar_one_or_none()
        if not job:
            return

        try:
            job.status = "running"
            await db.commit()

            company = (await db.execute(select(Company).where(Company.id == company_id))).scalar_one_or_none()
            if not company:
                raise ValueError("Company not found")

            prices = (
                await db.execute(select(Price).where(Price.company_id == company_id).order_by(desc(Price.trade_date)).limit(5))
            ).scalars().all()
            fundamentals = (
                await db.execute(
                    select(FundamentalsQuarterly)
                    .where(FundamentalsQuarterly.company_id == company_id)
                    .order_by(desc(FundamentalsQuarterly.period_end))
                    .limit(20)
                )
            ).scalars().all()
            exposures = (
                await db.execute(
                    select(Exposure, Event)
                    .join(Event, Exposure.event_id == Event.id)
                    .where(Exposure.company_id == company_id)
                    .order_by(desc(Exposure.exposure_score))
                )
            ).all()

            swarm_out = await run_report_swarm(company, prices, fundamentals, exposures)
            critic_res = swarm_out["critic"]

            existing_rep = (await db.execute(select(Report).where(Report.cache_key == cache_key))).scalar_one_or_none()
            if existing_rep:
                await db.delete(existing_rep)
                await db.flush()

            report = Report(
                id=uuid.uuid4(),
                company_id=company_id,
                cache_key=cache_key,
                title=swarm_out["title"],
                markdown_body=swarm_out["markdown_body"],
                structured_json={
                    "ticker": company.ticker,
                    "critic": critic_res,
                    "agent_trace": swarm_out["agent_trace"],
                    "total_duration_ms": swarm_out["total_duration_ms"],
                },
                model_version=swarm_out["model_version"],
                prompt_hash=hashlib.sha256(swarm_out["markdown_body"].encode()).hexdigest()[:16],
                critic_passed=critic_res["passed"],
                citation_coverage=round(critic_res["citation_coverage"] * 100, 2),
                created_at=datetime.now(timezone.utc),
                expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
            )
            db.add(report)
            await db.flush()

            for src in swarm_out["sources"]:
                db.add(
                    ReportSourceModel(
                        report_id=report.id,
                        citation_key=src["citation_key"],
                        source_type=src["source_type"],
                        source_id=src["source_id"],
                        title=src["title"],
                        url=src["url"],
                        excerpt=src["excerpt"],
                    )
                )

            job.status = "succeeded"
            job.result_ref_id = report.id
            job.completed_at = datetime.now(timezone.utc)
            await db.commit()
        except Exception as e:
            logger.exception(f"Report swarm failed: {e}")
            job.status = "failed"
            job.error_message = str(e)
            job.completed_at = datetime.now(timezone.utc)
            await db.commit()


@router.get("/")
async def list_reports(limit: int = 20, db: AsyncSession = Depends(get_db)):
    rows = (
        await db.execute(
            select(Report, Company)
            .join(Company, Report.company_id == Company.id)
            .order_by(desc(Report.created_at))
            .limit(limit)
        )
    ).all()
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
    company = (await db.execute(select(Company).where(Company.ticker == ticker.upper()))).scalar_one_or_none()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    cache_key = hashlib.sha256(f"{company.id}:{company.ticker}".encode()).hexdigest()
    if not force_refresh:
        cached_report = (
            await db.execute(
                select(Report).where(Report.cache_key == cache_key, Report.expires_at > datetime.now(timezone.utc))
            )
        ).scalar_one_or_none()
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

    job = (await db.execute(select(Job).where(Job.id == job_uuid))).scalar_one_or_none()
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

    report = (await db.execute(select(Report).where(Report.id == rep_uuid))).scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    sources = (await db.execute(select(ReportSourceModel).where(ReportSourceModel.report_id == report.id))).scalars().all()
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

    report = (await db.execute(select(Report).where(Report.id == rep_uuid))).scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    pdf_bytes = markdown_to_pdf_bytes(report.title, report.markdown_body)
    filename = f"geolens-report-{report_id[:8]}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
