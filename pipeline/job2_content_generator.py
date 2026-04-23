"""
Job 2 — Content Generator
Runs nightly at 03:00. Generates articles for top keywords in queue.
"""
import csv
import json
import re
import sys
import time
import urllib.request
import urllib.parse
from datetime import datetime, date
from pathlib import Path
from config import (GEMINI_API_KEY, GEMINI_MODEL, QUEUE_FILE, PROCESSED_FILE,
                    CONTENT_DIR, PRODUCTS_FILE, ARTICLES_PER_NIGHT,
                    QA_MAX_REGENERATIONS, SITE_URL)
from utils import log, telegram, load_json
from qa_checker import check

GEMINI_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    f"{GEMINI_MODEL}:generateContent"
)


# ── Prompt builders ──────────────────────────────────────────────────────────

COMPARISON_PROMPT = """\
Write a 1,200–1,500 word comparison article for: "{keyword}"

CRITICAL RULES (output is QA-checked automatically — all must pass):
- Use short, punchy sentences (under 20 words each) — this is essential for readability
- First sentence must contain: "{keyword}"
- Add FTC disclosure at the very top: "This article contains affiliate links. We may earn a commission at no extra cost to you."
- Include at least 10 specific data points: exact USD prices, version numbers, feature counts, dB values, ms latency figures, preset counts
- H2 sections: Overview | Top Picks | Comparison Table | Pros & Cons | Best For | Pricing | Verdict
- Comparison table with columns: Plugin | Price | Best For | Platform
- Recommend at least 3 products with their exact USD price and affiliate link
- Do not invent prices or features not in the product data below
- Plain, conversational language — write for a working music producer, not an academic

Products (use what's relevant):
{products_json}

Return ONLY Markdown. No preamble, no commentary.
"""

DEALS_PROMPT = """\
Write a 900–1,200 word "best deals" roundup article for: "{keyword}"

Context: Today is {today}. Write as if these deals are current.

Requirements:
- Open with "{keyword}" in the first sentence
- List at least 5 specific VST plugin deals or sales with: plugin name, normal price USD, sale price USD (use realistic discounts like 30–70% off), vendor name, and what the plugin does
- Use an H2 per deal or a formatted list
- Include a "How to find more deals" section mentioning Plugin Boutique, iZotope sales, Waves sales, Native Instruments sales, and checking vendor newsletters
- Add an FTC disclosure at the top
- Add a "Best Affiliate Deals This Week" callout box (markdown blockquote) with 3 links using the affiliate URLs below
- Include specific dollar amounts, percentages, and at least one "limited time" framing
- Do not fabricate specific coupon codes — say "check vendor site for current codes"

Products/affiliate links to reference:
{products_json}

Return only the article in Markdown format.
"""

REVIEW_PROMPT = """\
Write a 1,000–1,300 word product review for: "{keyword}"

CRITICAL RULES:
- Short sentences (under 20 words) — essential for readability score
- First sentence must contain "{keyword}"
- FTC disclosure at top
- Cover: What it is | Key features with exact specs | USD price | Pros | Cons | Who it's for | 2 Alternatives with prices | Verdict | Where to Buy
- At least 10 data points: prices, version numbers, dB specs, ms values, feature counts
- Plain, direct tone — working music producer audience

Product data:
{products_json}

Return ONLY Markdown.
"""


def pick_prompt(content_type: str, keyword: str, products: list) -> str:
    # Strip internal fields before sending to LLM
    clean = [{k: v for k, v in p.items()
              if k not in ("affiliate_id_placeholder", "affiliate_network")}
             for p in products]
    products_json = json.dumps(clean, indent=2)
    today = date.today().strftime("%B %Y")
    if content_type == "deals":
        return DEALS_PROMPT.format(keyword=keyword, products_json=products_json, today=today)
    elif content_type == "review":
        return REVIEW_PROMPT.format(keyword=keyword, products_json=products_json)
    else:
        return COMPARISON_PROMPT.format(keyword=keyword, products_json=products_json)


