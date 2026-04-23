import re
import math
import json
import urllib.request
import urllib.parse
from pathlib import Path
from datetime import datetime
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, LOGS_DIR


def log(job: str, msg: str, level: str = "INFO"):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] [{level}] [{job}] {msg}"
    print(line)
    LOGS_DIR.mkdir(exist_ok=True)
    with open(LOGS_DIR / f"{job}.log", "a") as f:
        f.write(line + "\n")


def telegram(msg: str):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        log("telegram", "No credentials configured — skipping ping", "WARN")
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    data = urllib.parse.urlencode({"chat_id": TELEGRAM_CHAT_ID, "text": msg}).encode()
    try:
        urllib.request.urlopen(url, data=data, timeout=10)
    except Exception as e:
        log("telegram", f"Failed: {e}", "ERROR")


def flesch_score(text: str) -> float:
    sentences = max(1, len(re.findall(r'[.!?]+', text)))
    words = text.split()
    if not words:
        return 0
    syllables = sum(_count_syllables(w) for w in words)
    return 206.835 - 1.015 * (len(words) / sentences) - 84.6 * (syllables / len(words))


def _count_syllables(word: str) -> int:
    word = word.lower().strip(".,!?;:'\"")
    if not word:
        return 1
    count = len(re.findall(r'[aeiou]+', word))
    if word.endswith('e') and count > 1:
        count -= 1
    return max(1, count)


def count_datapoints(text: str) -> int:
    patterns = [
        r'[\$€£][\d,]+(?:\.\d+)?',    # prices with currency symbols
        r'\d+(?:\.\d+)?\s*(?:USD|dollars?)',  # prices written out
        r'\d+%',                        # percentages
        r'20\d{2}',                     # years 2000-2099
        r'\d+[\s-]?(?:Hz|kHz|ms|dB|bit|kbps|bpm)',  # audio/music specs
        r'(?:version|v\.?)\s*\d+[\.\d]*',            # version numbers
        r'\d+\s*(?:plugins?|instruments?|effects?|presets?|tracks?|bands?|voices?)',
        r'\d+[-\s]band',                # "24-band" etc
        r'\d+\s*(?:ms|milliseconds?)',  # latency
    ]
    hits = set()
    for p in patterns:
        hits.update(re.findall(p, text, re.IGNORECASE))
    return len(hits)


def load_json(path: Path) -> dict | list:
    with open(path) as f:
        return json.load(f)


def save_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
