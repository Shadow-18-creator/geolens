"""Check generated reports for real citations and block buy/sell advice."""
import logging
import re

logger = logging.getLogger(__name__)

# Phrases that cross the line from research into investment advice
ADVICE_PHRASES = (
    "you should buy",
    "you should sell",
    "strong buy",
    "strong sell",
    "guaranteed return",
    "buy this stock",
    "sell this stock",
)


async def critique_report(draft: str, sources: list[dict]) -> dict:
    """Verify that listed source keys are actually cited and no advice phrasing appears."""
    logger.info("Running report check")
    draft_lower = draft.lower()
    expected_keys = [s["citation_key"] for s in sources if s.get("citation_key")]
    cited_keys = [key for key in expected_keys if re.search(rf"\[{re.escape(key)}\]", draft)]

    advice_hits = [phrase for phrase in ADVICE_PHRASES if phrase in draft_lower]
    issues = []

    missing_keys = [key for key in expected_keys if key not in cited_keys]
    if missing_keys:
        issues.append(f"Sources not cited in report text: {', '.join(missing_keys)}")
    if advice_hits:
        issues.append(f"Blocked advice language found: {', '.join(advice_hits)}")

    coverage = (len(cited_keys) / len(expected_keys)) if expected_keys else 0.0
    passed = bool(cited_keys) and not advice_hits

    return {
        "passed": passed,
        "citation_coverage": round(coverage, 4),
        "cited_keys": cited_keys,
        "advice_violations": advice_hits,
        "issues": issues,
    }
