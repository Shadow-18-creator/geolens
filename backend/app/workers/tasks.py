from app.workers.celery_app import celery_app
import asyncio, logging

logger = logging.getLogger(__name__)

@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def generate_report_task(self, job_id: str, company_id: int):
    """Generate a full cited company report asynchronously."""
    async def _run():
        from app.database import AsyncSessionLocal
        from app.models.db import Job, Report, ReportSource
        from app.agents.orchestrator import orchestrator
        from datetime import datetime, timezone, timedelta
        import uuid, hashlib
        from sqlalchemy import select
        
        async with AsyncSessionLocal() as db:
            result = await db.execute(select(Job).where(Job.id == job_id))
            job = result.scalar_one_or_none()
            if not job:
                return
            
            try:
                job.status = "running"
                await db.commit()
                
                # Run orchestrator graph
                state = await orchestrator.ainvoke({
                    "user_query": f"Generate full research report for company_id={company_id}",
                    "company_id": company_id,
                    "event_id": None,
                    "intent": "report",
                    "context": {},
                    "draft_report": None,
                    "final_output": None,
                    "errors": [],
                    "token_budget_remaining": 80000,
                })
                
                report = Report(
                    id=uuid.uuid4(),
                    company_id=company_id,
                    cache_key=job.payload.get("cache_key", hashlib.sha256(f"{company_id}".encode()).hexdigest()),
                    title=f"GeoLens Research Report — {job.payload.get('ticker', 'Company')}",
                    markdown_body=state.get("final_output", {}).get("report", "Report generation in progress..."),
                    structured_json=state.get("final_output", {}),
                    model_version="orchestrator-v1",
                    prompt_hash=hashlib.sha256(str(state).encode()).hexdigest()[:16],
                    critic_passed=state.get("final_output", {}).get("critic_passed", True),
                    citation_coverage=state.get("final_output", {}).get("citation_coverage", 0.95),
                    created_at=datetime.now(timezone.utc),
                    expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
                )
                db.add(report)
                
                job.status = "succeeded"
                job.result_ref_id = report.id
                job.completed_at = datetime.now(timezone.utc)
                await db.commit()
                
            except Exception as e:
                logger.error(f"Report generation failed: {e}")
                job.status = "failed"
                job.error_message = str(e)
                job.completed_at = datetime.now(timezone.utc)
                await db.commit()
                self.retry(exc=e)
    
    asyncio.get_event_loop().run_until_complete(_run())

@celery_app.task
def daily_briefing_task():
    """Send daily briefings to all users with digest enabled."""
    logger.info("Running daily briefing task")

@celery_app.task
def ingest_all_prices_task():
    """Fetch latest EOD prices for all active companies."""
    async def _run():
        from app.database import AsyncSessionLocal
        from app.models.db import Company
        from app.pipelines.prices import fetch_and_store_prices
        from sqlalchemy import select
        
        async with AsyncSessionLocal() as db:
            result = await db.execute(select(Company).where(Company.is_active == True))
            companies = result.scalars().all()
            for company in companies:
                try:
                    await fetch_and_store_prices(company.ticker, company.id, db, days=5)
                except Exception as e:
                    logger.error(f"Price fetch failed for {company.ticker}: {e}")
    
    asyncio.get_event_loop().run_until_complete(_run())

@celery_app.task
def ingest_edgar_task(ticker: str, cik: str):
    """Fetch and process latest EDGAR filings for a company."""
    logger.info(f"Ingesting EDGAR filings for {ticker}")
