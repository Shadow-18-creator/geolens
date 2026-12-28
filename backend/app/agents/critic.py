"""Critic agent stub — validates report citations and factual claims."""
import logging

logger = logging.getLogger(__name__)


async def critique_report(draft: str, sources: list[dict]) -> dict:
    """
    Check the draft report for citation completeness and factual grounding.
    TODO: implement LLM-based critic with structured output.
    """
    logger.info("Running critic agent")
    citation_keys_found = [s["citation_key"] for s in sources if "citation_key" in s]
    return {
        "passed": len(citation_keys_found) > 0,
        "citation_coverage": min(1.0, len(citation_keys_found) / max(1, len(sources))),
        "issues": [],
    }
