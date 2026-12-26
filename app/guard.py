"""Security guardrails: input rules, injection/abuse screen, per-IP rate limits."""
import re
import time
from collections import defaultdict, deque

CONTACT = re.compile(r"\S+@\S+|\+?\d[\d\s-]{7,}|https?://|www\.", re.IGNORECASE)
INJECTION = re.compile(
    r"ignore (all |the )?(previous|above|prior)|system prompt|you are now|act as|disregard|jailbreak|"
    r"<\s*/?\s*(script|system|im_start)|\{\{|\}\}|developer mode|pretend to be", re.IGNORECASE)
ABUSE = re.compile(r"\b(fuck|shit|bitch|bastard|slut|whore|chutiya|madarchod|behenchod|bhenchod|gaand|randi|kill (him|her|them|you))\b", re.IGNORECASE)


def screen(text: str) -> str | None:
    """Return a reason if the text must be hidden from the wall, else None."""
    if INJECTION.search(text):
        return "injection"
    if ABUSE.search(text):
        return "abuse"
    return None


class RateLimiter:
    """Sliding-window limit per (bucket, client ip)."""

    def __init__(self):
        self.hits: dict[tuple[str, str], deque] = defaultdict(deque)

    def allow(self, bucket: str, ip: str, limit: int, window_s: float = 60.0) -> bool:
        now = time.monotonic()
        q = self.hits[(bucket, ip)]
        while q and now - q[0] > window_s:
            q.popleft()
        if len(q) >= limit:
            return False
        q.append(now)
        return True

    def reset(self):
        self.hits.clear()


LIMITER = RateLimiter()


def client_ip(request) -> str:
    fwd = request.headers.get("x-forwarded-for", "")
    return (fwd.split(",")[0].strip() if fwd else (request.client.host if request.client else "?"))[:64]


SECURITY_HEADERS = {
    "Content-Security-Policy": ("default-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; "
                                "script-src 'self' 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; "
                                "base-uri 'none'; form-action 'self'"),
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "X-Frame-Options": "DENY",
    "Permissions-Policy": "microphone=(self), camera=(), geolocation=()",
}
