import asyncio
import unittest
from types import SimpleNamespace
from app.agents.orchestrator import run_report_swarm


def _mock_company():
    return SimpleNamespace(
        id=1,
        ticker="NVDA",
        name="NVIDIA Corp.",
        sector="Technology",
        industry="Semiconductors",
        cik="0001045810",
    )


def _mock_price():
    return SimpleNamespace(adj_close=135.40)


def _mock_quarter():
    return SimpleNamespace(
        revenue_usd=100,
        gross_profit_usd=70,
        ebitda_usd=50,
        net_income_usd=40,
        total_debt_usd=20,
        cash_usd=30,
        fcf_usd=35,
        shares_diluted=10,
    )


class TestAgentSwarm(unittest.TestCase):
    def test_swarm_runs_all_agents_and_passes_critic(self):
        exp = SimpleNamespace(
            exposure_score=68.5,
            direction="negative",
            evidence_json={"summary": "High foundry reliance."},
        )
        ev = SimpleNamespace(
            id="evt-1",
            title="Shipping disruption slows chip transit",
            region="East Asia",
            severity=4,
            summary="Delay risk rises across maritime lanes.",
        )
        result = asyncio.run(
            run_report_swarm(
                _mock_company(),
                [_mock_price()],
                [_mock_quarter() for _ in range(4)],
                [(exp, ev)],
            )
        )
        trace_names = [t["agent"] for t in result["agent_trace"]]
        self.assertEqual(
            trace_names,
            ["ratios", "news", "sentiment", "filings", "exposure", "critic"],
        )
        self.assertTrue(result["critic"]["passed"])
        self.assertEqual(result["critic"]["citation_coverage"], 1.0)
        self.assertIn("[S1]", result["markdown_body"])
        self.assertIn("[S2]", result["markdown_body"])
        self.assertIn("Sentiment:", result["markdown_body"])

    def test_swarm_handles_zero_events(self):
        result = asyncio.run(
            run_report_swarm(_mock_company(), [_mock_price()], [], [])
        )
        self.assertTrue(result["critic"]["passed"])
        self.assertEqual(len(result["sources"]), 1)
        self.assertEqual(result["model_version"], "geolens-swarm-v1")


if __name__ == "__main__":
    unittest.main()
