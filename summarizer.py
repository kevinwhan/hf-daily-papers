import asyncio
import logging

from openai import AsyncOpenAI

from config import settings
from schemas import HFPaperInner

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You are a research paper summarizer. Given a paper title and abstract, "
    "write a concise 2-3 sentence summary following this structure: "
    "(1) the problem addressed, (2) the proposed method/approach, "
    "(3) the key results or contributions. Be precise and avoid filler."
)

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)


async def _summarize_one(paper: HFPaperInner, semaphore: asyncio.Semaphore) -> str:
    async with semaphore:
        try:
            resp = await client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": f"Title: {paper.title}\n\nAbstract: {paper.summary}",
                    },
                ],
                temperature=0.3,
                max_tokens=300,
            )
            return resp.choices[0].message.content.strip()
        except Exception:
            logger.exception("Failed to summarize paper %s", paper.id)
            return "[Summary unavailable]"


async def summarize_papers(papers: list[HFPaperInner]) -> list[str]:
    """Summarize all papers concurrently with a semaphore limit."""
    semaphore = asyncio.Semaphore(settings.MAX_CONCURRENT_SUMMARIES)
    tasks = [_summarize_one(p, semaphore) for p in papers]
    return await asyncio.gather(*tasks)
