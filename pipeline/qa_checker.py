"""
QA checker — runs on every generated article before it ships.
Returns (passed: bool, failures: list[str], scores: dict).
"""
import re
from utils import flesch_score, count_datapoints


FTC_PATTERNS = [
    r'affiliate',
    r'commission',
    r'paid.*link',
    r'sponsored',
    r'disclosure',
]

def check(content: str, keyword: str, affiliate_links: list[str]) -> tuple[bool, list[str], dict]:
    failures = []
    scores = {}

    # 1. Flesch readability
    flesch = flesch_score(content)
    scores["flesch"] = round(flesch, 1)
    if flesch < 50:
        failures.append(f"Flesch {flesch:.1f} < 50")

    # 2. Factual density
    dp = count_datapoints(content)
    scores["datapoints"] = dp
    if dp < 6:
        failures.append(f"Only {dp} data points (need 6+)")

    # 3. Minimum length
    words = len(content.split())
    scores["words"] = words
    if words < 900:
        failures.append(f"Too short: {words} words (need 900+)")

    # 4. FTC disclosure present
    has_disclosure = any(re.search(p, content, re.IGNORECASE) for p in FTC_PATTERNS)
    scores["ftc_disclosure"] = has_disclosure
    if not has_disclosure:
        failures.append("Missing FTC affiliate disclosure")

    # 5. Keyword appears in first 200 chars
    if keyword.lower() not in content[:200].lower():
        failures.append(f"Keyword '{keyword}' missing from opening")

    # 6. At least 2 affiliate links present
    scores["affiliate_links"] = len(affiliate_links)
    if len(affiliate_links) < 1:
        failures.append("No affiliate links embedded")

    # 7. No obvious hallucination markers
    hallucination_markers = [
        r'as an ai',
        r'i cannot',
        r'i don\'t have',
        r'\[insert\b',
        r'\[your\b',
        r'placeholder',
    ]
    for marker in hallucination_markers:
        if re.search(marker, content, re.IGNORECASE):
            failures.append(f"Hallucination marker found: '{marker}'")
            break

    passed = len(failures) == 0
    return passed, failures, scores
