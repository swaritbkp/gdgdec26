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