def call_gemini(prompt: str) -> str:
    payload = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 8192,
        }
    }).encode()
    url = f"{GEMINI_URL}?key={GEMINI_API_KEY}"
    req = urllib.request.Request(
        url, data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.loads(r.read())
    return data["candidates"][0]["content"]["parts"][0]["text"]


def keyword_to_slug(keyword: str) -> str:
    slug = re.sub(r'[^a-z0-9]+', '-', keyword.lower())
    return slug.strip('-')[:80]


def cluster_to_dir(cluster: str) -> Path:
    return CONTENT_DIR / cluster


def build_frontmatter(keyword: str, cluster: str, content_type: str,
                       products: list, slug: str) -> str:
    title = keyword.title()
    desc = f"Find the {keyword.lower()} — expert comparison with prices, features, and affiliate links."
    product_names = [p["name"] for p in products[:3]]
    tags = list({tag for p in products for tag in p.get("tags", [])})[:5]
    return f"""---
title: "{title}"
description: "{desc}"
slug: "{slug}"
cluster: "{cluster}"
content_type: "{content_type}"
products: {json.dumps(product_names)}
tags: {json.dumps(tags)}
date: "{date.today().isoformat()}"
---

"""


def pick_products_for_keyword(keyword: str, all_products: list,
                               content_type: str) -> list:
    kw_lower = keyword.lower()
    scored = []
    for p in all_products:
        score = 0
        for tag in p.get("tags", []):
            if tag.lower() in kw_lower:
                score += 3
        if p["category"].lower() in kw_lower:
            score += 2
        if p["vendor"].lower() in kw_lower:
            score += 4
        if p["name"].lower() in kw_lower:
            score += 5
        if content_type == "deals":
            score += 1
        scored.append((score, p))
    scored.sort(key=lambda x: x[0], reverse=True)
    top = [p for _, p in scored if _ > 0]
    if len(top) < 2:
        top = [p for _, p in scored[:4]]
    return top[:4]


def load_queue() -> list[dict]:
    if not QUEUE_FILE.exists():
        return []
    with open(QUEUE_FILE, newline="") as f:
        return list(csv.DictReader(f))


def load_processed() -> set[str]:
    if not PROCESSED_FILE.exists():
        return set()
    with open(PROCESSED_FILE, newline="") as f:
        return {row["keyword"].lower() for row in csv.DictReader(f)}


def mark_processed(keyword: str, status: str, score: dict):
    PROCESSED_FILE.parent.mkdir(parents=True, exist_ok=True)
    write_header = not PROCESSED_FILE.exists()
    with open(PROCESSED_FILE, "a", newline="") as f:
        fields = ["keyword", "status", "date", "flesch", "datapoints", "words"]
        writer = csv.DictWriter(f, fieldnames=fields)
        if write_header:
            writer.writeheader()
        writer.writerow({
            "keyword": keyword,
            "status": status,
            "date": date.today().isoformat(),
            "flesch": score.get("flesch", ""),
            "datapoints": score.get("datapoints", ""),
            "words": score.get("words", ""),
        })


def run():
    log("job2", f"Starting content generation — target {ARTICLES_PER_NIGHT} articles")
    all_products = load_json(PRODUCTS_FILE)
    queue = load_queue()
    processed = load_processed()

    pending = [row for row in queue
               if row["keyword"].lower() not in processed]
    batch = pending[:ARTICLES_PER_NIGHT]

    if not batch:
        log("job2", "Queue empty — run Job 1 to harvest more keywords")
        telegram("[Content Generator] Queue empty. Run keyword harvester.")
        return

    shipped = 0
    failed_qa = 0
    human_review = []

    for row in batch:
        keyword = row["keyword"]
        cluster = row.get("cluster", "general")
        content_type = row.get("content_type", "comparison")
        slug = keyword_to_slug(keyword)
        out_dir = cluster_to_dir(cluster)
        out_path = out_dir / f"{slug}.md"

        if out_path.exists():
            log("job2", f"Skip (exists): {slug}")
            mark_processed(keyword, "skipped", {})
            continue

        products = pick_products_for_keyword(keyword, all_products, content_type)
        affiliate_urls = [p["affiliate_url"] for p in products]

        log("job2", f"Generating: {keyword} [{content_type}]")
        content = None
        qa_passed = False
        failures = []
        scores = {}

        for attempt in range(1, QA_MAX_REGENERATIONS + 2):
            try:
                prompt = pick_prompt(content_type, keyword, products)
                raw = call_gemini(prompt)
            except Exception as e:
                log("job2", f"Gemini error on attempt {attempt}: {e}", "ERROR")
                time.sleep(5)
                continue

            qa_passed, failures, scores = check(raw, keyword, affiliate_urls)

            if qa_passed:
                content = raw
                break
            else:
                log("job2",
                    f"QA fail attempt {attempt}/{QA_MAX_REGENERATIONS+1}: "
                    f"{failures}", "WARN")
                if attempt <= QA_MAX_REGENERATIONS:
                    time.sleep(2)

        if qa_passed and content:
            out_dir.mkdir(parents=True, exist_ok=True)
            frontmatter = build_frontmatter(keyword, cluster, content_type,
                                            products, slug)
            out_path.write_text(frontmatter + content, encoding="utf-8")
            log("job2", f"Shipped: {slug} | Flesch={scores.get('flesch')} "
                f"DP={scores.get('datapoints')} W={scores.get('words')}")
            mark_processed(keyword, "shipped", scores)
            shipped += 1
        else:
            log("job2", f"HUMAN REVIEW needed: {keyword} | failures: {failures}", "WARN")
            human_review.append({"keyword": keyword, "failures": failures})
            mark_processed(keyword, "human_review", scores)
            failed_qa += 1

        time.sleep(1)

    summary = (f"[Content Generator] Done: {shipped} shipped, "
               f"{failed_qa} need human review, "
               f"{len(batch) - shipped - failed_qa} skipped.")
    log("job2", summary)
    telegram(summary)

    if human_review:
        review_path = PROCESSED_FILE.parent / "human_review_queue.json"
        existing = []
        if review_path.exists():
            existing = load_json(review_path)
        existing.extend(human_review)
        review_path.write_text(json.dumps(existing, indent=2), encoding="utf-8")

    return shipped


if __name__ == "__main__":
    run()
