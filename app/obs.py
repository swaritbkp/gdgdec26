"""Observability: structured JSON logs and in-process metrics."""
import json
import logging
import time
from collections import defaultdict, deque

log = logging.getLogger("whisker.obs")


def jlog(event: str, **kw) -> None:
    log.info(json.dumps({"event": event, "ts": round(time.time(), 3), **kw}, default=str))


class Metrics:
    def __init__(self):
        self.reset()

    def reset(self):
        self.counters = defaultdict(int)
        self.lat = defaultdict(lambda: deque(maxlen=2000))
        self.tokens_in = 0
        self.tokens_out = 0
        self.started = time.time()

    def inc(self, name: str, n: int = 1):
        self.counters[name] += n

    def observe(self, name: str, ms: float):
        self.lat[name].append(ms)

    @staticmethod
    def _pct(vals, p):
        if not vals:
            return None
        s = sorted(vals)
        return round(s[min(len(s) - 1, int(len(s) * p))], 1)

    def snapshot(self, price_in: float, price_out: float) -> dict:
        lat = {k: {"n": len(v), "p50_ms": self._pct(v, .5), "p95_ms": self._pct(v, .95)} for k, v in self.lat.items()}
        calls = self.counters["gemini_ok"] + self.counters["gemini_fail"]
        cost = (self.tokens_in * price_in + self.tokens_out * price_out) / 1e6
        return {
            "uptime_s": round(time.time() - self.started),
            "counters": dict(self.counters),
            "latency": lat,
            "gemini": {"calls": calls, "ok": self.counters["gemini_ok"], "fail": self.counters["gemini_fail"],
                       "fallbacks": self.counters["fallback"], "circuit_open_skips": self.counters["circuit_skip"],
                       "tokens_in": self.tokens_in, "tokens_out": self.tokens_out,
                       "est_cost_usd": round(cost, 5)},
        }


METRICS = Metrics()
