"""Gemini calls: background tagging and room pairing. Mock mode uses fixtures."""
import asyncio
import json
import logging
import re
import time
from pathlib import Path

from app import config
from app.matching import DEFAULT_STEP, DEFAULT_WHY, fallback_pairs
from app.models import THEMES, PactResult, TagBatch, TagItem

log = logging.getLogger("whisker.gemini")
ROOT = Path(__file__).resolve().parent.parent
PROMPTS = ROOT / "prompts"
FIXTURES = ROOT / "fixtures"


class ModelError(Exception):
    pass


_client = None


def _get_client():
    global _client
    if _client is None:
        import os

        from google import genai

        _client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    return _client


def _clip(s: str, n: int) -> str:
    s = (s or "").strip()
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


_model_cache: str | None = None
SKIP = ("lite", "image", "tts", "live", "audio", "embedding", "thinking", "exp", "preview", "8b")


def pick_model(names: list[str]) -> str | None:
    """Newest stable text 'flash' model from a list of model names."""
    def ver(n: str):
        m = re.search(r"gemini-(\d+(?:\.\d+)?)", n)
        return float(m.group(1)) if m else 0.0

    ok = [n.split("/")[-1] for n in names if "flash" in n and not any(k in n for k in SKIP)]
    return max(ok, key=ver) if ok else None


def resolve_model() -> str:
    global _model_cache
    if config.GEMINI_MODEL and config.GEMINI_MODEL != "auto":
        return config.GEMINI_MODEL
    if _model_cache is None:
        names = []
        for m in _get_client().models.list():
            if "generateContent" in (getattr(m, "supported_actions", None) or []):
                names.append(m.name)
        _model_cache = pick_model(names) or "gemini-2.5-flash"
        log.info("auto model=%s", _model_cache)
    return _model_cache


async def call_gemini(system: str, prompt: str, schema):
    from google.genai import types

    model = await asyncio.to_thread(resolve_model)

    def _do():
        return _get_client().models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system,
                response_mime_type="application/json",
                response_schema=schema,
                temperature=0.5,
            ),
        )

    last = None
    for attempt in range(2):
        t = time.time()
        try:
            resp = await asyncio.wait_for(asyncio.to_thread(_do), 20)
            out = schema.model_validate_json(resp.text)
            log.info("gemini ok model=%s ms=%d", model, (time.time() - t) * 1000)
            return out
        except Exception as e:  # noqa: BLE001
            last = e
            log.warning("gemini fail attempt=%d model=%s err=%s", attempt + 1, model, type(e).__name__)
    raise ModelError(str(last))


def _mock_tag(e: dict) -> TagItem:
    rules = json.loads((FIXTURES / "mock_tags.json").read_text())
    text = e["kasam"].lower()
    theme, gives, needs = rules["default"]
    for pattern, th, gv, nd in rules["rules"]:
        if re.search(pattern, text):
            theme, gives, needs = th, gv, nd
            break
    return TagItem(id=e["id"], ok=True, theme=theme, short_label=_clip(e["kasam"], 40), gives=gives, needs=needs)


async def tag_batch(entries: list[dict]) -> list[TagItem]:
    if config.mock():
        return [_mock_tag(e) for e in entries]
    system = (PROMPTS / "tag_system.md").read_text()
    payload = json.dumps([{"id": e["id"], "kasam": e["kasam"]} for e in entries], ensure_ascii=False)
    out = await call_gemini(system, f"Entries:\n{payload}", TagBatch)
    ids = {e["id"] for e in entries}
    items = []
    for it in out.items:
        if it.id in ids and it.theme.value in THEMES:
            it.short_label = _clip(it.short_label, 40)
            it.gives, it.needs = _clip(it.gives, 40), _clip(it.needs, 40)
            items.append(it)
    return items


async def make_pact(entries: list[dict]) -> PactResult:
    if config.mock():
        text = json.loads((FIXTURES / "mock_pact.json").read_text())
        groups = fallback_pairs(entries)
        for g in groups:
            g.why, g.shared_first_step = text["why"], text["shared_first_step"]
        return PactResult(groups=groups, room_insight="This room wants steadier days and better nights")
    system = (PROMPTS / "pact_system.md").read_text()
    rows = []
    for e in entries:
        tag = e.get("tag") or {}
        rows.append({"id": e["id"], "label": tag.get("short_label") or e["kasam"], "theme": tag.get("theme"),
                     "gives": tag.get("gives", ""), "needs": tag.get("needs", "")})
    out = await call_gemini(system, "Entries:\n" + json.dumps(rows, ensure_ascii=False), PactResult)
    for g in out.groups:
        g.why = _clip(g.why, 110) or DEFAULT_WHY
        g.shared_first_step = _clip(g.shared_first_step, 110) or DEFAULT_STEP
    out.room_insight = _clip(out.room_insight, 100)
    return out
