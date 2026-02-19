import logging
import re
from datetime import date, datetime, timezone

import httpx
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse, PlainTextResponse

from fetcher import fetch_papers
from formatter import build_newspaper, save_outputs, to_html, to_markdown
from schemas import NewspaperResponse
from summarizer import summarize_papers

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(title="HuggingFace Daily Papers Newspaper")

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _validate_date(d: str | None) -> str:
    if d is None:
        return date.today().isoformat()
    if not DATE_RE.match(d):
        raise HTTPException(status_code=422, detail="date must be YYYY-MM-DD")
    return d


async def _generate_newspaper(d: str | None) -> NewspaperResponse:
    target = _validate_date(d)
    try:
        papers = await fetch_papers(target)
    except httpx.HTTPStatusError as exc:
        logger.error("HF API error: %s", exc)
        raise HTTPException(status_code=502, detail="Failed to fetch papers from HuggingFace")
    except httpx.HTTPError as exc:
        logger.error("HF connection error: %s", exc)
        raise HTTPException(status_code=502, detail="Failed to connect to HuggingFace")

    if not papers:
        raise HTTPException(status_code=404, detail=f"No papers found for {target}")

    summaries = await summarize_papers(papers)
    if all(s == "[Summary unavailable]" for s in summaries):
        raise HTTPException(status_code=502, detail="All GPT summarization requests failed")

    newspaper = build_newspaper(target, papers, summaries)
    save_outputs(newspaper)
    return newspaper


@app.get("/health")
async def health():
    return {"status": "ok", "timestamp": datetime.now(timezone.utc).isoformat()}


@app.get("/api/papers", response_model=NewspaperResponse)
async def get_papers(date: str | None = Query(default=None, description="Date in YYYY-MM-DD format")):
    return await _generate_newspaper(date)


@app.get("/api/papers/markdown", response_class=PlainTextResponse)
async def get_papers_markdown(date: str | None = Query(default=None, description="Date in YYYY-MM-DD format")):
    newspaper = await _generate_newspaper(date)
    return to_markdown(newspaper)


@app.get("/api/papers/html", response_class=HTMLResponse)
async def get_papers_html(date: str | None = Query(default=None, description="Date in YYYY-MM-DD format")):
    newspaper = await _generate_newspaper(date)
    return to_html(newspaper)
