# HF Daily Papers

A FastAPI service that fetches daily ML/AI papers from [HuggingFace](https://huggingface.co/papers), downloads each paper's full PDF from arXiv, summarizes it with GPT-4o, and serves the result as a daily newspaper in JSON, Markdown, and HTML.

## Quick Start

```bash
pip install -r requirements.txt
cp .env.example .env   # add your OPENAI_API_KEY
uvicorn main:app --reload --port 8000
```

## Endpoints

| Method | Path | Response | Description |
|--------|------|----------|-------------|
| GET | `/health` | JSON | Liveness check |
| GET | `/api/papers` | JSON | Full newspaper with GPT-4o summaries |
| GET | `/api/papers/markdown` | text/plain | Markdown report |
| GET | `/api/papers/html` | text/html | Styled HTML newspaper |

All paper endpoints accept an optional `?date=YYYY-MM-DD` query parameter. Defaults to today.

## Example

```bash
# JSON
curl http://localhost:8000/api/papers | python -m json.tool

# Save markdown
curl http://localhost:8000/api/papers/markdown -o report.md

# View in browser
open "http://localhost:8000/api/papers/html"
```

Each request also saves `.md` and `.html` files to the `output/` directory.

## Configuration

Set these in `.env`:

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | *(required)* | Your OpenAI API key |
| `OPENAI_MODEL` | `gpt-4o` | Model for summarization |
| `MAX_CONCURRENT_SUMMARIES` | `5` | Max parallel GPT/arXiv calls |
| `OUTPUT_DIR` | `output` | Directory for saved reports |

## Project Structure

```
├── main.py              # FastAPI app + endpoints
├── fetcher.py           # HuggingFace paper fetching
├── pdf_extractor.py     # arXiv PDF download + text extraction
├── summarizer.py        # GPT-4o summarization (full paper text)
├── formatter.py         # JSON/Markdown/HTML generation
├── schemas.py           # Pydantic models
├── config.py            # Settings from env vars
├── templates/
│   └── newspaper.html   # Jinja2 HTML template
├── output/              # Generated reports
├── requirements.txt
└── USAGE.md             # Detailed API usage guide
```

See [USAGE.md](USAGE.md) for detailed API documentation.
