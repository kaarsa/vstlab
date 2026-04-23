"""
Job 5 — Revenue Dashboard
Runs daily at 23:00. Appends one row to dashboard.csv + sends Telegram ping.
"""
import csv
import json
import urllib.request
import urllib.parse
from datetime import date, datetime
from pathlib import Path
from config import ROOT, LOGS_DIR, CONTENT_DIR
from utils import log, telegram

DASHBOARD_FILE = LOGS_DIR / "dashboard.csv"
FIELDS = ["date", "pages_live", "gsc_clicks", "gsc_impressions",
          "affiliate_earnings_usd", "product_sales_usd", "email_signups", "notes"]


def count_pages() -> int:
    count = 0
    for d in CONTENT_DIR.iterdir() if CONTENT_DIR.exists() else []:
        count += sum(1 for _ in d.rglob("*.md")) if d.is_dir() else 0
    return count


def fetch_gsc() -> dict:
    # Stub — fill in with Google Search Console API once GSC is configured
    return {"clicks": 0, "impressions": 0}


def fetch_affiliate_earnings() -> float:
    # Stub — fill in with affiliate network APIs
    return 0.0


def fetch_gumroad_sales() -> float:
    # Stub — fill in with Gumroad API once product is live
    return 0.0


def fetch_email_signups() -> int:
    # Stub — fill in with ConvertKit API
    return 0


def run():
    log("job5", "Building daily dashboard row")

    gsc = fetch_gsc()
    row = {
        "date": date.today().isoformat(),
        "pages_live": count_pages(),
        "gsc_clicks": gsc["clicks"],
        "gsc_impressions": gsc["impressions"],
        "affiliate_earnings_usd": fetch_affiliate_earnings(),
        "product_sales_usd": fetch_gumroad_sales(),
        "email_signups": fetch_email_signups(),
        "notes": "",
    }

    LOGS_DIR.mkdir(exist_ok=True)
    write_header = not DASHBOARD_FILE.exists()
    with open(DASHBOARD_FILE, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if write_header:
            writer.writeheader()
        writer.writerow(row)

    msg = (
        f"[Dashboard {row['date']}] "
        f"Pages: {row['pages_live']} | "
        f"Clicks: {row['gsc_clicks']} | "
        f"Impressions: {row['gsc_impressions']} | "
        f"Earnings: ${row['affiliate_earnings_usd']:.2f} | "
        f"Sales: ${row['product_sales_usd']:.2f} | "
        f"Emails: {row['email_signups']}"
    )
    log("job5", msg)
    telegram(msg)
    return row


if __name__ == "__main__":
    run()
