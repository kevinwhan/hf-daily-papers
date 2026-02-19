# HuggingFace Daily Papers API — Usage Guide

## Setup

1. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment:**

   ```bash
   cp .env.example .env
   ```

   Edit `.env` and set your OpenAI API key:

   ```
   OPENAI_API_KEY=sk-your-key-here
   ```

3. **Start the server:**

   ```bash
   uvicorn main:app --reload --port 8000
   ```

   The API is now available at `http://localhost:8000`.

---

## API Endpoints

### Health Check

```bash
curl http://localhost:8000/health
```

Returns server status:

```json
{"status": "ok", "timestamp": "2026-02-18T04:49:45.541890+00:00"}
```

---

### Get Papers (JSON)

```bash
# Today's papers
curl http://localhost:8000/api/papers

# Papers for a specific date
curl http://localhost:8000/api/papers?date=2025-12-01
```

Returns a JSON object with all papers, their GPT-4o summaries (based on full paper PDFs downloaded from arXiv), authors, upvotes, and arXiv links. Also saves `.md` and `.html` files to the `output/` directory.

**Response fields:**

| Field | Description |
|-------|-------------|
| `date` | The requested date |
| `generated_at` | UTC timestamp of generation |
| `paper_count` | Number of papers returned |
| `papers` | Array of paper summaries |

**Each paper contains:**

| Field | Description |
|-------|-------------|
| `arxiv_id` | arXiv paper ID |
| `title` | Paper title |
| `authors` | List of author names |
| `abstract` | Original abstract from arXiv |
| `summary` | GPT-4o generated 1-2 paragraph summary (based on full paper PDF) |
| `upvotes` | HuggingFace community upvotes |
| `arxiv_url` | Direct link to arXiv page |

---

### Get Papers (Markdown)

```bash
# Save today's report as a markdown file
curl http://localhost:8000/api/papers/markdown -o daily_papers.md

# Specific date
curl http://localhost:8000/api/papers/markdown?date=2025-12-01
```

Returns the full report as plain-text Markdown, suitable for sharing or pasting into notes.

---

### Get Papers (HTML)

```bash
# Open directly in browser
open "http://localhost:8000/api/papers/html"

# Specific date
open "http://localhost:8000/api/papers/html?date=2025-12-01"

# Or save to a file
curl http://localhost:8000/api/papers/html -o daily_papers.html
```

Returns a styled, self-contained HTML newspaper viewable in any browser.

---

## Output Files

Every request to any endpoint automatically saves files to the `output/` directory:

```
output/
├── 2025-12-01.md
├── 2025-12-01.html
├── 2025-12-02.md
├── 2025-12-02.html
└── ...
```

---

## Configuration

All settings are controlled via `.env`:

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | *(required)* | Your OpenAI API key |
| `OPENAI_MODEL` | `gpt-4o` | Model used for summarization |
| `HF_DAILY_PAPERS_URL` | `https://huggingface.co/api/daily_papers` | HuggingFace API URL |
| `OUTPUT_DIR` | `output` | Directory for saved reports |
| `MAX_CONCURRENT_SUMMARIES` | `5` | Max parallel GPT calls |

---

## Error Responses

| Status | Meaning |
|--------|---------|
| `404` | No papers found for the requested date |
| `422` | Invalid date format (must be `YYYY-MM-DD`) |
| `502` | HuggingFace API or OpenAI API is unreachable |

---

## Examples

**Daily cron job to save reports:**

```bash
# Add to crontab — runs at 9 AM daily
0 9 * * * curl -s http://localhost:8000/api/papers > /dev/null
```

**Pretty-print JSON in terminal:**

```bash
curl -s http://localhost:8000/api/papers | python -m json.tool
```

**Pipe markdown to a viewer:**

```bash
curl -s http://localhost:8000/api/papers/markdown | less
```
