from pydantic import BaseModel
from typing import Optional


class ChatRequest(BaseModel):
    question: str
    watchlist_id: Optional[str] = None
    company_ticker: Optional[str] = None
    max_sources: int = 5


class ChatCitation(BaseModel):
    key: str
    title: str
    url: Optional[str] = None
    excerpt: str
