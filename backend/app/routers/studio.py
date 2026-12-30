"""AI Studio API: RAG folder, Gen AI chat, article/report/PDF writers, graphs, and mind maps."""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import Response
from pydantic import BaseModel
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.db import Company, Event, Exposure, Price
from app.agents.rag_folder import (
    save_document,
    list_documents,
    delete_document,
    search_documents,
)
from app.agents.studio import (
    generate_answer,
    generate_article,
    generate_studio_report,
    build_graph_payload,
    build_mindmap,
)
from app.utils.pdf import markdown_to_pdf_bytes

router = APIRouter()


class RagNoteRequest(BaseModel):
    filename: str
    content: str


class RagSearchRequest(BaseModel):
    query: str
    top_k: int = 4


class GenerateRequest(BaseModel):
    prompt: str
    top_k: int = 4


class ArticleRequest(BaseModel):
    topic: str
    tone: str = "plain-english"
    ticker: str | None = None


class ReportRequest(BaseModel):
    title: str
    ticker: str | None = None


class PdfExportRequest(BaseModel):
    title: str
    markdown: str


class GraphRequest(BaseModel):
    mode: str = "exposures"  # 'exposures' | 'prices' | 'events_severity'
    ticker: str | None = "NVDA"
    chart_type: str = "bar"  # 'bar' | 'line' | 'area'


class MindMapRequest(BaseModel):
    topic: str
    ticker: str | None = None


async def _gather_db_context(db: AsyncSession, ticker: str | None = None) -> list[str]:
    """Pull a few concise facts from Postgres/SQLite to ground articles & reports."""
    lines: list[str] = []
    if ticker:
        comp = (await db.execute(select(Company).where(Company.ticker == ticker.upper()))).scalar_one_or_none()
        if comp:
            lines.append(f"Company: {comp.name} ({comp.ticker}), sector: {comp.sector}.")
            exps = (
                await db.execute(
                    select(Exposure, Event)
                    .join(Event, Exposure.event_id == Event.id)
                    .where(Exposure.company_id == comp.id)
                    .order_by(desc(Exposure.exposure_score))
                    .limit(3)
                )
            ).all()
            for exp, ev in exps:
                lines.append(f"Event '{ev.title}' ({ev.region}) scores {float(exp.exposure_score):.1f}/100 ({exp.direction}) for {comp.ticker}.")
    if not lines:
        events = (await db.execute(select(Event).order_by(desc(Event.severity)).limit(3))).scalars().all()
        for ev in events:
            lines.append(f"Active event: {ev.title} ({ev.region}, severity {ev.severity}/5).")
    return lines


@router.get("/rag/files")
async def rag_list_files():
    return {"files": list_documents()}


@router.post("/rag/notes", status_code=201)
async def rag_add_note(body: RagNoteRequest):
    if not body.content.strip():
        raise HTTPException(status_code=400, detail="Content cannot be empty")
    try:
        saved = save_document(body.filename, body.content)
        return saved
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/rag/upload", status_code=201)
async def rag_upload_file(file: UploadFile = File(...)):
    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")
    if len(raw) > 2 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large (max 2 MB)")
    try:
        text = raw.decode("utf-8", errors="replace")
        saved = save_document(file.filename or "note.txt", text)
        return saved
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/rag/files/{filename}")
async def rag_delete_file(filename: str):
    try:
        removed = delete_document(filename)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    if not removed:
        raise HTTPException(status_code=404, detail="File not found")
    return {"deleted": True, "filename": filename}


@router.post("/rag/search")
async def rag_search(body: RagSearchRequest):
    return {"query": body.query, "results": search_documents(body.query, top_k=body.top_k)}


@router.post("/generate")
async def studio_generate(body: GenerateRequest):
    if not body.prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt cannot be empty")
    return await generate_answer(body.prompt, top_k=body.top_k)


@router.post("/article")
async def studio_article(body: ArticleRequest, db: AsyncSession = Depends(get_db)):
    if not body.topic.strip():
        raise HTTPException(status_code=400, detail="Topic cannot be empty")
    facts = await _gather_db_context(db, body.ticker)
    return await generate_article(body.topic, tone=body.tone, db_context=facts)


