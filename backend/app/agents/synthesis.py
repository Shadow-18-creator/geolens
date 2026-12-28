"""Synthesis agent stub — combines retrieved context into a structured report."""
import logging

logger = logging.getLogger(__name__)


async def synthesize_report(context: dict, query: str, token_budget: int = 80000) -> dict:
    """
    Call the LLM synthesizer to produce a cited markdown report.
    TODO: implement full multi-step synthesis with citation tracking.
    """
    logger.info("Running synthesis agent")
    return {
        "report": f"[Placeholder report for: {query}]\n\n*Not investment advice.*",
        "critic_passed": False,
        "citation_coverage": 0.0,
    }
