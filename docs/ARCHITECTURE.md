# Architecture

```
Phones (static/join.html) --POST /api/join, poll GET /api/me?id=--> Railway (FastAPI, 1 replica, in-memory ROOM)
Projector (static/wall.html) --poll GET /api/state--> same instance
Host (wall?host=KEY) --POST /api/pact, /api/seed, /api/reset (X-Host-Key)--> same instance
Background task: every 4 s, tag up to 25 untagged entries with one Gemini call
/api/pact: one Gemini call -> validate -> fallback app/matching.py
```

## Files
```
app/config.py    APP_NAME, ROOM_NAME, MODEL, HOST_KEY, MOCK from env (single source of truth)
app/models.py    pydantic: Entry, TagItem, TagBatch, Pair, PactResult (groups + room_insight); THEMES enum; PALETTE (16 colours)
app/gemini.py    call_gemini(prompt, schema) (timeout 20 s, 1 retry, mock), tag_batch(entries), make_pact(entries)
app/matching.py  validate_pact(pact, ids) -> pairs | None; add_late(pairs, entry); fallback_pairs(entries) (greedy: give/need keyword overlap, then cross-theme, then rest; trio if odd)
app/main.py      FastAPI routes, in-memory ROOM, background tagger (lifespan), static mount LAST
static/join.html static/wall.html static/app.css
tests/test_api.py  tests/test_matching.py   (mock mode)
scripts/verify.sh scripts/smoke.sh scripts/seed_phones.py scripts/load_test.py scripts/list_models.py
railway.json     start command, /healthz healthcheck, 1 replica, restart on failure
fixtures/mock_tags.json fixtures/mock_pact.json fixtures/seed_kasams.json
```

## In-memory state
```python
ROOM = {"name": str, "entries": {id: Entry}, "pact": None | {"pairs": [Pair], "made_at": iso}, "version": int}
Entry = {id: str (uuid4 hex[:10]), name, kasam, created_at, tag: None | {theme, short_label, gives, needs, ok}}
```
`version` increments on every change; clients send `?v=` and server returns 304-like `{"changed": false}` when equal (cheap polling).
Cap 300 entries. Use an asyncio.Lock around writes.

## API
- `GET /healthz` -> `{ok, model, mock, entries}`
- `POST /api/join {name, kasam}` -> `{id}`; 400 on validation. After a pact, the newcomer is added to the smallest group (matching.add_late) with why "Joined late, same energy" and that group's first step.
- `GET /api/me?id=` -> `{entry, pact: null | {color, buddies:[{name, kasam}], why, shared_first_step}}`
- `GET /api/state?v=` -> `{changed, v, app_name, name, count, arriving, cards:[{id, name, short_label, theme}], insight|null, pairs:[...]|null}`; cards only for tagged ok=true entries, untagged ones only counted in `arriving`
- `GET /api/qr.svg` -> QR for the join URL: PUBLIC_URL env (Railway: https://${{RAILWAY_PUBLIC_DOMAIN}}), else `https://` + Host header (the proxy terminates TLS, so request.base_url says http). qrcode SvgPathImage, box_size 12, border 2.
- Host (header X-Host-Key must equal HOST_KEY, constant-time compare): `POST /api/pact`, `POST /api/seed` (loads fixtures/seed_kasams.json), `POST /api/reset`

## Gemini
SDK: `from google import genai; from google.genai import types`;
`client.models.generate_content(model=MODEL, contents=prompt, config=types.GenerateContentConfig(system_instruction=SYS, response_mime_type="application/json", response_schema=Schema, temperature=0.5))`.
Verify signatures against the installed google-genai at Gate 0. Parse with `Schema.model_validate_json(resp.text)`.
Pass entries as `[{"id":..,"label":..,"gives":..,"needs":..,"theme":..}]` (no names needed for pairing; add names after).
Before pairing, any entry still untagged goes in with label=kasam and theme=null (no extra call). Host can press Pact again; it replaces the old pairs.
Log only model, batch size, latency, ok/fail.

## Colours
Pair i gets PALETTE[i % 16] (bright, distinct, readable white text) AND a 2-character code ("A1", "A2"...) always shown huge on both phones, so colour-blind people and rooms with more than 16 pairs still match.

## Why this stack
One container on Railway from a private GitHub repo, polling instead of websockets (works on any venue Wi-Fi and proxy),
Gemini off the critical path so the room experience never stalls.
