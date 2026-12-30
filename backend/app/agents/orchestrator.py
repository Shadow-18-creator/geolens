"""Parallel research swarm: runs focused agents together, then writes and checks a report."""
import asyncio
import time
from typing import Any
from app.agents.fundamentals import compute_ratios
from app.agents.sentiment import analyze_sentiment
from app.agents.critic import critique_report


async def _run_ratios_agent(fundamentals: list, prices: list) -> dict[str, Any]:
    started = time.perf_counter()
    ratios = compute_ratios(fundamentals, prices) if fundamentals else None
    latest_price = float(prices[0].adj_close) if prices else None
    return {
        "agent": "ratios",
        "duration_ms": round((time.perf_counter() - started) * 1000, 2),
        "latest_price": latest_price,
        "ratios": ratios,
    }


async def _run_news_agent(exposures_with_events: list[tuple[Any, Any]]) -> dict[str, Any]:
    started = time.perf_counter()
    items = [
        {
            "event_id": str(ev.id),
            "title": ev.title,
            "region": ev.region,
            "severity": ev.severity,
            "summary": ev.summary,
        }
        for _, ev in exposures_with_events[:5]
    ]
    return {
        "agent": "news",
        "duration_ms": round((time.perf_counter() - started) * 1000, 2),
        "events": items,
    }


async def _run_sentiment_agent(exposures_with_events: list[tuple[Any, Any]]) -> dict[str, Any]:
    """Score all linked event headlines concurrently with FinBERT (or fallback)."""
    started = time.perf_counter()
    events = [ev for _, ev in exposures_with_events[:5]]
    results = await asyncio.gather(
        *(analyze_sentiment(f"{ev.title}. {ev.summary}") for ev in events)
    )
    by_event = {str(ev.id): res for ev, res in zip(events, results)}
    return {
        "agent": "sentiment",
        "duration_ms": round((time.perf_counter() - started) * 1000, 2),
        "scores": by_event,
    }


async def _run_filings_agent(company: Any) -> dict[str, Any]:
    started = time.perf_counter()
    cik = getattr(company, "cik", None) or ""
    sec_url = f"https://www.sec.gov/edgar/browse/?CIK={cik}" if cik else "https://www.sec.gov/edgar/searchedgar/companysearch"
    return {
        "agent": "filings",
        "duration_ms": round((time.perf_counter() - started) * 1000, 2),
        "sec_url": sec_url,
        "cik": cik,
    }


async def _run_exposure_agent(exposures_with_events: list[tuple[Any, Any]]) -> dict[str, Any]:
    started = time.perf_counter()
    ranked = [
        {
            "event_id": str(ev.id),
            "title": ev.title,
            "region": ev.region,
            "severity": ev.severity,
            "score": float(exp.exposure_score),
            "direction": exp.direction,
            "evidence": (exp.evidence_json or {}).get("summary", ev.summary),
        }
        for exp, ev in exposures_with_events[:5]
    ]
    ranked.sort(key=lambda item: item["score"], reverse=True)
    return {
        "agent": "exposure",
        "duration_ms": round((time.perf_counter() - started) * 1000, 2),
        "ranked": ranked,
    }


