import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
STATE = ROOT / "state"
STATE.mkdir(exist_ok=True)


def get(name, default=""):
    return os.getenv(name, default).strip()


PAGE_ID = get("FB_PAGE_ID")
TOKEN = get("FB_PAGE_ACCESS_TOKEN")
GRAPH_VERSION = get("GRAPH_VERSION", "v21.0")
LLM_KEY = get("LLM_API_KEY")
LLM_URL = get("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
LLM_MODEL = get("LLM_MODEL", "gpt-4o-mini")
REPLY_MODE = get("REPLY_MODE", "review").lower()
PAGE_NAME = get("PAGE_NAME", "My Page")
OWNER = get("OWNER_NAME", "")
LANGUAGE = get("LANGUAGE", "Egyptian Arabic")
