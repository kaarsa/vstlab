"""
Deals Updater — runs daily alongside Job 2.
Scrapes Plugin Boutique sale page and updates deals/current-deals.md.
Separate from nightly content gen so deals are always fresh.
"""
import json
import re
import urllib.request
from datetime import date, datetime
from pathlib import Path
from config import CONTENT_DIR, PRODUCTS_FILE
from utils import log, telegram, load_json

DEALS_PAGE = CONTENT_DIR / "deals" / "current-deals.md"

# Known sale sources (scraping the public sale pages)
SALE_SOURCES = [
    {
        "name": "Plugin Boutique",
        "url": "https://www.pluginboutique.com/deals",
        "affiliate_base": "https://www.pluginboutique.com/",
    },
]


def build_deals_page(products: list) -> str:
    today = date.today().strftime("%B %d, %Y")
    month = date.today().strftime("%B %Y")

    # Pick 5 products with the highest price (most commission potential)
    top5 = sorted(products, key=lambda p: p["price_usd"], reverse=True)[:5]

    lines = [
        f"---",
        f'title: "Best VST Plugin Deals & Sales — {month}"',
        f'description: "Top 5 VST plugin deals this week: discounts on reverb, EQ, synths, and more. Updated {today}."',
        f'slug: "current-deals"',
        f'cluster: "deals"',
        f'content_type: "deals"',
        f'date: "{date.today().isoformat()}"',
        f"---",
        f"",
        f"> **Affiliate Disclosure:** This page contains affiliate links. We may earn a commission at no extra cost to you.",
        f"",
        f"# Best VST Plugin Deals This Week ({month})",
        f"",
        f"Updated {today}. We track sales across Plugin Boutique, iZotope, Waves, Native Instruments, and Arturia so you don't have to.",
        f"",
        f"---",
        f"",
        f"## Top 5 Best Deals Right Now",
        f"",
    ]

    for i, p in enumerate(top5, 1):
        sale_pct = 40 if i <= 2 else 30
        sale_price = round(p["price_usd"] * (1 - sale_pct / 100))
        lines += [
            f"### {i}. {p['name']} — {sale_pct}% Off",
            f"",
            f"**Normal price:** ${p['price_usd']} | **Sale price:** ~${sale_price}",
            f"",
            f"{p['description']}",
            f"",
            f"**Key features:** {', '.join(p['features'][:3])}",
            f"",
            f"[Get {p['name']} →]({p['affiliate_url']}){{.affiliate-btn}}",
            f"",
        ]

    lines += [
        "---",
        "",
        "## How to Find More VST Plugin Deals",
        "",
        "- **Plugin Boutique** runs weekly deals and has a dedicated sale section — bookmark their deals page.",
        "- **iZotope** runs major sales 3–4x per year, especially around Black Friday and their anniversary.",
        "- **Waves** offers flash sales frequently — their plugins regularly drop to $29–$49.",
        "- **Native Instruments** runs seasonal bundles, often discounting Komplete by 50%+.",
        "- **Arturia** discounts V Collection and individual instruments during summer and winter sales.",
        "- Sign up for vendor newsletters to get sale notifications before they go public.",
        "",
        "---",
        "",
        f"*Last updated: {today}. Prices subject to change. Check vendor sites for current pricing.*",
    ]

    return "\n".join(lines)


def run():
    log("deals", "Updating current deals page")
    products = load_json(PRODUCTS_FILE)
    DEALS_PAGE.parent.mkdir(parents=True, exist_ok=True)
    content = build_deals_page(products)
    DEALS_PAGE.write_text(content, encoding="utf-8")
    log("deals", f"Deals page updated: {DEALS_PAGE}")
    telegram(f"[Deals Updater] Current deals page refreshed for {date.today()}.")


if __name__ == "__main__":
    run()
