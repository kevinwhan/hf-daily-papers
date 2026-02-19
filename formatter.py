import logging
from datetime import datetime, timezone
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from config import settings
from schemas import HFPaperInner, NewspaperResponse, PaperSummary

logger = logging.getLogger(__name__)

_jinja_env = Environment(
    loader=FileSystemLoader(Path(__file__).parent / "templates"),
    autoescape=True,
)


def build_newspaper(
    date: str, papers: list[HFPaperInner], summaries: list[str]
) -> NewspaperResponse:
    items = []
    for paper, summary in zip(papers, summaries):
        def _author_name(a):
            if a.name:
                return a.name
            if isinstance(a.user, dict):
                return a.user.get("name", a.user.get("_id", "Unknown"))
            if isinstance(a.user, str):
                return a.user
            return "Unknown"

        authors = [_author_name(a) for a in paper.authors]
        items.append(
            PaperSummary(
                arxiv_id=paper.id,
                title=paper.title,
                authors=authors,
                abstract=paper.summary,
                summary=summary,
                upvotes=paper.upvotes,
                arxiv_url=f"https://arxiv.org/abs/{paper.id}",
            )
        )
    return NewspaperResponse(
        date=date,
        generated_at=datetime.now(timezone.utc),
        paper_count=len(items),
        papers=items,
    )


def to_markdown(newspaper: NewspaperResponse) -> str:
    lines = [
        f"# Daily Papers - {newspaper.date}",
        f"*Generated at {newspaper.generated_at:%Y-%m-%d %H:%M UTC} "
        f"| {newspaper.paper_count} papers*\n",
        "---\n",
    ]
    for i, p in enumerate(newspaper.papers, 1):
        authors = ", ".join(p.authors[:5])
        if len(p.authors) > 5:
            authors += " et al."
        lines.append(f"## {i}. {p.title}")
        lines.append(f"**Authors:** {authors}  ")
        lines.append(f"**Upvotes:** {p.upvotes} | [arXiv]({p.arxiv_url})\n")
        lines.append(f"**Summary:** {p.summary}\n")
        lines.append("---\n")
    return "\n".join(lines)


def to_html(newspaper: NewspaperResponse) -> str:
    template = _jinja_env.get_template("newspaper.html")
    return template.render(newspaper=newspaper)


def save_outputs(newspaper: NewspaperResponse) -> None:
    out = Path(settings.OUTPUT_DIR)
    out.mkdir(parents=True, exist_ok=True)

    md_path = out / f"{newspaper.date}.md"
    md_path.write_text(to_markdown(newspaper), encoding="utf-8")

    html_path = out / f"{newspaper.date}.html"
    html_path.write_text(to_html(newspaper), encoding="utf-8")

    logger.info("Saved outputs to %s and %s", md_path, html_path)
