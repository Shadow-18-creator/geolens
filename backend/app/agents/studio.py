"""Smart AI Studio generators: Gen AI text, articles, reports, graphs, and mind maps."""
import logging
import httpx
from app.config import settings
from app.agents.rag_folder import search_documents

logger = logging.getLogger(__name__)


async def _call_gen_ai(system_prompt: str, user_prompt: str) -> tuple[str | None, str]:
    """Call OpenAI or Gemini over HTTP if an API key is configured; else return (None, 'local')."""
    if settings.OPENAI_API_KEY:
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                resp = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {settings.OPENAI_API_KEY}"},
                    json={
                        "model": settings.CLASSIFIER_MODEL or "gpt-4o-mini",
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                        "temperature": 0.3,
                    },
                )
                resp.raise_for_status()
                text = resp.json()["choices"][0]["message"]["content"]
                return text, "openai"
        except Exception as e:
            logger.warning(f"OpenAI call failed, using local fallback: {e}")

    if settings.GOOGLE_API_KEY:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={settings.GOOGLE_API_KEY}"
            async with httpx.AsyncClient(timeout=30) as client:
                resp = await client.post(
                    url,
                    json={
                        "contents": [
                            {"parts": [{"text": f"{system_prompt}\n\n{user_prompt}"}]}
                        ]
                    },
                )
                resp.raise_for_status()
                text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
                return text, "gemini"
        except Exception as e:
            logger.warning(f"Gemini call failed, using local fallback: {e}")

    return None, "local-rag-engine"


def _rag_context_block(chunks: list[dict]) -> str:
    if not chunks:
        return "No matching files in RAG folder yet."
    return "\n".join(
        f"[{c['citation_key']}] ({c['filename']}): {c['excerpt']}" for c in chunks
    )


async def generate_answer(prompt: str, top_k: int = 4) -> dict:
    """General Gen AI Q&A grounded in the local RAG folder."""
    chunks = search_documents(prompt, top_k=top_k)
    context = _rag_context_block(chunks)

    ai_text, source = await _call_gen_ai(
        "You are GeoLens Assistant. Answer clearly in plain English using ONLY the provided context when available. Cite sources as [R1], [R2]. Never give buy/sell advice.",
        f"Question: {prompt}\n\nRAG Context:\n{context}",
    )

    if not ai_text:
        if chunks:
            bullets = "\n".join(f"- {c['excerpt']} [{c['citation_key']}]" for c in chunks)
            ai_text = (
                f"Here is what I found in your RAG folder for **\"{prompt}\"**:\n\n"
                f"{bullets}\n\n"
                "*Note: Add `OPENAI_API_KEY` or `GOOGLE_API_KEY` in `backend/.env` for full generative AI phrasing. Research only.*"
            )
        else:
            ai_text = (
                f"I searched your RAG folder for **\"{prompt}\"**, but no documents matched yet. "
                "Upload a `.txt`, `.md`, `.csv`, or `.json` note in the **RAG Folder** tab first.\n\n"
                "*Research only — not investment advice.*"
            )

    return {"answer": ai_text, "sources": chunks, "engine": source}


async def generate_article(topic: str, tone: str = "plain-english", db_context: list[str] | None = None) -> dict:
    """Write a structured, cited article combining RAG folder notes and GeoLens data."""
    chunks = search_documents(topic, top_k=5)
    rag_block = _rag_context_block(chunks)
    facts_block = "\n".join(f"- {f}" for f in (db_context or []))

    ai_text, source = await _call_gen_ai(
        f"Write a concise, engaging {tone} article with clear headings. Cite RAG sources as [R#] when used. Research only, never give buy/sell advice.",
        f"Topic: {topic}\n\nPlatform Facts:\n{facts_block}\n\nRAG Notes:\n{rag_block}",
    )

    if not ai_text:
        sections = [f"# {topic}", "", "## Overview"]
        sections.append(
            f"This article explores **{topic}** using notes from your local RAG folder and tracked market events."
        )
        if db_context:
            sections += ["", "## Key Market & Event Signals"] + [f"- {line}" for line in db_context]
        if chunks:
            sections += ["", "## Highlights From Your RAG Folder"]
            sections += [f"- {c['excerpt']} [{c['citation_key']}]" for c in chunks]
        sections += [
            "",
            "## Takeaway",
            "Keep tracking policy updates, supply-chain links, and primary company filings before drawing conclusions.",
            "",
            "*Disclaimer: For research and educational purposes only, not investment advice.*",
        ]
        ai_text = "\n".join(sections)

    return {
        "title": topic,
        "markdown": ai_text,
        "sources": chunks,
        "engine": source,
    }


async def generate_studio_report(title: str, db_context: list[str] | None = None) -> dict:
    """Build a polished multi-section report ready for PDF export."""
    article = await generate_article(title, tone="executive research", db_context=db_context)
    return {
        "title": f"{title} — GeoLens Studio Report",
        "markdown": article["markdown"],
        "sources": article["sources"],
        "engine": article["engine"],
    }


def build_graph_payload(
    title: str,
    data_points: list[dict],
    chart_type: str = "bar",
    x_key: str = "label",
    y_key: str = "value",
) -> dict:
    """Normalize series data into a clean chart spec for Recharts."""
    allowed_types = {"bar", "line", "area"}
    safe_type = chart_type if chart_type in allowed_types else "bar"
    cleaned = [
        {x_key: str(pt.get(x_key, "")), y_key: round(float(pt.get(y_key, 0)), 2)}
        for pt in data_points
    ]
    return {
        "title": title,
        "chart_type": safe_type,
        "x_key": x_key,
        "y_key": y_key,
        "data": cleaned,
    }


def build_mindmap(topic: str, branches: list[dict]) -> dict:
    """Build both a JSON tree and a Mermaid mindmap diagram for a topic."""
    safe_root = topic.replace('"', "").replace("\n", " ").strip() or "GeoLens Topic"
    mermaid_lines = ["mindmap", f"  root(({safe_root}))"]
    clean_branches = []

    for br in branches:
        label = str(br.get("label", "")).replace("\n", " ").strip()
        if not label:
            continue
        children = [str(ch).replace("\n", " ").strip() for ch in br.get("children", []) if str(ch).strip()]
        clean_branches.append({"label": label, "children": children})
        mermaid_lines.append(f"    {label}")
        for child in children[:5]:
            mermaid_lines.append(f"      {child}")

    return {
        "root": safe_root,
        "branches": clean_branches,
        "mermaid": "\n".join(mermaid_lines),
    }
