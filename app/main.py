"""Whisker Pact: live room pacts. One process, state in memory by design."""
import asyncio
import hmac
import io
import json
import logging
import re
import time
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path

import qrcode
import qrcode.image.svg
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app import config
from app import gemini as coach
from app.gemini import ModelError, make_pact, tag_batch
from app.matching import add_late, fallback_pairs, validate_pact
from app.models import PALETTE, Group, JoinIn, Plan, Rescue

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("whisker")
ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "static"

BAD = re.compile(r"\S+@\S+|\+?\d[\d\s-]{7,}|https?://|www\.", re.IGNORECASE)
CODES = [f"{a}{n}" for a in "ABCDEFGHJK" for n in range(1, 10)]

ROOM: dict = {}
LOCK = asyncio.Lock()


def reset_room() -> None:
    ROOM.clear()
    ROOM.update({"entries": {}, "groups": None, "insight": None, "version": 1, "pacting": False, "late": set()})


reset_room()


def bump() -> None:
    ROOM["version"] += 1


def _group_payload(i: int, g: Group) -> dict:
    bg, fg = PALETTE[i % len(PALETTE)]
    members = [ROOM["entries"][x] for x in g.ids if x in ROOM["entries"]]
    return {
        "code": CODES[i % len(CODES)],
        "color": bg,
        "text": fg,
        "names": [m["name"] for m in members],
        "labels": [((m.get("tag") or {}).get("short_label") or m["kasam"]) for m in members],
        "why": g.why,
        "shared_first_step": g.shared_first_step,
        "ids": list(g.ids),
    }


async def tag_pending() -> None:
    pending = [dict(e) for e in ROOM["entries"].values() if e.get("tag") is None][: config.TAG_BATCH]
    if not pending:
        return
    try:
        items = await tag_batch(pending)
    except ModelError:
        return
    async with LOCK:
        for it in items:
            e = ROOM["entries"].get(it.id)
            if e is not None and e.get("tag") is None:
                e["tag"] = {"ok": it.ok, "theme": it.theme.value, "short_label": it.short_label,
                            "gives": it.gives, "needs": it.needs}
        bump()


async def tagger_loop() -> None:
    while True:
        try:
            await tag_pending()
        except Exception:
            log.exception("tagger error")
        await asyncio.sleep(config.TAG_INTERVAL_S)


@asynccontextmanager
async def lifespan(_app):
    task = asyncio.create_task(tagger_loop())
    yield
    task.cancel()


app = FastAPI(title=config.APP_NAME, lifespan=lifespan)


def require_host(key: str | None) -> None:
    if not config.HOST_KEY or not key or not hmac.compare_digest(key, config.HOST_KEY):
        raise HTTPException(401, "Host key needed")


@app.get("/healthz")
def healthz():
    from app import gemini as g
    return {"ok": True, "model": g._model_cache or config.GEMINI_MODEL, "mock": config.mock(), "entries": len(ROOM["entries"])}


@app.post("/api/join")
async def join(body: JoinIn):
    name, kasam = body.name.strip(), " ".join(body.kasam.split())
    if not 1 <= len(name) <= 20:
        raise HTTPException(400, "First name, 1 to 20 letters")
    if not 3 <= len(kasam) <= 120:
        raise HTTPException(400, "Kasam needs 3 to 120 characters")
    if BAD.search(name) or BAD.search(kasam):
        raise HTTPException(400, "No emails, phone numbers or links please")
    async with LOCK:
        if len(ROOM["entries"]) >= config.MAX_ENTRIES:
            raise HTTPException(429, "The room is full")
        eid = uuid.uuid4().hex[:10]
        ROOM["entries"][eid] = {"id": eid, "name": name, "kasam": kasam, "tag": None,
                                "created_at": datetime.now(timezone.utc).isoformat()}
        if ROOM["groups"]:
            add_late(ROOM["groups"], eid)
            ROOM["late"].add(eid)
        bump()
    return {"id": eid}


@app.get("/api/me")
def me(id: str = ""):
    e = ROOM["entries"].get(id)
    if not e:
        raise HTTPException(404, "Not in this room. Join again.")
    out = {"entry": {"name": e["name"], "kasam": e["kasam"]}, "pact": None, "app_name": config.APP_NAME}
    for i, g in enumerate(ROOM["groups"] or []):
        if id in g.ids:
            p = _group_payload(i, g)
            buddies = [{"name": ROOM["entries"][x]["name"], "kasam": ROOM["entries"][x]["kasam"]}
                       for x in g.ids if x != id and x in ROOM["entries"]]
            out["pact"] = {"code": p["code"], "color": p["color"], "text": p["text"], "buddies": buddies,
                           "why": "Joined late, same energy" if id in ROOM["late"] else g.why,
                           "shared_first_step": g.shared_first_step}
    return out


