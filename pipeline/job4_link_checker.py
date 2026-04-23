"""
Job 4 — Affiliate Link Health Checker
Runs weekly (Monday 06:00). Outputs broken_links.csv.
"""
import csv
import re
import time
import urllib.request
from pathlib import Path
from datetime import datetime
from config import ROOT, LOGS_DIR
from utils import log, telegram

CONTENT_DIRS = [ROOT / "site" / "src" / "content"]
OUTPUT_FILE = LOGS_DIR / "broken_links.csv"
TIMEOUT = 10


def extract_links(text: str) -> list[str]:
    return re.findall(r'https?://[^\s\)\]"\']+', text)


def check_url(url: str) -> tuple[int, str]:
    try:
        req = urllib.request.Request(url, method="HEAD",
                                     headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return r.status, "ok"
    except urllib.error.HTTPError as e:
        return e.code, str(e)
    except Exception as e:
        return 0, str(e)


def run():
    log("job4", "Starting link health check")
    broken = []

    for content_dir in CONTENT_DIRS:
        if not content_dir.exists():
            continue
        for md_file in content_dir.rglob("*.md"):
            text = md_file.read_text(encoding="utf-8")
            links = extract_links(text)
            for url in set(links):
                status, reason = check_url(url)
                if status not in (200, 201, 301, 302, 307, 308):
                    broken.append({
                        "file": str(md_file.relative_to(ROOT)),
                        "url": url,
                        "status": status,
                        "reason": reason,
                        "checked": datetime.now().strftime("%Y-%m-%d"),
                    })
                    log("job4", f"BROKEN {status} {url} in {md_file.name}", "WARN")
                time.sleep(0.2)

    LOGS_DIR.mkdir(exist_ok=True)
    if broken:
        with open(OUTPUT_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["file", "url", "status", "reason", "checked"])
            writer.writeheader()
            writer.writerows(broken)
        msg = f"[Link Checker] {len(broken)} broken links found — see broken_links.csv"
    else:
        msg = "[Link Checker] All links healthy."

    log("job4", msg)
    telegram(msg)
    return broken


if __name__ == "__main__":
    run()
