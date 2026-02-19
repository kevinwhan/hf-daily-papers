import io
import logging

import httpx
from pypdf import PdfReader

logger = logging.getLogger(__name__)

ARXIV_PDF_URL = "https://arxiv.org/pdf/{arxiv_id}"
MAX_CHARS = 100_000  # ~25k tokens, well within gpt-4o's 128k context


async def fetch_pdf_text(arxiv_id: str) -> str | None:
    """Download the arxiv PDF and extract its full text. Returns None on failure."""
    url = ARXIV_PDF_URL.format(arxiv_id=arxiv_id)
    try:
        async with httpx.AsyncClient(timeout=60.0, follow_redirects=True) as client:
            resp = await client.get(
                url,
                headers={"User-Agent": "research-paper-summarizer/1.0"},
            )
            resp.raise_for_status()
            pdf_bytes = resp.content
    except Exception:
        logger.exception("Failed to download PDF for %s", arxiv_id)
        return None

    try:
        reader = PdfReader(io.BytesIO(pdf_bytes))
        pages = [page.extract_text() or "" for page in reader.pages]
        full_text = "\n".join(pages).strip()
        if len(full_text) > MAX_CHARS:
            full_text = full_text[:MAX_CHARS] + "\n\n[... truncated ...]"
        return full_text if full_text else None
    except Exception:
        logger.exception("Failed to extract text from PDF for %s", arxiv_id)
        return None
