from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class EventResponse(BaseModel):
    id: str
    title: str
    summary: str
    region: str
    event_type: str
    severity: int
    sectors: list[str]
    commodities: list[str]
    first_seen_at: datetime
    last_updated_at: datetime
    article_count: int = 0

    model_config = {"from_attributes": True}


class ExposureChannel(BaseModel):
    type: str
    match: str
    weight: float
    contribution: float


class ExposureRow(BaseModel):
    company_id: int
    ticker: str
    company_name: str
    exposure_score: float
    direction: str
    channels: list[ExposureChannel]
    evidence_summary: str
