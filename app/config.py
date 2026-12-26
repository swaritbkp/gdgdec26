"""Single source of truth for settings (all from env)."""
import os


def _env(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


APP_NAME = _env("APP_NAME", "Whisker Pact")
ROOM_NAME = _env("ROOM_NAME", "GDG Chandigarh")
GEMINI_MODEL = _env("GEMINI_MODEL", "auto")  # "auto" = pick newest stable flash model at first call
HOST_KEY = _env("HOST_KEY")
_pu = _env("PUBLIC_URL").rstrip("/")
PUBLIC_URL = _pu if "." in _pu.split("//")[-1] else ""  # ignore unresolved references like "https://"
MAX_ENTRIES = 300
TAG_INTERVAL_S = 4.0
TAG_BATCH = 25


def mock() -> bool:
    return _env("GEMINI_MOCK", "0") == "1" or not _env("GEMINI_API_KEY")

JOIN_PER_MIN = int(_env("JOIN_PER_MIN", "120"))      # per client IP; venue Wi-Fi shares one IP, so keep generous
COACH_PER_MIN = int(_env("COACH_PER_MIN", "60"))     # sharpen / plan / rescue per client IP
PRICE_IN_PER_M = float(_env("GEMINI_PRICE_IN_PER_M", "0.30"))    # USD per 1M input tokens (estimate; set to your model's price)
PRICE_OUT_PER_M = float(_env("GEMINI_PRICE_OUT_PER_M", "2.50"))  # USD per 1M output tokens (estimate)
BREAKER_FAILS = 3
BREAKER_COOLDOWN_S = 60.0
PROMPT_VERSION = _env("PROMPT_VERSION", "v1")  # prompts/<version>/*.md; logged with every Gemini call
PACT_TIMEOUT_S = float(os.getenv("PACT_TIMEOUT_S", "55"))
