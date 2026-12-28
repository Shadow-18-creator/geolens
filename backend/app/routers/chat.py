from fastapi import APIRouter, Depends, Request
from sse_starlette.sse import EventSourceResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.database import get_db
from app.models.db import Company, Event, Exposure, Price
from app.schemas.chat import ChatRequest
import asyncio
import json

router = APIRouter()


@router.post("/stream")
async def chat_stream(body: ChatRequest, request: Request, db: AsyncSession = Depends(get_db)):
    async def event_generator():
        try:
            yield {"event": "status", "data": json.dumps({"message": "Searching companies, filings, and event exposures..."})}
            await asyncio.sleep(0.05)

            q_lower = body.question.lower()

            # Match mentioned companies in the question
            comp_res = await db.execute(select(Company).where(Company.is_active == True))
            all_companies = comp_res.scalars().all()
            matched_companies = [
                c for c in all_companies
                if c.ticker.lower() in q_lower or c.name.split()[0].lower() in q_lower
            ]
            if not matched_companies and body.company_ticker:
                matched_companies = [c for c in all_companies if c.ticker == body.company_ticker.upper()]

            # Fetch top relevant events
            ev_res = await db.execute(select(Event).order_by(desc(Event.severity), desc(Event.last_updated_at)).limit(5))
            events = ev_res.scalars().all()

            citations = []
            lines = []

            if matched_companies:
                for idx, comp in enumerate(matched_companies[:3], start=1):
                    p_res = await db.execute(
                        select(Price).where(Price.company_id == comp.id).order_by(desc(Price.trade_date)).limit(1)
                    )
                    latest_p = p_res.scalar_one_or_none()
                    price_txt = f"${float(latest_p.adj_close):,.2f}" if latest_p else "price not yet synced"

                    exp_res = await db.execute(
                        select(Exposure, Event)
                        .join(Event, Exposure.event_id == Event.id)
                        .where(Exposure.company_id == comp.id)
                        .order_by(desc(Exposure.exposure_score))
                        .limit(3)
                    )
                    exps = exp_res.all()

                    c_key = f"S{len(citations) + 1}"
                    citations.append({
                        "key": c_key,
                        "title": f"{comp.ticker} ({comp.name}) — Profile & Market Close",
                        "url": f"/company/{comp.ticker}",
                    })
                    lines.append(f"**{comp.name} ({comp.ticker})** [{c_key}] (Sector: {comp.sector}, Latest Close: {price_txt}):")

                    if exps:
                        for exp, ev in exps:
                            e_key = f"S{len(citations) + 1}"
                            summary = (exp.evidence_json or {}).get("summary", ev.summary)
                            citations.append({
                                "key": e_key,
                                "title": f"{ev.title} ({ev.region})",
                                "url": f"/events/{ev.id}",
                            })
                            lines.append(
                                f"- **{ev.title}** (Exposure: **{float(exp.exposure_score):.1f}/100**, Direction: *{exp.direction}*): {summary} [{e_key}]"
                            )
                    else:
                        lines.append("- No direct high-severity event exposures currently mapped in the database.")
                    lines.append("")
            else:
                lines.append("Here is a summary of the highest-severity geopolitical events currently tracked in GeoLens:\n")
                for ev in events[:3]:
                    e_key = f"S{len(citations) + 1}"
                    citations.append({
                        "key": e_key,
                        "title": f"{ev.title} ({ev.region}, Severity {ev.severity}/5)",
                        "url": f"/events/{ev.id}",
                    })
                    lines.append(f"- **{ev.title}** ({ev.region}, Severity {ev.severity}/5): {ev.summary} [{e_key}]")
                lines.append("")

            lines.append("*Note: This response is synthesized from verified database records for research and analysis only — not investment advice.*")
            full_answer = "\n".join(lines)

            # Stream citations first
            for cit in citations:
                if await request.is_disconnected():
                    break
                yield {"event": "citation", "data": json.dumps(cit)}

            # Stream tokens in small chunks for smooth UI rendering
            words = full_answer.split(" ")
            chunk_size = 4
            for i in range(0, len(words), chunk_size):
                if await request.is_disconnected():
                    break
                chunk = " ".join(words[i:i + chunk_size])
                if i + chunk_size < len(words):
                    chunk += " "
                yield {"event": "token", "data": json.dumps({"text": chunk})}
                await asyncio.sleep(0.025)

            yield {
                "event": "done",
                "data": json.dumps({
                    "confidence": "high" if citations else "medium",
                    "disclaimer": "Research only, not investment advice.",
                    "sources_count": len(citations),
                }),
            }
        except Exception as e:
            yield {"event": "error", "data": json.dumps({"message": str(e)})}

    return EventSourceResponse(event_generator())
