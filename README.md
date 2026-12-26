# Whisker Pact 🐱🌸

**Two strangers, one pact.** A live room experience for keeping New Year resolutions, built at the GDG Chandigarh meetup (Dec 26, 2026).

Everyone in the room scans a QR and drops one resolution (a *kasam*). Gemini sorts them live on the projector, then pairs strangers whose habits fit as 7-day accountability buddies. Paired phones turn the same colour, people stand up and find each other, and each phone keeps a 7-day plan, a streak and a buddy to report to.

> Private repo. Don't make it public.

## What a guest gets
- **Join in 20 seconds:** first name + one kasam. No login, email or phone number.
- **Make it specific:** Gemini rewrites a vague goal into one with a time and frequency.
- **Buddy card:** pair colour + code, buddy's name and kasam, why you match, a first step for tonight.
- **7-day plan:** one small step a day (starts at 2 minutes) and an if-then line; all 7 days to the calendar (.ics).
- **Done today + streak**, **2-minute rescue** for a missed day, **Tell my buddy** (WhatsApp or any app), **pact card** image.
- Plan and streak live on the phone only and survive a room reset.

## What the host gets
Open `/wall?host=<HOST_KEY>` on the projector. The key is kept for the tab and removed from the address bar.
- Live QR, count and theme columns; untagged entries show only as "+N arriving".
- **Pact the room**, **Seed 12** (demo entries), **Stats** (live numbers), **Reset** (clears the room for a new round; guests' phones show "A new round has started").
- "N kept off the wall by guardrails" is shown to the room.

## Architecture
```
Phones (static/join.html) ── POST /api/join, poll /api/me ──┐
Projector (static/wall.html) ── poll /api/state ─────────────┤  FastAPI on Railway (1 replica)
Host ── /api/pact /api/seed /api/reset /api/stats (X-Host-Key)┘  state in app/store.py (memory)
Background tagger: one Gemini call per ≤25 new entries, at most every 4 s
```
| Module | Role |
|---|---|
| `app/main.py` | routes, middleware (request ids, JSON logs, security headers), rate limits |
| `app/gemini.py` | Gemini calls: schema JSON, timeout + retry, circuit breaker, token and cost metrics |
| `app/agents.py` | agent registry (tagger, matchmaker, coach), response guardrails, grounding |
| `app/guard.py` | input rules, injection/abuse screen, per-IP rate limiter, CSP and headers |
| `app/matching.py` | pairing validator, deterministic fallback matcher, late joiners |
| `app/obs.py` | structured logs and in-process metrics |
| `app/store.py` | room state behind a small interface (swap for Redis or Firestore to scale out) |
| `prompts/v1/` | versioned prompts; `PROMPT_VERSION` switches versions |

## Guardrails, observability, scale
See [docs/GOVERN_SCALE.md](docs/GOVERN_SCALE.md). In short: input + response guardrails with grounding, prompts that treat user text as data, schema-checked replies, rate limits, CSP, constant-time host key; JSON logs and `/api/stats` (p50/p95, Gemini calls, fallbacks, tokens, cost per person); circuit breaker + backup matcher; first names only, nothing written to disk.

## Run locally
```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env          # add GEMINI_API_KEY and a long HOST_KEY
bash scripts/verify.sh        # ruff + tests (mock mode)
uvicorn app.main:app --port 8080
# phone: http://localhost:8080/   wall: http://localhost:8080/wall?host=<HOST_KEY>
```
Without `GEMINI_API_KEY` (or with `GEMINI_MOCK=1`) the app runs on built-in sample text and says so in Stats.

## Deploy (Railway)
Service from this repo, 1 replica, Serverless off. Variables: `GEMINI_API_KEY`, `HOST_KEY`, `APP_NAME=Whisker Pact`, `ROOM_NAME`, `GEMINI_MOCK=0`, `GEMINI_MODEL=auto`, `PUBLIC_URL=https://${{RAILWAY_PUBLIC_DOMAIN}}`. `railway.json` sets the start command, `/healthz` healthcheck and replicas. **Every deploy restarts the app and clears the room**, so don't push during a session.

## Tests
`bash scripts/verify.sh` runs the suite in mock mode (validation, pairing rules, fallback, host key, late joiners, guardrails, rate limits, stats, overlay regression). `scripts/smoke.sh <url> <host_key>` and `scripts/load_test.py <url> 60` check a live deployment.

## Demo assets
- `demo/narration.json` + `tools/make_voiceover_sulafat.py`: re-voices the walkthrough in Gemini's **Sulafat** voice on your own machine (needs `GEMINI_API_KEY` in your environment and ffmpeg).

---

Built by **Team Bilota AI** at the GDG Chandigarh meetup, Dec 26, 2026.  
© 2026 Bilota AI. All rights reserved. Private repository; not licensed for reuse.
