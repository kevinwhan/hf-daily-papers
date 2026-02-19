from datetime import datetime
from typing import Any

from pydantic import BaseModel


class HFAuthor(BaseModel):
    name: str | None = None
    user: Any = None


class HFPaperInner(BaseModel):
    id: str
    title: str
    summary: str
    authors: list[HFAuthor] = []
    upvotes: int = 0
    publishedAt: str | None = None


class HFPaperEntry(BaseModel):
    paper: HFPaperInner


class PaperSummary(BaseModel):
    arxiv_id: str
    title: str
    authors: list[str]
    abstract: str
    summary: str
    upvotes: int
    arxiv_url: str


class NewspaperResponse(BaseModel):
    date: str
    generated_at: datetime
    paper_count: int
    papers: list[PaperSummary]
