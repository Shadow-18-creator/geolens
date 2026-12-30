import unittest
from types import SimpleNamespace
from app.agents.fundamentals import compute_ratios


def make_quarter(revenue=100, gross=60, ebitda=30, net_income=20, debt=50, cash=20, fcf=25, shares=10):
    return SimpleNamespace(
        revenue_usd=revenue,
        gross_profit_usd=gross,
        ebitda_usd=ebitda,
        net_income_usd=net_income,
        total_debt_usd=debt,
        cash_usd=cash,
        fcf_usd=fcf,
        shares_diluted=shares,
    )


def make_price(adj_close=100.0):
    return SimpleNamespace(adj_close=adj_close)


class TestFundamentals(unittest.TestCase):
    def test_empty_inputs_return_blank_ratios(self):
        ratios = compute_ratios([], [])
        self.assertIsNone(ratios.pe_ttm)
        self.assertIsNone(ratios.gross_margin_pct)
        self.assertIsNone(ratios.rev_cagr_5y_pct)

    def test_standard_ratios(self):
        # Market cap = 100 * 10 = 1000; TTM net income = 4 * 20 = 80 -> P/E = 12.5
        quarters = [make_quarter() for _ in range(4)]
        ratios = compute_ratios(quarters, [make_price(100.0)])
        self.assertEqual(ratios.pe_ttm, 12.5)
        self.assertEqual(ratios.gross_margin_pct, 60.0)
        self.assertEqual(ratios.fcf_margin_pct, 25.0)
        self.assertEqual(ratios.debt_to_equity, 0.05)
        # EV = 1000 + 50 - 20 = 1030; TTM EBITDA = 120 -> 8.58
        self.assertEqual(ratios.ev_ebitda, 8.58)

    def test_negative_earnings_return_none_pe(self):
        quarters = [make_quarter(net_income=-10, ebitda=-5) for _ in range(4)]
        ratios = compute_ratios(quarters, [make_price(100.0)])
        self.assertIsNone(ratios.pe_ttm)
        self.assertIsNone(ratios.ev_ebitda)

    def test_five_year_revenue_growth(self):
        quarters = [make_quarter(revenue=200)] + [make_quarter(revenue=150) for _ in range(18)] + [make_quarter(revenue=100)]
        ratios = compute_ratios(quarters, [make_price(100.0)])
        # (200 / 100) ** (1/5) - 1 = 14.9%
        self.assertEqual(ratios.rev_cagr_5y_pct, 14.9)


if __name__ == "__main__":
    unittest.main()
