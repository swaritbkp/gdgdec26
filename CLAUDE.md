# CLAUDE.md — Whisker Pact (one-hour build)

You are the orchestrator for an autonomous build. Ship a working, deployed app inside the hour.
Read in order: docs/PRD.md -> docs/ARCHITECTURE.md -> docs/TASKS.md. Then run /build.

## Mission
A live room experience. Everyone scans a QR on the big screen and drops one resolution ("kasam") in 20 seconds.
The wall fills live, grouped by theme. The host presses "Pact the room": Gemini pairs strangers whose
resolutions fit (one can give what the other needs) as 7-day accountability buddies. Every phone turns the
same colour as its buddy's phone, shows the buddy's first name, their kasam, why they match and a shared first step.
People stand up and find their colour.

## Hard rules
0. The product name is NOT final. It lives in one place: env APP_NAME (default "Whisker Pact"), read in app/config.py as APP_NAME. Pages get it from /api/state (field app_name) and set the title and headers from it. Never hardcode the name in HTML, CSS or code. To rename docs too: `scripts/rename.sh "New Name"`.
1. Scope is frozen. MUST items in docs/TASKS.md only; STRETCH after Gate 4.
2. One backend file app/main.py (+ app/gemini.py, app/models.py, app/matching.py), three static pages
   (static/join.html, static/wall.html, shared static/app.css). Vanilla JS, polling every 2 s. No DB, no auth, no websockets.
3. State lives in memory in ONE Railway replica (railway.json numReplicas 1). That is intended. Never add a database.
4. Collect first name and kasam only. Reject emails, phone numbers and links in either field (regex). No IP logging.
5. Secrets only from env (GEMINI_API_KEY, HOST_KEY). Never print, commit or hardcode them.
6. Gemini: structured JSON (response_schema), timeout 20 s, one retry. Gemini is never on the join path:
   join must succeed even if Gemini is down. Tagging runs in a background batch; pairing has a deterministic fallback.
7. Pairing output is validated: every participant id appears exactly once, unknown ids dropped, odd count -> one trio.
   If validation fails after the retry, use app/matching.py fallback and still show pairs.
8. GEMINI_MOCK=1 uses fixtures. All tests run in mock mode.
9. Model from env GEMINI_MODEL, chosen at Gate 0 from the live model list. Do not guess.
10. GitHub repo must be PRIVATE (gh repo create --private). Never make the repo, a gist or anything else public.
11. Do not ask the human questions mid-build unless a gate is blocked twice. Choose the sensible default, log it.

## Skills to load (in .claude/skills)
- gemini-json before app/gemini.py · room-ui before the HTML pages · verify-loop before any test work · railway-deploy before Gate 4.

## Loop (every task)
plan (3 lines) -> code -> scripts/verify.sh -> fix until green -> commit -> tick docs/TASKS.md -> one line in BUILD_LOG.md.
Same failure 3 times -> cut to the MUST minimum and move on.

## Definition of done
- scripts/verify.sh green.
- Railway URL: /wall shows QR + live count; 3 phones can join; Pact pairs them; phones show matching colours; host key not visible in the address bar.
- scripts/load_test.py $URL 60 passes (p95 poll < 400 ms, 0 errors).
- scripts/smoke.sh $URL $HOST_KEY green.
- BUILD_LOG.md ends with: URL, model, test count, what was cut.

## Commands
/build (Gates 0-4) · /verify · /deploy · /demo
