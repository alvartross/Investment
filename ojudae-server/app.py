"""FastAPI web UI for browsing daily 오주대 reports.

Reports are plain Markdown files in `reports/`, written by Claude Code
(via `/오주대` slash command) using the user's Max subscription — no
Anthropic API key, no separate billing.

Run:
    python app.py
    # or: uvicorn app:app --host 127.0.0.1 --port 8888
"""
from __future__ import annotations

import os
import re
from datetime import datetime
from pathlib import Path

import markdown as md
import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

BASE_DIR = Path(__file__).parent
REPORTS_DIR = BASE_DIR / "reports"
REPORTS_DIR.mkdir(exist_ok=True)

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

app = FastAPI(title="오주대 아카이브", docs_url=None, redoc_url=None)
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
MD = md.Markdown(extensions=["tables", "fenced_code", "sane_lists"])


def _format_mtime(path: Path) -> str:
    return datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d %H:%M")


def list_reports() -> list[dict]:
    """Return reports sorted by date descending (newest first)."""
    reports = []
    for path in REPORTS_DIR.glob("*.md"):
        if not DATE_RE.match(path.stem):
            continue
        content = path.read_text(encoding="utf-8")
        preview = content.replace("\n", " ").strip()[:200]
        reports.append(
            {
                "report_date": path.stem,
                "preview": preview,
                "created_at": _format_mtime(path),
            }
        )
    reports.sort(key=lambda r: r["report_date"], reverse=True)
    return reports


def get_report(report_date: str) -> dict | None:
    # Validate date format to block path traversal (e.g., "../../etc/passwd").
    if not DATE_RE.match(report_date):
        return None
    path = REPORTS_DIR / f"{report_date}.md"
    if not path.exists():
        return None
    return {
        "report_date": report_date,
        "content_md": path.read_text(encoding="utf-8"),
        "created_at": _format_mtime(path),
    }


def get_adjacent(report_date: str) -> tuple[str | None, str | None]:
    """Return (prev_date, next_date) for navigation."""
    dates = sorted(
        p.stem for p in REPORTS_DIR.glob("*.md") if DATE_RE.match(p.stem)
    )
    if report_date not in dates:
        return None, None
    idx = dates.index(report_date)
    prev_date = dates[idx - 1] if idx > 0 else None
    next_date = dates[idx + 1] if idx < len(dates) - 1 else None
    return prev_date, next_date


@app.get("/", response_class=HTMLResponse)
def index(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request, "index.html", {"reports": list_reports()}
    )


@app.get("/reports/{report_date}", response_class=HTMLResponse)
def detail(request: Request, report_date: str) -> HTMLResponse:
    report = get_report(report_date)
    if report is None:
        raise HTTPException(status_code=404, detail=f"No report for {report_date}")

    MD.reset()
    html = MD.convert(report["content_md"])
    prev_date, next_date = get_adjacent(report_date)

    return templates.TemplateResponse(
        request,
        "detail.html",
        {
            "report_date": report_date,
            "content_html": html,
            "prev_date": prev_date,
            "next_date": next_date,
            "created_at": report["created_at"],
        },
    )


@app.get("/healthz")
def healthz() -> dict:
    return {"ok": True, "report_count": len(list(REPORTS_DIR.glob("*.md")))}


if __name__ == "__main__":
    port = int(os.environ.get("OJUDAE_PORT", "8888"))
    uvicorn.run("app:app", host="127.0.0.1", port=port, reload=False)