@router.post("/report")
async def studio_report(body: ReportRequest, db: AsyncSession = Depends(get_db)):
    if not body.title.strip():
        raise HTTPException(status_code=400, detail="Title cannot be empty")
    facts = await _gather_db_context(db, body.ticker)
    return await generate_studio_report(body.title, db_context=facts)


@router.post("/pdf")
async def studio_export_pdf(body: PdfExportRequest):
    if not body.title.strip() or not body.markdown.strip():
        raise HTTPException(status_code=400, detail="Title and markdown are required")
    pdf_bytes = markdown_to_pdf_bytes(body.title, body.markdown)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="geolens-studio.pdf"'},
    )


@router.post("/graph")
async def studio_graph(body: GraphRequest, db: AsyncSession = Depends(get_db)):
    mode = body.mode.lower()
    if mode == "prices" and body.ticker:
        comp = (await db.execute(select(Company).where(Company.ticker == body.ticker.upper()))).scalar_one_or_none()
        if not comp:
            raise HTTPException(status_code=404, detail="Company not found")
        prices = (
            await db.execute(select(Price).where(Price.company_id == comp.id).order_by(Price.trade_date).limit(30))
        ).scalars().all()
        points = [{"label": str(p.trade_date)[5:], "value": float(p.adj_close)} for p in prices]
        return build_graph_payload(f"{comp.ticker} Recent Prices ($)", points, chart_type=body.chart_type or "line")

    if mode == "events_severity":
        events = (await db.execute(select(Event).order_by(desc(Event.severity)).limit(8))).scalars().all()
        points = [{"label": ev.title[:22], "value": float(ev.severity)} for ev in events]
        return build_graph_payload("Active Event Severity (1-5)", points, chart_type=body.chart_type or "bar")

    # Default: exposure scores for ticker
    ticker = (body.ticker or "NVDA").upper()
    comp = (await db.execute(select(Company).where(Company.ticker == ticker))).scalar_one_or_none()
    if not comp:
        raise HTTPException(status_code=404, detail="Company not found")
    rows = (
        await db.execute(
            select(Exposure, Event)
            .join(Event, Exposure.event_id == Event.id)
            .where(Exposure.company_id == comp.id)
            .order_by(desc(Exposure.exposure_score))
        )
    ).all()
    points = [{"label": ev.title[:22], "value": float(exp.exposure_score)} for exp, ev in rows]
    return build_graph_payload(f"{comp.ticker} Event Exposure Scores", points, chart_type=body.chart_type or "bar")


@router.post("/mindmap")
async def studio_mindmap(body: MindMapRequest, db: AsyncSession = Depends(get_db)):
    if not body.topic.strip():
        raise HTTPException(status_code=400, detail="Topic cannot be empty")

    branches = []
    if body.ticker:
        comp = (await db.execute(select(Company).where(Company.ticker == body.ticker.upper()))).scalar_one_or_none()
        if comp:
            branches.append({"label": f"Company ({comp.ticker})", "children": [comp.name, comp.sector or "Equities"]})
            rows = (
                await db.execute(
                    select(Exposure, Event)
                    .join(Event, Exposure.event_id == Event.id)
                    .where(Exposure.company_id == comp.id)
                    .order_by(desc(Exposure.exposure_score))
                    .limit(4)
                )
            ).all()
            if rows:
                branches.append(
                    {
                        "label": "Exposed Events",
                        "children": [f"{ev.region}: {ev.title[:28]} ({float(exp.exposure_score):.0f})" for exp, ev in rows],
                    }
                )

    events = (await db.execute(select(Event).order_by(desc(Event.severity)).limit(4))).scalars().all()
    if events:
        regions = sorted({ev.region for ev in events})
        branches.append({"label": "Regions", "children": regions})
        sectors = sorted({s for ev in events for s in (ev.sectors or [])})[:5]
        if sectors:
            branches.append({"label": "Affected Sectors", "children": sectors})

    rag_hits = search_documents(body.topic, top_k=3)
    if rag_hits:
        branches.append({"label": "RAG Sources", "children": [f"{h['filename']} [{h['citation_key']}]" for h in rag_hits]})

    return build_mindmap(body.topic, branches)
