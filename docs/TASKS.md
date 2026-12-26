# Tasks in build order (gates). Budget: build + deploy inside 40 minutes.
Each gate ends with scripts/verify.sh green and a commit.

## Gate 0 — Setup (4 min)
- [ ] Human pre-flight done (README): GitHub CLI logged in (`gh auth status`), Railway account linked to GitHub, .env with GEMINI_API_KEY and HOST_KEY.
- [ ] venv + `pip install -r requirements.txt -r requirements-dev.txt`; git init.
- [ ] `python scripts/list_models.py` -> newest stable flash model -> GEMINI_MODEL in .env; log it.
- [ ] Check google-genai signatures (ARCHITECTURE.md "Gemini").

## Gate 1 — Backend + matching, mock mode (10 min)  MUST
- [ ] app/config.py (APP_NAME etc. from env), app/models.py, app/matching.py (validate_pact + fallback_pairs), app/gemini.py (tag_batch, make_pact, mock).
- [ ] app/main.py: all routes, ROOM state + lock + version, background tagger in lifespan, host key check, validation
      (name 1-20, kasam 3-120, reject email/phone/URL regex: `\S+@\S+`, `\+?\d[\d\s-]{7,}`, `https?://|www\.`), cap 300, static mount last.
- [ ] tests (mock): join ok; join rejects email/phone/url/empty/long; state hides ok=false; tagger tags entries;
      pact requires host key; pact covers every id exactly once (even and odd counts -> one trio); invalid Gemini pact -> fallback used;
      me returns colour + buddies after pact; late join after pact lands in the smallest group; insight field present after pact; state never returns text of untagged entries; reset clears; seed loads 12; qr.svg returns svg; state carries app_name from env.
- Gate check: verify.sh green.

## Gate 2 — Pages (12 min)  MUST
- [ ] join.html: form, submit, localStorage id, poll /api/me, waiting card, then full-screen colour buddy card, .ics button (floating local time, RRULE FREQ=DAILY;COUNT=7).
- [ ] wall.html: read ?host= into sessionStorage and strip it with history.replaceState; QR + count on left (QR 40% of screen height, readable from the back), theme columns with fade-in cards, "Just in" column, pair view after pact, host buttons when ?host= present (send X-Host-Key).
- [ ] app.css: dark wall, large type (wall min 28 px), phone layout at 380 px.
- [ ] Local run: open /wall in one window, `python scripts/seed_phones.py http://localhost:8080 8` (simulates 8 phones), press Pact, check pair view.

## Gate 3 — Live Gemini (5 min)  MUST
- [ ] GEMINI_MOCK=0; seed 12 + 8 simulated phones; check tags look right and pact pairs make sense; tune prompt once if bland.
- [ ] Kill-switch check: set a bad model name -> join still works, pact falls back. Restore.

## Gate 4 — Deploy to Railway (8 min)  MUST
- [ ] Load skill railway-deploy. docs/DEPLOY.md exactly (private GitHub repo -> Railway service). URL in BUILD_LOG.md.
- [ ] `python scripts/load_test.py $URL 60` passes.
- [ ] `scripts/smoke.sh $URL $HOST_KEY` green. Reset the room after smoke.
- [ ] Open /wall?host=KEY on laptop, join from your own phone, confirm the card.

## Gate 5 — STRETCH (only after Gate 4)
- [ ] Mic input (webkitSpeechRecognition, lang en-IN) on join.
- [ ] Day-7 check-in page.

## Cut line
Behind at Gate 2 -> drop theme columns, keep one "Just in" grid + pair view. Behind at Gate 3 -> demo with fallback pairing (still works).
