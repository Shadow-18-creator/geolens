import asyncio
import unittest
from app.agents.critic import critique_report
from app.agents.sentiment import analyze_sentiment


class TestCriticAndSentiment(unittest.TestCase):
    def test_critic_passes_when_all_sources_cited_and_no_advice(self):
        sources = [
            {"citation_key": "S1", "title": "10-K"},
            {"citation_key": "S2", "title": "News"},
        ]
        draft = "Revenue grew 12% [S1]. Shipping delays rose [S2]."
        result = asyncio.run(critique_report(draft, sources))
        self.assertTrue(result["passed"])
        self.assertEqual(result["citation_coverage"], 1.0)
        self.assertEqual(result["advice_violations"], [])

    def test_critic_flags_uncited_source_and_advice_language(self):
        sources = [
            {"citation_key": "S1", "title": "10-K"},
            {"citation_key": "S2", "title": "News"},
        ]
        draft = "You should buy this stock now [S1]."
        result = asyncio.run(critique_report(draft, sources))
        self.assertFalse(result["passed"])
        self.assertEqual(result["citation_coverage"], 0.5)
        self.assertIn("you should buy", result["advice_violations"])
        self.assertEqual(len(result["issues"]), 2)

    def test_sentiment_positive_negative_and_empty(self):
        pos = asyncio.run(analyze_sentiment("Record growth and subsidy boost profit"))
        neg = asyncio.run(analyze_sentiment("Tariff conflict and shipping disruption delay supply"))
        empty = asyncio.run(analyze_sentiment("   "))
        self.assertEqual(pos.label, "positive")
        self.assertEqual(neg.label, "negative")
        self.assertEqual(empty.label, "neutral")
        self.assertEqual(empty.source, "empty")


if __name__ == "__main__":
    unittest.main()
