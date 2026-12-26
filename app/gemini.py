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


async def call_gemini(system: str, prompt: str, schema):
    from google.genai import types

    def _do():
        return _get_client().models.generate_content(
            model=config.GEMINI_MODEL,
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
            log.info("gemini ok model=%s ms=%d", config.GEMINI_MODEL, (time.time() - t) * 1000)
            return out
        except Exception as e:  # noqa: BLE001
            last = e
            log.warning("gemini fail attempt=%d model=%s err=%s", attempt + 1, config.GEMINI_MODEL, type(e).__name__)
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
