"""
Job 6 — Content Refresh
Runs monthly (1st of month). Re-generates top 20 pages by traffic.
"""
import csv
from datetime import datetime
from pathlib import Path
from config import ROOT, CONTENT_DIR, LOGS_DIR
from utils import log, telegram

DASHBOARD_FILE = LOGS_DIR / "dashboard.csv"


def get_top_pages(n: int = 20) -> list[Path]:
    # Placeholder — in production, rank by GSC clicks from dashboard
    pages = []
    if CONTENT_DIR.exists():
        for subdir in CONTENT_DIR.iterdir():
            if subdir.is_dir():
                pages.extend(subdir.glob("*.md"))
    return sorted(pages, key=lambda p: p.stat().st_mtime, reverse=True)[:n]


def refresh_page(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    current_year = str(datetime.now().year)
    prev_year = str(datetime.now().year - 1)
    if prev_year in text:
        updated = text.replace(prev_year, current_year)
        path.write_text(updated, encoding="utf-8")
        log("job6", f"Year-updated: {path.name}")
        return True
    return False


def run():
    log("job6", "Starting monthly content refresh")
    top_pages = get_top_pages(20)

    if not top_pages:
        log("job6", "No pages found to refresh — site not yet populated")
        telegram("[Content Refresh] No pages to refresh yet.")
        return

    refreshed = 0
    for page in top_pages:
        if refresh_page(page):
            refreshed += 1

    msg = f"[Content Refresh] {refreshed}/{len(top_pages)} pages updated."
    log("job6", msg)
    telegram(msg)


if __name__ == "__main__":
    run()
