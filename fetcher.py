import logging

import httpx

from config import settings
from schemas import HFPaperEntry, HFPaperInner

logger = logging.getLogger(__name__)


async def fetch_papers(date: str | None = None) -> list[HFPaperInner]:
    """Fetch daily papers from HuggingFace, sorted by upvotes descending."""
    params = {}
    if date:
        params["date"] = date

    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.get(settings.HF_DAILY_PAPERS_URL, params=params)
        resp.raise_for_status()
        data = resp.json()

    papers = [HFPaperEntry(**entry).paper for entry in data]
    papers.sort(key=lambda p: p.upvotes, reverse=True)
    logger.info("Fetched %d papers%s", len(papers), f" for {date}" if date else "")
    return papers
