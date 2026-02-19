import asyncio
import logging

from openai import AsyncOpenAI

from config import settings
from pdf_extractor import fetch_pdf_text
from schemas import HFPaperInner

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You are a research paper summarizer. Given the full text of a paper, "
    "write a 1-2 paragraph summary covering: "
    "(1) the problem addressed and its significance, (2) the proposed method/approach, "
    "(3) the key results or contributions. Be precise and avoid filler."
)

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)


async def _summarize_one(paper: HFPaperInner, semaphore: asyncio.Semaphore) -> str:
    async with semaphore:
        pdf_text = await fetch_pdf_text(paper.id)

        if pdf_text:
            user_content = (
                f"Title: {paper.title}\n\n"
                f"Full paper text:\n{pdf_text}"
            )
            logger.info("Summarizing %s using full PDF text (%d chars)", paper.id, len(pdf_text))
        else:
            user_content = f"Title: {paper.title}\n\nAbstract: {paper.summary}"
            logger.warning("PDF unavailable for %s, falling back to abstract", paper.id)

        try:
            resp = await client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_content},
                ],
                temperature=0.3,
                max_tokens=800,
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
