from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Literal


class ReportSource(BaseModel):
    citation_key: str
    source_type: str
    title: str
    url: Optional[str] = None
    excerpt: str


class ReportResponse(BaseModel):
    id: str
    company_id: int
    title: str
    markdown_body: str
    sources: list[ReportSource]
    critic_passed: bool
    citation_coverage: Optional[float] = None
    model_version: str
    created_at: datetime

    model_config = {"from_attributes": True}


class JobStatus(BaseModel):
    job_id: str
    status: Literal["queued", "running", "succeeded", "failed"]
    progress_pct: Optional[int] = None
    result_ref_id: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime
