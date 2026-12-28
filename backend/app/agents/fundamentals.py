from decimal import Decimal
from typing import Optional
from app.schemas.company import CompanyRatios


def compute_ratios(fundamentals: list, prices: list) -> CompanyRatios:
    """
    Compute financial ratios deterministically from DB data.
    Numbers NEVER come from LLM memory.
    """
    if not fundamentals:
        return CompanyRatios()

    latest = fundamentals[0]

    def safe_div(num, den):
        try:
            if den is None or den == 0:
                return None
            return round(float(num) / float(den), 2)
        except (TypeError, ZeroDivisionError):
            return None

    # P/E TTM: market cap / TTM net income
    # Use latest price * shares_diluted as market cap approximation
    latest_price = float(prices[0].adj_close) if prices else None
    shares = latest.shares_diluted
    mkt_cap = (latest_price * shares) if (latest_price and shares) else None

    # TTM net income: sum last 4 quarters
    ttm_net_income = None
    if len(fundamentals) >= 4:
        try:
            ttm_net_income = sum(float(f.net_income_usd or 0) for f in fundamentals[:4])
        except (TypeError, ValueError):
            ttm_net_income = None

    pe_ttm = safe_div(mkt_cap, ttm_net_income) if (mkt_cap and ttm_net_income and ttm_net_income > 0) else None

    # TTM EBITDA
    ttm_ebitda = None
    if len(fundamentals) >= 4:
        try:
            ttm_ebitda = sum(float(f.ebitda_usd or 0) for f in fundamentals[:4])
        except (TypeError, ValueError):
            ttm_ebitda = None

    # EV = market cap + total debt - cash
    total_debt = float(latest.total_debt_usd or 0)
    cash = float(latest.cash_usd or 0)
    ev = (mkt_cap + total_debt - cash) if mkt_cap else None
    ev_ebitda = safe_div(ev, ttm_ebitda) if (ev and ttm_ebitda and ttm_ebitda > 0) else None

    # Debt/Equity simplified metric
    debt_to_equity = safe_div(total_debt, mkt_cap) if mkt_cap else None

    # FCF Margin: fcf / revenue (TTM)
    ttm_revenue = None
    if len(fundamentals) >= 4:
        try:
            ttm_revenue = sum(float(f.revenue_usd or 0) for f in fundamentals[:4])
        except (TypeError, ValueError):
            ttm_revenue = None

    ttm_fcf = None
    if len(fundamentals) >= 4:
        try:
            ttm_fcf = sum(float(f.fcf_usd or 0) for f in fundamentals[:4])
        except (TypeError, ValueError):
            ttm_fcf = None

    fcf_margin_pct = None
    if ttm_fcf is not None and ttm_revenue and ttm_revenue > 0:
        fcf_margin_pct = round(ttm_fcf / ttm_revenue * 100, 1)

    # Gross Margin TTM
    ttm_gross = None
    if len(fundamentals) >= 4:
        try:
            ttm_gross = sum(float(f.gross_profit_usd or 0) for f in fundamentals[:4])
        except (TypeError, ValueError):
            ttm_gross = None

    gross_margin_pct = None
    if ttm_gross is not None and ttm_revenue and ttm_revenue > 0:
        gross_margin_pct = round(ttm_gross / ttm_revenue * 100, 1)

    # 5-Year Revenue CAGR
    rev_cagr_5y_pct = None
    if len(fundamentals) >= 20:  # ~5 years of quarters
        try:
            oldest_rev = float(fundamentals[19].revenue_usd or 0)
            newest_rev = float(fundamentals[0].revenue_usd or 0)
            if oldest_rev > 0 and newest_rev > 0:
                cagr = ((newest_rev * 4) / (oldest_rev * 4)) ** (1 / 5) - 1
                rev_cagr_5y_pct = round(cagr * 100, 1)
        except (TypeError, ValueError, ZeroDivisionError):
            pass

    # ROE: placeholder (would need stockholders' equity)
    roe_pct = None

    return CompanyRatios(
        pe_ttm=pe_ttm,
        ev_ebitda=ev_ebitda,
        debt_to_equity=debt_to_equity,
        fcf_margin_pct=fcf_margin_pct,
        gross_margin_pct=gross_margin_pct,
        rev_cagr_5y_pct=rev_cagr_5y_pct,
        roe_pct=roe_pct,
    )
