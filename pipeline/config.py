import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).parent.parent
load_dotenv(ROOT / ".env")

# LLM
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# Paths
DATA_DIR = ROOT / "data"
KEYWORDS_DIR = DATA_DIR / "keywords"
CONTENT_DIR = ROOT / "site" / "src" / "content"
PRODUCTS_FILE = DATA_DIR / "products" / "products.json"
LOGS_DIR = ROOT / "logs"
QUEUE_FILE = KEYWORDS_DIR / "queue.csv"
PROCESSED_FILE = KEYWORDS_DIR / "processed.csv"

# Pipeline settings
ARTICLES_PER_NIGHT = 15
QA_MAX_REGENERATIONS = 2
QA_FLESCH_MIN = 50
QA_DATAPOINTS_MIN = 8
QA_ORIGINALITY_MAX = 0.15  # max phrase overlap fraction

# Site
SITE_URL = os.getenv("SITE_URL", "https://example.com")
GITHUB_REPO = os.getenv("GITHUB_REPO", "")

# Notifications
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

# Affiliate
PLUGIN_BOUTIQUE_ID = os.getenv("PLUGIN_BOUTIQUE_AFFILIATE_ID", "")
NI_ID = os.getenv("NATIVE_INSTRUMENTS_AFFILIATE_ID", "")
IZOTOPE_ID = os.getenv("IZOTOPE_AFFILIATE_ID", "")
