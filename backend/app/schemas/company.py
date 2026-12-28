from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class PricePoint(BaseModel):
    date: str
    close: float
    adj_close: float
    volume: Optional[int] = None


class CompanyRatios(BaseModel):
    pe_ttm: Optional[float] = None
    ev_ebitda: Optional[float] = None
    debt_to_equity: Optional[float] = None
    fcf_margin_pct: Optional[float] = None
    gross_margin_pct: Optional[float] = None
    rev_cagr_5y_pct: Optional[float] = None
    roe_pct: Optional[float] = None


class CompanyOverview(BaseModel):
    id: int
    ticker: str
    name: str
    exchange: str
    sector: Optional[str] = None
    latest_price: Optional[float] = None
    price_change_1d_pct: Optional[float] = None
    market_cap_usd: Optional[int] = None
    ratios: CompanyRatios
    as_of: datetime

    model_config = {"from_attributes": True}


class CompanyListItem(BaseModel):
    id: int
    ticker: str
    name: str
    sector: Optional[str] = None
    latest_price: Optional[float] = None
    price_change_1d_pct: Optional[float] = None
    model_config = {"from_attributes": True}