async def run_report_swarm(
    company: Any,
    prices: list,
    fundamentals: list,
    exposures_with_events: list[tuple[Any, Any]],
) -> dict[str, Any]:
    """Run all 5 data agents in parallel, write a cited brief, and check it."""
    swarm_started = time.perf_counter()

    ratios_res, news_res, sentiment_res, filings_res, exposure_res = await asyncio.gather(
        _run_ratios_agent(fundamentals, prices),
        _run_news_agent(exposures_with_events),
        _run_sentiment_agent(exposures_with_events),
        _run_filings_agent(company),
        _run_exposure_agent(exposures_with_events),
    )

    ratios = ratios_res["ratios"]
    latest_price = ratios_res["latest_price"]
    price_str = f"${latest_price:,.2f}" if latest_price is not None else "N/A"
    sentiment_by_event = sentiment_res["scores"]

    # Build source list
    ratio_summary = (
        f"P/E TTM: {ratios.pe_ttm or 'N/M'}, Gross Margin: {ratios.gross_margin_pct or 'N/A'}%, "
        f"FCF Margin: {ratios.fcf_margin_pct or 'N/A'}%, Debt/Equity: {ratios.debt_to_equity or 'N/A'}"
        if ratios
        else "No quarterly financials loaded yet."
    )
    sources = [
        {
            "citation_key": "S1",
            "source_type": "fundamentals",
            "source_id": f"company:{company.ticker}",
            "title": f"{company.ticker} Financials & Latest Price",
            "url": filings_res["sec_url"],
            "excerpt": f"Latest Close: {price_str}. {ratio_summary}",
        }
    ]

    exposure_lines = []
    for idx, item in enumerate(exposure_res["ranked"], start=2):
        key = f"S{idx}"
        sent = sentiment_by_event.get(item["event_id"])
        sent_note = (
            f" Sentiment: **{sent.label}** ({round(sent.confidence * 100)}% via {sent.source})."
            if sent
            else ""
        )
        sources.append(
            {
                "citation_key": key,
                "source_type": "event_article",
                "source_id": item["event_id"],
                "title": f"{item['title']} ({item['region']}, Severity {item['severity']}/5)",
                "url": f"/events/{item['event_id']}",
                "excerpt": item["evidence"],
            }
        )
        exposure_lines.append(
            f"- **{item['title']}** ({item['region']}, Severity {item['severity']}/5) — "
            f"Exposure Score: **{item['score']:.1f}/100** ({item['direction']}).{sent_note} "
            f"{item['evidence']} [{key}]"
        )

    if not exposure_lines:
        exposure_lines.append(
            "- No active high-severity events are currently linked to this company [S1]."
        )

    markdown_body = f"""# {company.name} ({company.ticker}) — Geopolitical & Fundamental Brief

## 1. Executive Summary
{company.name} ({company.ticker}) operates in the **{company.sector or 'Public Equities'}** sector ({company.industry or 'General'}). Latest market close: **{price_str}** [S1]. This brief combines calculated financial ratios, linked world events, and headline sentiment — generated by a parallel 5-agent swarm [S1].

## 2. Key Financial Ratios
Calculated directly from stored financial records (never guessed by AI) [S1]:
- **Latest Price:** {price_str} [S1]
- **P/E (TTM):** {ratios.pe_ttm if ratios and ratios.pe_ttm else 'N/M'} [S1]
- **EV / EBITDA:** {ratios.ev_ebitda if ratios and ratios.ev_ebitda else 'N/M'} [S1]
- **Gross Margin (TTM):** {f'{ratios.gross_margin_pct}%' if ratios and ratios.gross_margin_pct is not None else 'N/A'} [S1]
- **FCF Margin (TTM):** {f'{ratios.fcf_margin_pct}%' if ratios and ratios.fcf_margin_pct is not None else 'N/A'} [S1]
- **Debt / Equity:** {ratios.debt_to_equity if ratios and ratios.debt_to_equity is not None else 'N/A'} [S1]

## 3. World Events & Exposure Scores
{chr(10).join(exposure_lines)}

## 4. What to Watch
Shifts in trade policy, shipping routes, or commodity costs can change the exposure scores above [S1].

---
*Disclaimer: For research and educational purposes only. This is not investment advice.*
"""

    critic_started = time.perf_counter()
    critic_result = await critique_report(markdown_body, sources)
    critic_ms = round((time.perf_counter() - critic_started) * 1000, 2)

    agent_trace = [
        {"agent": ratios_res["agent"], "duration_ms": ratios_res["duration_ms"], "status": "ok"},
        {"agent": news_res["agent"], "duration_ms": news_res["duration_ms"], "status": "ok"},
        {"agent": sentiment_res["agent"], "duration_ms": sentiment_res["duration_ms"], "status": "ok"},
        {"agent": filings_res["agent"], "duration_ms": filings_res["duration_ms"], "status": "ok"},
        {"agent": exposure_res["agent"], "duration_ms": exposure_res["duration_ms"], "status": "ok"},
        {"agent": "critic", "duration_ms": critic_ms, "status": "ok" if critic_result["passed"] else "flagged"},
    ]

    return {
        "title": f"{company.name} ({company.ticker}) — Geopolitical & Fundamental Brief",
        "markdown_body": markdown_body,
        "sources": sources,
        "critic": critic_result,
        "agent_trace": agent_trace,
        "total_duration_ms": round((time.perf_counter() - swarm_started) * 1000, 2),
        "model_version": "geolens-swarm-v1",
    }