@app.get("/api/state")
def state(v: int = 0):
    if v and v == ROOM["version"]:
        return {"changed": False, "v": v}
    entries = list(ROOM["entries"].values())
    cards = [{"id": e["id"], "name": e["name"], "short_label": e["tag"]["short_label"], "theme": e["tag"]["theme"]}
             for e in entries if e.get("tag") and e["tag"]["ok"]]
    arriving = sum(1 for e in entries if e.get("tag") is None)
    pairs = None
    if ROOM["groups"]:
        pairs = []
        for i, g in enumerate(ROOM["groups"]):
            p = _group_payload(i, g)
            p.pop("ids")
            pairs.append(p)
    return {"changed": True, "v": ROOM["version"], "app_name": config.APP_NAME, "name": config.ROOM_NAME,
            "count": len(cards) + arriving, "arriving": arriving, "cards": cards,
            "insight": ROOM["insight"], "pairs": pairs, "pacting": ROOM["pacting"]}


def _join_url(request: Request) -> str:
    if config.PUBLIC_URL:
        return config.PUBLIC_URL + "/"
    host = request.headers.get("x-forwarded-host") or request.headers.get("host", "localhost")
    scheme = "http" if host.startswith(("localhost", "127.")) else "https"
    return f"{scheme}://{host}/"


@app.get("/api/qr.svg")
def qr(request: Request):
    img = qrcode.make(_join_url(request), image_factory=qrcode.image.svg.SvgPathImage, box_size=12, border=2)
    buf = io.BytesIO()
    img.save(buf)
    return Response(buf.getvalue(), media_type="image/svg+xml")


@app.get("/api/join-url")
def join_url(request: Request):
    return {"url": _join_url(request)}


@app.post("/api/pact")
async def pact(x_host_key: str | None = Header(default=None)):
    require_host(x_host_key)
    async with LOCK:
        entries = [dict(e) for e in ROOM["entries"].values() if not (e.get("tag") and not e["tag"]["ok"])]
        ROOM["pacting"] = True
        bump()
    if len(entries) < 2:
        ROOM["pacting"] = False
        raise HTTPException(400, "Need at least 2 people")
    ids = [e["id"] for e in entries]
    t = time.time()
    groups, insight, source = None, None, ("mock" if config.mock() else "gemini")
    try:
        res = await make_pact(entries)
        groups = validate_pact(res, ids)
        insight = res.room_insight or None
    except ModelError:
        pass
    if groups is None:
        groups, source = fallback_pairs(entries), "fallback"
    async with LOCK:
        ROOM["groups"], ROOM["insight"], ROOM["pacting"] = groups, insight, False
        bump()
    log.info("pact source=%s groups=%d ms=%d", source, len(groups), (time.time() - t) * 1000)
    return {"pairs": [{"code": _group_payload(i, g)["code"], "size": len(g.ids)} for i, g in enumerate(groups)],
            "source": source, "insight": insight}


@app.post("/api/seed")
async def seed(x_host_key: str | None = Header(default=None)):
    require_host(x_host_key)
    rows = json.loads((ROOT / "fixtures" / "seed_kasams.json").read_text())
    for name, kasam in rows:
        await join(JoinIn(name=name, kasam=kasam))
    return {"seeded": len(rows)}


@app.post("/api/reset")
async def reset(x_host_key: str | None = Header(default=None)):
    require_host(x_host_key)
    async with LOCK:
        v = ROOM["version"]
        reset_room()
        ROOM["version"] = v + 1
    return {"ok": True}


class KasamIn(BaseModel):
    kasam: str


class PlanIn(BaseModel):
    id: str


class RescueIn(BaseModel):
    kasam: str
    step: str = ""


def _clean_kasam(k: str) -> str:
    k = " ".join(k.split())
    if not 3 <= len(k) <= 120 or BAD.search(k):
        raise HTTPException(400, "Kasam needs 3 to 120 characters, no contact details")
    return k


@app.post("/api/sharpen")
async def sharpen_ep(body: KasamIn):
    k = _clean_kasam(body.kasam)
    try:
        return (await coach.sharpen(k)).model_dump()
    except ModelError:
        raise HTTPException(503, "Coach is busy. Your kasam is fine as it is.") from None


FALLBACK_PLAN = Plan(days=["Pick the exact time and place, and set an alarm", "Do a 2-minute version", "Do 5 minutes",
                           "Do it right after something you already do daily", "Do the full version once",
                           "Set things out tonight so tomorrow is easy", "Do it and text your buddy how the week went"],
                     if_then="If I finish dinner, then I start my kasam for 2 minutes")


@app.post("/api/plan")
async def plan_ep(body: PlanIn):
    e = ROOM["entries"].get(body.id)
    if not e:
        raise HTTPException(404, "Not in this room")
    if e.get("plan"):
        return e["plan"]
    try:
        p = (await coach.plan(e["kasam"])).model_dump()
    except ModelError:
        p = FALLBACK_PLAN.model_dump()
    e["plan"] = p
    return p


@app.post("/api/rescue")
async def rescue_ep(body: RescueIn):
    k = _clean_kasam(body.kasam)
    step = " ".join(body.step.split())[:120]
    try:
        return (await coach.rescue(k, step)).model_dump()
    except ModelError:
        return Rescue(mini="Do just 2 minutes of it right now, then tick it off. Never miss twice.").model_dump()


@app.get("/")
def join_page():
    return FileResponse(STATIC / "join.html")


@app.get("/wall")
def wall_page():
    return FileResponse(STATIC / "wall.html")


app.mount("/static", StaticFiles(directory=STATIC), name="static")
