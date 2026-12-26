import asyncio

import pytest

from app import main
from app.models import Group, PactResult
from tests.conftest import H


def join(c, name="Asha", kasam="Run 3 mornings a week"):
    r = c.post("/api/join", json={"name": name, "kasam": kasam})
    assert r.status_code == 200, r.text
    return r.json()["id"]


def tag_now():
    asyncio.run(main.tag_pending())


def test_healthz(client):
    r = client.get("/healthz").json()
    assert r["ok"] and r["mock"] is True


@pytest.mark.parametrize("name,kasam", [
    ("", "Run daily"), ("A" * 21, "Run daily"), ("Asha", "ab"), ("Asha", "x" * 121),
    ("Asha", "mail me a@b.com"), ("Asha", "call +91 98765 43210"), ("Asha", "see https://x.y"), ("www.site", "Run daily"),
])
def test_join_rejects(client, name, kasam):
    assert client.post("/api/join", json={"name": name, "kasam": kasam}).status_code == 400


def test_untagged_text_never_on_wall(client):
    join(client, kasam="Read 12 books")
    s = client.get("/api/state").json()
    assert s["cards"] == [] and s["arriving"] == 1 and s["count"] == 1


def test_tagger_tags_and_hides_not_ok(client):
    a = join(client, kasam="Read 12 books")
    b = join(client, "Dev", "something odd")
    tag_now()
    main.ROOM["entries"][b]["tag"]["ok"] = False
    main.bump()
    s = client.get("/api/state").json()
    assert [c["id"] for c in s["cards"]] == [a]
    assert s["cards"][0]["theme"] == "Mind"


def test_pact_needs_host_key(client):
    join(client)
    join(client, "Dev", "Sleep by 11")
    assert client.post("/api/pact").status_code == 401
    assert client.post("/api/pact", headers={"X-Host-Key": "wrong"}).status_code == 401


@pytest.mark.parametrize("n", [2, 5, 8, 11])
def test_pact_every_id_once(client, n):
    ids = [join(client, f"P{i}", "Walk daily") for i in range(n)]
    tag_now()
    r = client.post("/api/pact", headers=H).json()
    seen = [x for g in main.ROOM["groups"] for x in g.ids]
    assert sorted(seen) == sorted(ids)
    sizes = sorted(len(g.ids) for g in main.ROOM["groups"])
    assert sizes.count(3) == (n % 2) and all(s in (2, 3) for s in sizes)
    assert r["insight"]


def test_bad_gemini_pact_uses_fallback(client, monkeypatch):
    ids = [join(client, f"P{i}", "Read more") for i in range(4)]

    async def bad(entries):
        return PactResult(groups=[Group(ids=[ids[0], ids[0]], why="x", shared_first_step="y")])

    monkeypatch.setattr(main, "make_pact", bad)
    r = client.post("/api/pact", headers=H).json()
    assert r["source"] == "fallback"
    assert sorted(x for g in main.ROOM["groups"] for x in g.ids) == sorted(ids)


def test_me_after_pact_and_late_join(client):
    a = join(client)
    b = join(client, "Dev", "Sleep by 11")
    assert client.get(f"/api/me?id={a}").json()["pact"] is None
    client.post("/api/pact", headers=H)
    m = client.get(f"/api/me?id={a}").json()["pact"]
    assert m["code"] == "A1" and m["buddies"][0]["name"] == "Dev" and m["color"].startswith("#")
    c = join(client, "Late", "Drink water")
    lm = client.get(f"/api/me?id={c}").json()["pact"]
    assert lm["why"] == "Joined late, same energy" and len(lm["buddies"]) == 2
    assert b in main.ROOM["groups"][0].ids


def test_insight_and_pairs_in_state(client):
    for i in range(4):
        join(client, f"P{i}", "Run daily")
    client.post("/api/pact", headers=H)
    s = client.get("/api/state").json()
    assert s["insight"] and len(s["pairs"]) == 2 and "ids" not in s["pairs"][0]


def test_state_version_short_circuit(client):
    s = client.get("/api/state").json()
    assert client.get(f"/api/state?v={s['v']}").json() == {"changed": False, "v": s["v"]}


def test_reset_and_seed(client):
    assert client.post("/api/seed", headers=H).json()["seeded"] == 12
    assert client.get("/healthz").json()["entries"] == 12
    client.post("/api/reset", headers=H)
    assert client.get("/healthz").json()["entries"] == 0


def test_qr_svg(client):
    r = client.get("/api/qr.svg")
    assert r.status_code == 200 and b"<svg" in r.content[:300]


def test_app_name_from_env(client, monkeypatch):
    monkeypatch.setattr(main.config, "APP_NAME", "Test Name")
    assert client.get("/api/state").json()["app_name"] == "Test Name"


def test_pages_serve(client):
    assert client.get("/").status_code == 200
    assert client.get("/wall").status_code == 200


def test_no_kasam_in_logs(client, caplog):
    join(client, "Secret", "very private kasam text")
    tag_now()
    assert "very private kasam text" not in caplog.text


def test_hidden_overlays_never_block_clicks():
    from pathlib import Path
    css = Path("static/app.css").read_text()
    assert "[hidden]{display:none!important}" in css.replace(" ", "")


def test_sharpen(client):
    r = client.post("/api/sharpen", json={"kasam": "exercise more"}).json()
    assert r["sharper"] and r["why"]
    assert client.post("/api/sharpen", json={"kasam": "call 98765 43210"}).status_code == 400


def test_plan_is_seven_days_and_cached(client):
    a = join(client)
    p = client.post("/api/plan", json={"id": a}).json()
    assert len(p["days"]) == 7 and p["if_then"].startswith("If")
    assert client.post("/api/plan", json={"id": a}).json() == p
    assert client.post("/api/plan", json={"id": "nope"}).status_code == 404


def test_plan_falls_back_when_model_fails(client, monkeypatch):
    from app.gemini import ModelError

    async def boom(k):
        raise ModelError("x")

    monkeypatch.setattr(main.coach, "plan", boom)
    a = join(client)
    assert len(client.post("/api/plan", json={"id": a}).json()["days"]) == 7


def test_rescue(client):
    r = client.post("/api/rescue", json={"kasam": "Read 10 pages", "step": "Do 5 minutes"}).json()
    assert "2 minutes" in r["mini"]
