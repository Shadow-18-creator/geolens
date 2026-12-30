"""Calculate basic financial ratios directly from database rows (no AI guessing)."""
from app.schemas.company import CompanyRatios


def _safe_divide(numerator: float | None, denominator: float | None) -> float | None:
    """Divide two numbers safely, returning None if missing or zero."""
    if numerator is None or not denominator:
        return None
    return round(float(numerator) / float(denominator), 2)


def _sum_last_4_quarters(fundamentals: list, field: str) -> float | None:
    """Sum a field across the 4 most recent quarters (trailing 12 months)."""
    if len(fundamentals) < 4:
        return None
    return sum(float(getattr(row, field) or 0) for row in fundamentals[:4])


def compute_ratios(fundamentals: list, prices: list) -> CompanyRatios:
    """Return key valuation, debt, margin, and growth ratios for a company."""
    if not fundamentals:
        return CompanyRatios()

    latest = fundamentals[0]
    latest_price = float(prices[0].adj_close) if prices else None
    market_cap = (latest_price * latest.shares_diluted) if (latest_price and latest.shares_diluted) else None

    total_debt = float(latest.total_debt_usd or 0)
    cash = float(latest.cash_usd or 0)
    enterprise_value = (market_cap + total_debt - cash) if market_cap else None

    ttm_revenue = _sum_last_4_quarters(fundamentals, "revenue_usd")
    ttm_net_income = _sum_last_4_quarters(fundamentals, "net_income_usd")
    ttm_ebitda = _sum_last_4_quarters(fundamentals, "ebitda_usd")
    ttm_fcf = _sum_last_4_quarters(fundamentals, "fcf_usd")
    ttm_gross = _sum_last_4_quarters(fundamentals, "gross_profit_usd")

    pe_ttm = _safe_divide(market_cap, ttm_net_income) if (ttm_net_income and ttm_net_income > 0) else None
    ev_ebitda = _safe_divide(enterprise_value, ttm_ebitda) if (ttm_ebitda and ttm_ebitda > 0) else None
    debt_to_equity = _safe_divide(total_debt, market_cap)

    fcf_margin_pct = round(ttm_fcf / ttm_revenue * 100, 1) if (ttm_fcf is not None and ttm_revenue and ttm_revenue > 0) else None
    gross_margin_pct = round(ttm_gross / ttm_revenue * 100, 1) if (ttm_gross is not None and ttm_revenue and ttm_revenue > 0) else None

    # 5-year revenue growth rate (requires at least 20 quarters of history)
    rev_cagr_5y_pct = None
    if len(fundamentals) >= 20:
        oldest_rev = float(fundamentals[19].revenue_usd or 0)
        newest_rev = float(latest.revenue_usd or 0)
        if oldest_rev > 0 and newest_rev > 0:
            rev_cagr_5y_pct = round(((newest_rev / oldest_rev) ** (1 / 5) - 1) * 100, 1)

    return CompanyRatios(
        pe_ttm=pe_ttm,
        ev_ebitda=ev_ebitda,
        debt_to_equity=debt_to_equity,
        fcf_margin_pct=fcf_margin_pct,
        gross_margin_pct=gross_margin_pct,
        rev_cagr_5y_pct=rev_cagr_5y_pct,
        roe_pct=None,  # Requires stockholders' equity from balance sheet
    )
