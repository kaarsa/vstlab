"""
Job 1 — Keyword Harvester
Runs weekly (Sunday 02:00). Outputs new_keywords to queue.csv.
"""
import csv
import json
import time
import urllib.request
import urllib.parse
from datetime import datetime
from pathlib import Path
from config import QUEUE_FILE, PROCESSED_FILE, KEYWORDS_DIR
from utils import log, telegram

SEED_KEYWORDS = [
    "VST plugin", "reverb VST", "compressor VST", "EQ VST", "delay VST",
    "saturation VST", "limiter VST", "chorus VST", "distortion VST",
    "synth VST", "piano VST", "drum VST", "bass VST", "guitar VST",
    "best DAW", "Ableton Live", "FL Studio", "Logic Pro", "Studio One",
    "Reaper DAW", "Cubase", "Pro Tools", "iZotope", "Waves plugins",
    "Native Instruments", "Plugin Boutique", "FabFilter", "Arturia",
    "free VST plugins", "VST alternatives", "best plugins for mixing",
    "best plugins for mastering", "best plugins for recording",
]

INTENT_TEMPLATES = [
    "best {kw} for {use}",
    "{kw} vs",
    "free alternatives to {kw}",
    "best free {kw}",
    "{kw} review",
    "cheapest {kw}",
    "{kw} for beginners",
    "{kw} for {daw}",
]

USE_CASES = ["vocals", "mixing", "mastering", "lo-fi", "trap", "ambient",
             "metal", "pop", "hip-hop", "electronic", "film scoring", "podcasting"]
DAWS = ["Ableton", "FL Studio", "Logic Pro", "Reaper", "Studio One", "Pro Tools"]


def google_autocomplete(query: str) -> list[str]:
    encoded = urllib.parse.quote(query)
    url = f"https://suggestqueries.google.com/complete/search?client=firefox&q={encoded}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=8) as r:
            data = json.loads(r.read())
            return data[1] if len(data) > 1 else []
    except Exception as e:
        log("job1", f"Autocomplete failed for '{query}': {e}", "WARN")
        return []


def load_existing() -> set[str]:
    existing = set()
    for f in [QUEUE_FILE, PROCESSED_FILE]:
        if f.exists():
            with open(f) as fh:
                reader = csv.DictReader(fh)
                for row in reader:
                    existing.add(row.get("keyword", "").lower().strip())
    return existing


def score_keyword(kw: str) -> dict:
    words = kw.split()
    intent_signals = ["best", "vs", "alternative", "review", "cheap", "free", "top"]
    has_intent = any(s in kw.lower() for s in intent_signals)
    is_long_tail = len(words) >= 3
    score = (2 if has_intent else 0) + (2 if is_long_tail else 0) + len(words)
    return {
        "keyword": kw,
        "score": score,
        "intent": "buyer" if has_intent else "informational",
        "word_count": len(words),
        "added": datetime.now().strftime("%Y-%m-%d"),
    }


def run():
    log("job1", "Starting keyword harvest")
    existing = load_existing()
    new_keywords = []

    queries = list(SEED_KEYWORDS)
    for seed in SEED_KEYWORDS[:10]:
        for use in USE_CASES[:4]:
            queries.append(f"best {seed} for {use}")
        for daw in DAWS[:3]:
            queries.append(f"{seed} for {daw}")

    seen_this_run = set()
    for query in queries:
        suggestions = google_autocomplete(query)
        for s in suggestions:
            s_clean = s.strip().lower()
            if (s_clean not in existing and
                    s_clean not in seen_this_run and
                    len(s_clean.split()) >= 3 and
                    any(t in s_clean for t in ["vst", "plugin", "daw", "reverb",
                                                "compressor", "eq", "synth", "ableton",
                                                "fl studio", "logic", "waves", "izotope"])):
                seen_this_run.add(s_clean)
                new_keywords.append(score_keyword(s))
        time.sleep(0.3)

    new_keywords.sort(key=lambda x: x["score"], reverse=True)

    KEYWORDS_DIR.mkdir(parents=True, exist_ok=True)
    write_header = not QUEUE_FILE.exists()
    with open(QUEUE_FILE, "a", newline="") as f:
        fields = ["keyword", "score", "intent", "word_count", "added"]
        writer = csv.DictWriter(f, fieldnames=fields)
        if write_header:
            writer.writeheader()
        writer.writerows(new_keywords)

    msg = f"Job1 done: {len(new_keywords)} new keywords added to queue."
    log("job1", msg)
    telegram(f"[Keyword Harvester] {msg}")
    return len(new_keywords)


if __name__ == "__main__":
    run()
